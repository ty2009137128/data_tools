#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@Time    : 2026/6/8
@Author  : Terry.tuyang
@File    : app.py
@Description: 修改率计算 Web 应用

支持两种上传模式：
1. docx 模式：上传两个 docx 文件（MT机翻 + PE译文），读取 Word 文档中的表格，
   表格结构：第1列ID、第2列原文、第3列译文、第4列状态。
2. srt 模式：上传两个 srt 文件夹（MT机翻 + PE译文），按文件名配对，
   解析 srt 文本内容进行修改率计算。

修改率 = 1 - cal_distance(机翻, PE)。
输出 Excel（原文、机翻译文、PE译文、增删修订标记、修改率）及总修改率。
可使用 PyInstaller 打包为 exe。
"""
import difflib
import json
import os
import queue
import re
import sys
import shutil
import logging
import webbrowser
import threading
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from flask import (
    Flask,
    Response,
    render_template,
    request,
    jsonify,
    send_file,
)

# ---------------------------------------------------------------------------
# 项目路径处理（兼容 PyInstaller 打包与普通运行）
# ---------------------------------------------------------------------------
if getattr(sys, "frozen", False):
    PROJECT_ROOT = Path(sys.executable).resolve().parent
    BASE_DIR = PROJECT_ROOT
else:
    PROJECT_ROOT = Path(__file__).resolve().parent.parent
    BASE_DIR = Path(__file__).resolve().parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from utils.distance_util import cal_distance
from utils.text_util import get_word_list

# ---------------------------------------------------------------------------
# 日志配置（输出到控制台 + 文件）
# ---------------------------------------------------------------------------
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / "app.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(str(LOG_FILE), encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# SSE 日志推送：将日志实时推送到前端页面
# ---------------------------------------------------------------------------
class _SSELogHandler(logging.Handler):
    """将日志记录推送到 SSE 队列的 Handler。"""

    def __init__(self, log_queue: queue.Queue) -> None:
        super().__init__()
        self._queue = log_queue

    def emit(self, record: logging.LogRecord) -> None:
        try:
            msg = self.format(record)
            self._queue.put_nowait(msg)
        except queue.Full:
            pass


_log_queue: queue.Queue = queue.Queue(maxsize=500)
_sse_handler = _SSELogHandler(_log_queue)
_sse_handler.setFormatter(
    logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
)
_sse_handler.setLevel(logging.INFO)
# 只给根 logger 加 SSE handler，避免 logger.propagate 导致重复入队
logging.getLogger().addHandler(_sse_handler)

# ---------------------------------------------------------------------------
# Flask 应用初始化
# ---------------------------------------------------------------------------
app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static") if (BASE_DIR / "static").exists() else None,
)

UPLOAD_DIR = BASE_DIR / "uploads"
RESULT_DIR = BASE_DIR / "results"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
RESULT_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {"docx", "srt"}

# 存储 {task_id: {"xlsx": xlsx_path}}
tasks: Dict[str, Dict[str, str]] = {}

# 表格列索引常量（从0开始）
COL_ID = 0          # 第1列: ID
COL_ORIGINAL = 1    # 第2列: 原文
COL_TRANSLATION = 2 # 第3列: 译文
COL_STATUS = 3      # 第4列: 状态(MT/PE)


def _allowed_file(filename: str) -> bool:
    """检查文件扩展名是否为允许的格式。"""
    return (
        "." in filename
        and filename.rsplit(".", 1)[-1].lower() in ALLOWED_EXTENSIONS
    )


def _parse_srt_content(content: str) -> List[str]:
    """解析单个 SRT 文件内容，提取文本行。

    SRT 格式：
        1                <- 序号
        00:00:01,040 --> 00:00:01,960  <- 时间码
        Señores,        <- 文本行（可能多行）
        (空行)

    Returns:
        文本行列表，如 ["Señores,", "ha llegado la hora propicia."]
    """
    blocks = re.split(r"\n\s*\n", content.strip())
    texts: List[str] = []
    for block in blocks:
        lines = [line.strip() for line in block.strip().splitlines() if line.strip()]
        # 跳过序号行和时间码行，剩余为文本
        if len(lines) >= 3:
            text_lines = lines[2:]
            text = " ".join(text_lines)
            texts.append(text)
        elif len(lines) == 2:
            # 可能只有序号+时间码（无文本），跳过
            continue
    return texts


def _read_srt_folder(folder_path: str) -> Dict[str, List[str]]:
    """读取 SRT 文件夹中所有 .srt 文件。

    递归查找子目录中的 .srt 文件（如 final_srt/1.srt）。

    Returns:
        {文件名（不含扩展名）: [文本行列表]}
        例如: {"1": ["Señores,", "ha llegado la hora propicia."], ...}
    """
    folder = Path(folder_path)
    srt_data: Dict[str, List[str]] = {}

    for srt_file in folder.rglob("*.srt"):
        key = srt_file.stem
        try:
            content = srt_file.read_text(encoding="utf-8-sig")
            texts = _parse_srt_content(content)
            srt_data[key] = texts
            logger.info("  读取 SRT: %s, 共 %d 条文本", srt_file.name, len(texts))
        except Exception as exc:
            logger.warning("  读取 SRT 失败: %s, error=%s", srt_file, exc)

    logger.info("SRT 文件夹共读取 %d 个文件", len(srt_data))
    return srt_data


def _process_srt_pair(
    mt_folder: str,
    pe_folder: str,
) -> Tuple[List[Dict[str, str]], float]:
    """处理一对 MT/PE SRT 文件夹。

    按文件名（集号）配对，对每个 SRT 文件中的文本行逐行比较。

    Returns:
        (rows_data, overall_rate)  行数据和总修改率
    """
    logger.info("=" * 50)
    logger.info("开始处理 SRT 文件夹对")
    logger.info("  MT: %s", mt_folder)
    logger.info("  PE: %s", pe_folder)

    mt_data = _read_srt_folder(mt_folder)
    pe_data = _read_srt_folder(pe_folder)

    # 按文件名排序配对
    all_keys = sorted(set(mt_data.keys()) | set(pe_data.keys()))
    result: List[Dict[str, str]] = []

    for key in all_keys:
        mt_texts = mt_data.get(key, [])
        pe_texts = pe_data.get(key, [])

        if not mt_texts and not pe_texts:
            continue

        # 按 SRT 行索引逐行对齐
        max_len = max(len(mt_texts), len(pe_texts))
        for i in range(max_len):
            mt_text = mt_texts[i] if i < len(mt_texts) else ""
            pe_text = pe_texts[i] if i < len(pe_texts) else ""

            if not mt_text and not pe_text:
                continue

            rate = _calculate_modification_rate(mt_text, pe_text)
            result.append({
                "原文": "",
                "机翻译文": mt_text,
                "PE译文": pe_text,
                "修改率": rate,
                "集号": key,
                "行号": str(i + 1),
            })

        logger.info("  SRT %s: MT %d 行, PE %d 行", key, len(mt_texts), len(pe_texts))

    # 计算总修改率
    rates = [row["修改率"] for row in result]
    overall_rate = round(sum(rates) / len(rates), 4) if rates else 0.0

    logger.info("总修改率: %.2f%% (%d 条记录)", overall_rate * 100, len(result))
    logger.info("=" * 50)

    return result, overall_rate


def _read_docx_tables(filepath: str) -> List[List[List[str]]]:
    """读取 docx 文件中的所有表格。

    使用 lxml 直接解析 docx 内部 XML，比 python-docx 快 5~10 倍。
    返回 [table1, table2, ...]，每个 table 为二维列表
    [[cell11, cell12, ...], [cell21, cell22, ...]]。
    """
    import zipfile
    from lxml import etree

    logger.info("开始读取 docx 文件: %s", filepath)
    tables_data: List[List[List[str]]] = []

    # docx 本质是 zip 包，直接解析 word/document.xml
    with zipfile.ZipFile(filepath, "r") as zf:
        with zf.open("word/document.xml") as f:
            tree = etree.parse(f)

    # Word 命名空间
    nsmap = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}

    for idx, tbl_elem in enumerate(tree.findall(".//w:tbl", nsmap), start=1):
        rows_data: List[List[str]] = []
        tr_list = tbl_elem.findall("w:tr", nsmap)
        # 跳过第一行（表头）
        for tr_elem in tr_list[1:]:
            cells: List[str] = []
            for tc_elem in tr_elem.findall("w:tc", nsmap):
                # 拼接单元格内所有文本节点
                text_parts = []
                for t_elem in tc_elem.itertext():
                    text_parts.append(t_elem)
                cells.append("".join(text_parts).strip())
            rows_data.append(cells)
        tables_data.append(rows_data)
        logger.info("  发现 Table%d，共 %d 行", idx, len(rows_data))

    logger.info("读取完成，共发现 %d 个表格", len(tables_data))
    return tables_data


def _extract_rows_from_tables(
    tables: List[List[List[str]]],
    col_original: int = COL_ORIGINAL,
    col_translation: int = COL_TRANSLATION,
) -> List[Dict[str, str]]:
    """从多个表格中提取原文和译文列。

    Args:
        tables: _read_docx_tables 的返回值
        col_original: 原文所在列索引（默认第2列，索引1）
        col_translation: 译文所在列索引（默认第3列，索引2）

    Returns:
        [{"原文": ..., "译文": ...}, ...]
    """
    result: List[Dict[str, str]] = []
    for tidx, table in enumerate(tables, start=1):
        valid_rows = 0
        for row in table:
            original = row[col_original] if col_original < len(row) else ""
            translation = row[col_translation] if col_translation < len(row) else ""
            # 跳过空行
            if not original and not translation:
                continue
            result.append({
                "原文": original,
                "译文": translation,
            })
            valid_rows += 1
        logger.info(
            "  Table%d 提取到 %d 条有效记录",
            tidx,
            valid_rows,
        )
    logger.info("所有表格共提取到 %d 条有效记录", len(result))
    return result


def _calculate_modification_rate(s1: str, s2: str) -> float:
    """计算修改率 = 1 - cal_distance(s1, s2)。

    先使用 get_word_list 分词，再传入 distance_util.cal_distance 计算。
    distance_util.cal_distance 支持直接传入列表，无需拼接。
    对空值和异常进行安全处理，返回 0.0~1.0 之间的浮点数。
    """
    if not s1 or not s2:
        return 1.0
    try:
        w1 = get_word_list(str(s1))
        w2 = get_word_list(str(s2))
        if not w1 or not w2:
            return 1.0
        similarity = cal_distance(w1, w2)
        rate = 1.0 - similarity
        logger.debug(
            "分词计算: s1_words=%s, s2_words=%s, similarity=%.4f, rate=%.4f",
            w1[:20], w2[:20], similarity, rate,
        )
        return round(max(rate, 0.0), 4)
    except Exception as exc:
        logger.warning("计算修改率异常: s1=%s, s2=%s, error=%s", s1, s2, exc)
        return 0.0


def _match_rows(
    mt_rows: List[Dict[str, str]],
    pe_rows: List[Dict[str, str]],
) -> List[Dict[str, str]]:
    """匹配 MT 和 PE 行数据。

    优先按原文内容匹配，未匹配到的按行号对齐。
    """
    logger.info("开始匹配 MT 和 PE 数据，MT行数=%d, PE行数=%d", len(mt_rows), len(pe_rows))

    # 构建原文 -> PE译文的映射
    pe_map: Dict[str, str] = {}
    for row in pe_rows:
        original = row["原文"]
        if original:
            pe_map[original] = row["译文"]

    result: List[Dict[str, str]] = []
    matched_by_key = 0
    matched_by_index = 0

    for idx, mt_row in enumerate(mt_rows):
        original = mt_row["原文"]
        mt_text = mt_row["译文"]
        pe_text = ""

        # 优先按原文匹配
        if original in pe_map:
            pe_text = pe_map[original]
            matched_by_key += 1
            logger.debug("  行%d 原文匹配成功: %s", idx + 1, original[:30])
        else:
            # 按行号对齐
            if idx < len(pe_rows):
                pe_text = pe_rows[idx]["译文"]
                matched_by_index += 1
                logger.debug("  行%d 按行号对齐: %s", idx + 1, original[:30])
            else:
                logger.warning("  行%d PE 数据缺失: %s", idx + 1, original[:30])

        rate = _calculate_modification_rate(mt_text, pe_text)
        result.append({
            "原文": original,
            "机翻译文": mt_text,
            "PE译文": pe_text,
            "修改率": rate,
        })

    logger.info(
        "匹配完成：原文匹配 %d 条，行号对齐 %d 条，共计 %d 条",
        matched_by_key,
        matched_by_index,
        len(result),
    )
    return result


def _process_pair(mt_path: str, pe_path: str) -> Tuple[List[Dict[str, str]], float]:
    """处理一对 MT/PE docx 文件。

    Returns:
        (rows_data, overall_rate)  行数据和总修改率
    """
    logger.info("=" * 50)
    logger.info("开始处理文件对")
    logger.info("  MT: %s", mt_path)
    logger.info("  PE: %s", pe_path)

    mt_tables = _read_docx_tables(mt_path)
    pe_tables = _read_docx_tables(pe_path)

    logger.info("从 MT 文件提取数据...")
    mt_rows = _extract_rows_from_tables(mt_tables)
    logger.info("从 PE 文件提取数据...")
    pe_rows = _extract_rows_from_tables(pe_tables)

    matched = _match_rows(mt_rows, pe_rows)

    # 计算总修改率
    rates = [row["修改率"] for row in matched]
    overall_rate = sum(rates) / len(rates) if rates else 0.0
    overall_rate = round(overall_rate, 4)

    logger.info("总修改率: %.2f%% (%d 条记录)", overall_rate * 100, len(matched))
    logger.info("=" * 50)

    return matched, overall_rate


def _extract_mt_basename(filename: str) -> str:
    """从 MT 文件名/文件夹名中提取基础名称。

    规则：去掉 .docx/.srt 扩展名，再去掉末尾的 mt/MT/srt 等后缀。
    例如: "气运之战mt.docx" -> "气运之战"
          "气运之战mt" -> "气运之战"
          "机翻srt" -> "机翻"
          "测试.docx" -> "测试"
    """
    name = filename
    # 去掉扩展名
    for ext in (".docx", ".srt"):
        if name.lower().endswith(ext):
            name = name[: -len(ext)]
            break
    # 去掉末尾的 mt/MT（不区分大小写）
    name = re.sub(r"(?i)mt$", "", name)
    # 去掉末尾的 srt/SRT（不区分大小写）
    name = re.sub(r"(?i)srt$", "", name)
    return name


def _save_result(
    rows: List[Dict[str, str]],
    overall_rate: float,
    task_id: str,
    mt_basename: str = "",
    mode: str = "docx",
) -> str:
    """将结果保存为 Excel 文件（含增删修订标记），返回文件路径。

    表格列根据模式不同：
    - docx 模式：原文、机翻译文、PE译文、增删修订标记、修改率
    - srt 模式：集号、行号、机翻译文、PE译文、增删修订标记、修改率

    第4/5列使用 openpyxl InlineFont 富文本：删除红色+删除线，新增绿色+下划线。
    文件名格式: {mt_basename}修改结果_{timestamp}.xlsx
    """
    from copy import copy
    from openpyxl import Workbook
    from openpyxl.cell.text import InlineFont
    from openpyxl.cell.rich_text import CellRichText, TextBlock
    from openpyxl.styles import Font, Alignment

    wb = Workbook()
    ws = wb.active
    ws.title = "修改率明细"

    # 表头（SRT 模式有集号和行号，无原文）
    if mode == "srt":
        headers = ["集号", "行号", "机翻译文", "PE译文", "增删修订标记", "修改率"]
    else:
        headers = ["原文", "机翻译文", "PE译文", "增删修订标记", "修改率"]
    ws.append(headers)
    for col_idx, h in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col_idx)
        cell.font = Font(bold=True)

    # 字体定义
    font_normal = InlineFont()
    font_delete = InlineFont(color="FF0000", strike=True)
    font_insert = InlineFont(color="008000", u="single")

    logger.info("开始生成 Excel 修订标记文件，共 %d 行", len(rows))

    for row_idx, row in enumerate(rows, start=2):
        col = 1
        if mode == "srt":
            ws.cell(row=row_idx, column=col, value=row.get("集号", ""))
            col += 1
            ws.cell(row=row_idx, column=col, value=row.get("行号", ""))
            col += 1
        else:
            ws.cell(row=row_idx, column=col, value=row["原文"])
            col += 1

        ws.cell(row=row_idx, column=col, value=row["机翻译文"])
        col += 1
        ws.cell(row=row_idx, column=col, value=row["PE译文"])
        col += 1

        # 增删修订标记（富文本）
        diff_runs = _build_diff_runs(row["机翻译文"], row["PE译文"])
        cell = ws.cell(row=row_idx, column=col)
        rich_blocks: list = []
        for run_info in diff_runs:
            text = run_info["text"]
            if run_info["type"] == "delete":
                rich_blocks.append(TextBlock(font_delete, text))
            elif run_info["type"] == "insert":
                rich_blocks.append(TextBlock(font_insert, text))
            else:
                rich_blocks.append(TextBlock(font_normal, text))
            # 各段之间加空格分隔
            rich_blocks.append(TextBlock(font_normal, " "))
        # 去掉末尾多余空格
        if rich_blocks and rich_blocks[-1].text == " ":
            rich_blocks.pop()
        if rich_blocks:
            cell.value = CellRichText(*rich_blocks)

        # 修改率
        ws.cell(row=row_idx, column=col + 1, value=row["修改率"])

        if row_idx % 200 == 0:
            logger.info("  Excel 已写入 %d / %d 行", row_idx - 1, len(rows))

    # 修改率列格式化为百分比（最后一列）
    rate_col = len(headers)
    from openpyxl.styles.numbers import FORMAT_PERCENTAGE
    for row_idx in range(2, len(rows) + 2):
        ws.cell(row=row_idx, column=rate_col).number_format = "0.00%"

    # 汇总行
    summary_row = len(rows) + 3
    ws.cell(row=summary_row, column=1, value="总修改率")
    ws.cell(row=summary_row, column=2, value=overall_rate)
    ws.cell(row=summary_row, column=2).number_format = "0.00%"
    for col_idx in range(1, len(headers) + 1):
        ws.cell(row=summary_row, column=col_idx).font = Font(bold=True)

    # 自动列宽
    for col in ws.columns:
        max_len = 0
        col_letter = col[0].column_letter
        for cell in col:
            if cell.value:
                max_len = max(max_len, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = min(max_len + 4, 50)

    from datetime import datetime
    timestamp = datetime.now().strftime("%Y%m%d%H%M")
    result_name = (
        f"{mt_basename}修改结果_{timestamp}.xlsx"
        if mt_basename
        else f"修改结果_{timestamp}.xlsx"
    )
    result_path = RESULT_DIR / task_id / result_name
    result_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(result_path))

    logger.info("Excel 修订标记文件已保存: %s", result_path)
    return str(result_path)


def _build_diff_runs(mt_text: str, pe_text: str) -> List[dict]:
    """构建 MT 与 PE 译文的词级增删修订标记。

    使用 get_word_list 分词 + difflib 词级 diff。
    返回 [{"text": ..., "type": "equal"|"delete"|"insert"}, ...] 列表。

    - delete: MT 有 PE 无（被删除），红色+删除线
    - insert: PE 有 MT 无（新增的），绿色+下划线
    - equal: 未变，黑色正常
    """
    # need_filter=False 保留原始大小写（TweetTokenizer 不会 lower）
    w1 = get_word_list(str(mt_text), need_filter=False)
    w2 = get_word_list(str(pe_text), need_filter=False)
    matcher = difflib.SequenceMatcher(None, w1, w2)
    runs: List[dict] = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            runs.append({"text": " ".join(w1[i1:i2]), "type": "equal"})
        elif tag == "delete":
            runs.append({"text": " ".join(w1[i1:i2]), "type": "delete"})
        elif tag == "insert":
            runs.append({"text": " ".join(w2[j1:j2]), "type": "insert"})
        elif tag == "replace":
            # 替换 = 先删后增
            if i1 < i2:
                runs.append({"text": " ".join(w1[i1:i2]), "type": "delete"})
            if j1 < j2:
                runs.append({"text": " ".join(w2[j1:j2]), "type": "insert"})
    return runs


# ---------------------------------------------------------------------------
# 路由
# ---------------------------------------------------------------------------
@app.route("/")
def index() -> str:
    """首页。"""
    return render_template("index.html")


@app.route("/logs")
def log_stream() -> Response:
    """SSE 日志推送端点，前端通过 EventSource 连接实时获取日志。"""
    def _generate() -> str:
        while True:
            try:
                msg = _log_queue.get(timeout=30)
                yield f"data: {json.dumps(msg, ensure_ascii=False)}\n\n"
            except queue.Empty:
                # 发送心跳防止连接超时
                yield ": heartbeat\n\n"

    return Response(_generate(), mimetype="text/event-stream")


@app.route("/upload", methods=["POST"])
def upload() -> tuple:
    """处理文件上传与修改率计算。"""
    mode = request.form.get("mode", "docx")

    if mode == "srt":
        return _upload_srt()
    else:
        return _upload_docx()


def _upload_docx() -> tuple:
    """处理 docx 文件上传与修改率计算。"""
    mt_file = request.files.get("mt_file")
    pe_file = request.files.get("pe_file")

    if not mt_file or not mt_file.filename:
        return jsonify({"success": False, "message": "请上传 MT（机翻）docx 文件"}), 400
    if not pe_file or not pe_file.filename:
        return jsonify({"success": False, "message": "请上传 PE（PE译文）docx 文件"}), 400

    if not _allowed_file(mt_file.filename):
        return jsonify({"success": False, "message": "MT 文件仅支持 .docx 格式"}), 400
    if not _allowed_file(pe_file.filename):
        return jsonify({"success": False, "message": "PE 文件仅支持 .docx 格式"}), 400

    task_id = os.urandom(8).hex()
    task_dir = UPLOAD_DIR / task_id
    task_dir.mkdir(parents=True, exist_ok=True)

    mt_path = task_dir / "mt.docx"
    pe_path = task_dir / "pe.docx"
    mt_file.save(str(mt_path))
    pe_file.save(str(pe_path))

    logger.info("文件已保存: mt=%s, pe=%s", mt_path, pe_path)

    try:
        rows, overall_rate = _process_pair(str(mt_path), str(pe_path))
        mt_basename = _extract_mt_basename(mt_file.filename)
        xlsx_path = _save_result(
            rows, overall_rate, task_id,
            mt_basename=mt_basename, mode="docx",
        )
        tasks[task_id] = {"xlsx": xlsx_path}
    except Exception as exc:
        logger.exception("处理文件失败: %s", exc)
        return jsonify({
            "success": False,
            "message": f"处理失败: {str(exc)}",
        }), 500
    finally:
        shutil.rmtree(task_dir, ignore_errors=True)
        logger.info("清理临时目录: %s", task_dir)

    return _build_upload_response(rows, overall_rate, task_id)


def _upload_srt() -> tuple:
    """处理 SRT 文件夹上传与修改率计算。"""
    mt_files = request.files.getlist("mt_files")
    pe_files = request.files.getlist("pe_files")

    if not mt_files:
        return jsonify({"success": False, "message": "请上传 MT（机翻）SRT 文件"}), 400
    if not pe_files:
        return jsonify({"success": False, "message": "请上传 PE（PE译文）SRT 文件"}), 400

    task_id = os.urandom(8).hex()
    task_dir = UPLOAD_DIR / task_id
    mt_dir = task_dir / "mt_srt"
    pe_dir = task_dir / "pe_srt"
    mt_dir.mkdir(parents=True, exist_ok=True)
    pe_dir.mkdir(parents=True, exist_ok=True)

    # 保存所有上传的 SRT 文件到对应子目录
    mt_folder_name = ""
    for f in mt_files:
        if f.filename:
            # 保持子目录结构（如 final_srt/1.srt）
            f_path = mt_dir / f.filename
            f_path.parent.mkdir(parents=True, exist_ok=True)
            f.save(str(f_path))
            # 记录根文件夹名
            parts = f.filename.replace("\\", "/").split("/")
            if len(parts) > 1:
                mt_folder_name = parts[0]

    pe_folder_name = ""
    for f in pe_files:
        if f.filename:
            f_path = pe_dir / f.filename
            f_path.parent.mkdir(parents=True, exist_ok=True)
            f.save(str(f_path))
            parts = f.filename.replace("\\", "/").split("/")
            if len(parts) > 1:
                pe_folder_name = parts[0]

    logger.info("SRT 文件已保存: mt=%s, pe=%s", mt_dir, pe_dir)

    try:
        rows, overall_rate = _process_srt_pair(str(mt_dir), str(pe_dir))
        mt_basename = _extract_mt_basename(mt_folder_name or "srt")
        xlsx_path = _save_result(
            rows, overall_rate, task_id,
            mt_basename=mt_basename, mode="srt",
        )
        tasks[task_id] = {"xlsx": xlsx_path}
    except Exception as exc:
        logger.exception("处理 SRT 文件失败: %s", exc)
        return jsonify({
            "success": False,
            "message": f"处理失败: {str(exc)}",
        }), 500
    finally:
        shutil.rmtree(task_dir, ignore_errors=True)
        logger.info("清理临时目录: %s", task_dir)

    return _build_upload_response(rows, overall_rate, task_id, mode="srt")


def _build_upload_response(
    rows: List[Dict[str, str]],
    overall_rate: float,
    task_id: str,
    mode: str = "docx",
) -> tuple:
    """构建上传处理的统一返回结果。"""
    # 构建返回数据
    preview_rows = []
    for row in rows:
        item = {
            "机翻译文": row["机翻译文"],
            "PE译文": row["PE译文"],
            "修改率": row["修改率"],
        }
        if mode == "srt":
            item["集号"] = row.get("集号", "")
            item["行号"] = row.get("行号", "")
        else:
            item["原文"] = row["原文"]
        preview_rows.append(item)

    rates = [row["修改率"] for row in rows]
    avg_rate = round(sum(rates) / len(rates), 4) if rates else 0.0
    max_rate = round(max(rates), 4) if rates else 0.0
    min_rate = round(min(rates), 4) if rates else 0.0

    return jsonify({
        "success": True,
        "task_id": task_id,
        "mode": mode,
        "rows": preview_rows,
        "summary": {
            "total": len(rows),
            "avg_rate": avg_rate,
            "max_rate": max_rate,
            "min_rate": min_rate,
            "overall_rate": overall_rate,
        },
    })


@app.route("/download/<task_id>")
def download(task_id: str) -> tuple:
    """下载处理后的 Excel 文件。"""
    if task_id not in tasks:
        return jsonify({"success": False, "message": "任务不存在"}), 404

    result_path = tasks[task_id].get("xlsx", "")
    if not Path(result_path).exists():
        return jsonify({"success": False, "message": "文件不存在"}), 404

    logger.info("下载 Excel 文件: %s", result_path)
    # 从实际文件路径中提取文件名用于下载
    download_name = Path(result_path).name
    return send_file(
        result_path,
        as_attachment=True,
        download_name=download_name,
    )


# ---------------------------------------------------------------------------
# 启动入口
# ---------------------------------------------------------------------------
def _open_browser(port: int) -> None:
    """延迟打开浏览器。"""
    webbrowser.open(f"http://127.0.0.1:{port}")


def main() -> None:
    """应用入口，启动 Flask 服务并自动打开浏览器。"""
    port = 5000
    threading.Timer(1.0, _open_browser, args=(port,)).start()
    logger.info("=" * 50)
    logger.info("应用启动，访问 http://127.0.0.1:%d", port)
    logger.info("=" * 50)
    app.run(host="127.0.0.1", port=port, debug=False)


if __name__ == "__main__":
    main()

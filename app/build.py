#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@Time    : 2026/6/8
@File    : build.py
@Description: PyInstaller 打包脚本（支持 Windows / macOS 双平台）

使用方法:
    cd d:\python_workplace\data_tools\app
    python build.py

打包完成后 exe 在 dist/ 目录下。
"""
import os
import sys
import traceback

import PyInstaller.__main__

# utils 包位于上级目录，需要将其父目录加入搜索路径
_project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# 跨平台适配：--add-data 路径分隔符（Windows 用 ;，macOS/Linux 用 :）
_data_sep = ";" if sys.platform == "win32" else ":"

# 可执行文件名
_exe_name = "修改率计算工具"

args = [
    "app.py",
    f"--name={_exe_name}",
    "--onefile",
    "--noconfirm",
    f"--add-data=templates{_data_sep}templates",
    f"--paths={_project_root}",
    "--hidden-import=utils",
    "--hidden-import=utils.distance_util",
    "--hidden-import=utils.text_util",
    "--hidden-import=utils.str_process",
    "--hidden-import=Levenshtein",
    "--hidden-import=pylcs",
    "--hidden-import=distance",
    "--hidden-import=openpyxl",
    "--hidden-import=openpyxl.cell.rich_text",
    "--hidden-import=lxml",
    "--hidden-import=bs4",
    "--hidden-import=nltk",
    # 排除不需要的大型依赖（被间接引入但本项目不使用）
    "--exclude-module=matplotlib",
    "--exclude-module=tkinter",
    "--exclude-module=scipy",
    "--exclude-module=sklearn",
    "--exclude-module=sqlalchemy",
    "--exclude-module=PIL",
    "--exclude-module=PyQt5",
    "--exclude-module=PySide2",
]

# macOS 下生成 .app 应用包，双击即可运行
if sys.platform == "darwin":
    args.append("--windowed")

try:
    PyInstaller.__main__.run(args)
except SystemExit as exc:
    print(f"[BUILD] SystemExit raised with code: {exc.code}")
    if exc.code != 0:
        traceback.print_exc()
        sys.exit(exc.code)
except Exception:
    traceback.print_exc()
    sys.exit(1)

print("[BUILD] PyInstaller finished successfully.")

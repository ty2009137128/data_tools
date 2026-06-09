#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@Time    : 2022/3/25 15:48
@Author  : Terry.tuyang
@Email   : 
@File    : str_process.py
@Description: 

"""
import re
from bs4 import BeautifulSoup


def get_en_str(str_1):
    """截取英文"""
    str_1 = re.sub("[\u4e00-\u9fa5\0-9\,\。]", "", str_1)
    return str_1


def get_cn_str(str_1):
    """截取中文"""
    str_1 = re.sub("[A-Za-z0-9\,\。\s*]", "", str_1)
    return str_1


def get_number_str(str_1):
    """截取数字"""
    str_1 = re.sub("[A-Za-z\u4e00-\u9fa5\,\。\s*]", "", str_1)
    return str_1


def is_null(str_1):
    if str_1 in set(["\\N", "None", "NaN", "NAN", "nan", "", "//N"]):
        return True
    else:
        return False


FILTER_PATTERN = re.compile(
    "["
    # 笑脸表情
    u"\U0001F600-\U0001F64F"
    # 图形表情
    u"\U0001F300-\U0001F5FF"
    # 交通及地图符号
    u"\U0001F680-\U0001F6FF"
    # 国旗
    u"\U0001F1E0-\U0001F1FF"
    # CJK部首补充
    u"\U00002500-\U00002BEF"
    # 杂项符号
    u"\U00002702-\U000027B0"
    # 带圈数字 (①-⑳, ⑴-⑳, Ⓐ-Ⓩ等)
    u"\u2460-\u24FF"  # 带圈数字和字母
    u"\u2776-\u2793"  # 带圈数字扩展
    u"\u24EA-\u24FF"  # 带圈符号补充
    "]+",
    flags=re.UNICODE
)


def filter_html_emoji(text):
    soup = BeautifulSoup(text, 'html.parser')
    text = soup.get_text()
    text = text.replace("# ", "")

    return FILTER_PATTERN.sub(r'', text).rstrip("\n")




def has_html_tags(text):
    soup = BeautifulSoup(text, 'html.parser')
    return len(soup.find_all()) > 0


def filter_text(text):
    # print("文本为 {}, 类型为{}".format(text, type(text)))
    text = filter_html_emoji(text)
    pattern = re.compile('[\\W0-9_]+')
    filtered_text = re.sub(pattern, '', text)
    return filtered_text

if __name__ == '__main__':
    # filter_emoji 函数的实现方式，为了把表情字符替换为空
    str_1 = '6.<b><i><font color="#FF0000">固化制度机制<sup>1</sup></font></i></b>，<b><i><font color="#00B0F0">强化制度执行<sub>2</sub></font></i></b>，<b><u><i><font color="#0000FF">进一步提升工作规范化法治化水平</font></i></u></b>（组合+富文本支持之外的格式）格式'
    str_1 = '7.特殊符号<font color="#333333">产品说明✖、✘㊚㊛囍㊒㊖①②③④⑤❻❼☑▣♻︎♼♽☢︎✪</font>'

    # str_1 = '5.牢固树立以人民为中心的发展思想<sup>1</sup>，坚持系统观念<sub>2</sub>、法治观念（上标下标）'
    txt = filter_html_emoji(str_1)
    print(txt)
    str_ = "特殊符号✖、✘㊚㊛囍㊒㊖①②③④⑤❻❼☑▣♻︎♼♽☢︎✪"
    print(filter_html_emoji(str_))
    str_ = "特殊符号：↑ ≦≠¾√→‰＠※§"
    print(filter_html_emoji(str_))


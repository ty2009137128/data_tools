#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@Time    : 2022/9/15 16:54
@Author  : Terry.tuyang
@Email   : 
@File    : text_util.py
@Description: 
文本处理
"""
import re

import nltk
from nltk.tokenize import TweetTokenizer
from utils.str_process import filter_html_emoji
tokenizer = TweetTokenizer()


def get_list_element(list_, window_size=2):
    """滑动窗口获取窗口大小"""
    len_ = len(list_)
    if len_ < window_size:
        return list_
    if len_ == window_size:
        return ["-".join(list_)]
    result = []
    for i in range(len_-window_size+1):
        result.append("-".join(list_[i:i+window_size]))
    return result


def get_region_list(len_, threshold=0.5):

    start = round(len_ * threshold)
    end = round(len_/ threshold)
    return [i for i in range(start, end + 1)]


def filter_text(text):
    """过滤空格"""
    pattern1 = r"[{(（\[][A-Za-z0-9]*[)）\]}]"  # 正则 序列号
    pattern2 = r"[0-9]*[.、：]"  # 正则 序号
    text = re.sub(pattern1, "", text)
    text = re.sub(pattern2, "", text)
    """去掉前后空格, 全部小写化"""
    return text.strip().lower()



# def en_filter_char(text):
#     rule = re.compile(r'[\s\,\;\.\n\(\)\?\"0-9？\:\[\]-]+')
#     text_list = rule.split(text)
#     text_list = list(filter(None, text_list))
#     return text_list
#
#
# def zh_filter_char(text):
#
#     text = re.sub(r'[\s，\、\。；（）？”‘’“！\.～\-0-9]+', "", text)
#     text_list = list(text)
#     text_list = list(filter(None, text_list))
#     return text_list
from nltk.tokenize import TweetTokenizer
tokenizer = TweetTokenizer()


def en_filter_char(text):
    tokenizer = TweetTokenizer()
    text_list = tokenizer.tokenize(text)
    return text_list


def zh_filter_char(text):

    # text = re.sub(r'[\s，\、\。；（）？”‘’“！\.～\-0-9]+', "", text)
    text_list = list(text)
    text_list = list(filter(None, text_list))
    return text_list


def digit_to_star(text):
    """2023.08.31 数字变星号增加过滤富文本和emo标签"""
    text = filter_html_emoji(text)
    text = re.sub(r'[0-9]+', "*", text)
    return text

# def get_word_list(text):
#     # 把句子按字分开，中文按字分，英文按单词，数字按空格
#     # text = re.sub(r'[\，\、\。；（）？”‘’“！\.～\-0-9]+', "", text)
#     # text = re.sub(r'[0-9]+', "", text)
#     # reg = re.compile('[\\W]+')  # 我们可以使用正则表达式来切分句子，切分的规则是除单词，数字外的任意字符串
#     reg = re.compile('[\\W]+')
#     res = re.compile(r"([\u4e00-\u9fa5])")  # [\u4e00-\u9fa5]中文范围
#
#     p1 = reg.split(text.lower())
#     str1_list = []
#     for str1_ in p1:
#         if res.split(str1_) is None:
#             str1_list.append(str1_)
#         else:
#             ret = res.split(str1_)
#             for ch in ret:
#                 str1_list.append(ch)
#
#     list_word1 = [w for w in str1_list if len(w.strip()) > 0]  # 去掉为空的字符
#
#     return list_word1
def filter_src(src_text):
    text = filter_html_emoji(src_text)

    pattern = re.compile(r'[^\w\s]+')
    cleaned_text = re.sub(pattern, ' ', text.lower())

    pattern = re.compile(r'\d+')
    cleaned_text = re.sub(pattern, '', cleaned_text)
    return cleaned_text


def get_word_list(text, need_filter=True):

    text = filter_html_emoji(text)
    res = re.compile(r"([\u4e00-\u9fa5])")  # [\u4e00-\u9fa5]中文范围
    if need_filter:
        text = filter_html_emoji(text)
        # reg = re.compile(r'[\s\,\;\.\n\(\)\?\"：？?。%（）？”‘’“！，!\\()（）<>《》\.～\:*|{}｛｝&$#@^~0-9\[\]-]+')
        reg = re.compile('[\\W0-9_]+')
        p1 = reg.split(text.lower())
    else:
        p1 = tokenizer.tokenize(text)
    str1_list = []
    for str1_ in p1:
        if res.split(str1_) is None:
            str1_list.append(str1_)
        else:
            ret = res.split(str1_)
            for ch in ret:
                str1_list.append(ch)

    list_word1 = [w for w in str1_list if len(w.strip()) > 0]  # 去掉为空的字符

    return list_word1


def is_ok(ch):

    if u'\u4e00' <= ch <= u'\u9fff' or u'\u0041' <= ch <= u'\u005a' or u'\u0061' <= ch <= u'\u007a' or ch.isdigit():
        return True
    else:
        return False



if __name__ == '__main__':

    s0 = '_______________:开'
    s1 = '* 1.i am a Chinese.。？? 1 '
    s2 = 'i am a Chinese'
    s3 = '*. i am a Chinese'
    s4 = ' Hello, world! 这，是：我;第!一个 程 序\?()（）<>《》'
    s5 = '(1). ТОО Тайчжоуская Компания по производству осветительной арматуры "Гуандун"'
    s6 = 'Si es normal, la empacadora rectangular se puede utilizar para operación en campo.'
    s7 = '内部右ステアリングレシオサンプリング統計'
    s8 = '- 간단하고 이해하기 쉬우면서도 심도가 있는 전투 시스템'
    s9 = 'T (℃)'
    s10 = '<h1>受疫情影响城市4500000000数量数从31个回落至27个，GDP占比下降至30%以下。 </h1>'
    # s10 = '受疫情影响城市4500000000数量数从31个回落至27个，GDP占比下降至30%以下。'
    s11 = "bolt. A threaded fastener designed to be used with a nut.我①是中国人"

    print(filter_src(s11))
    print(get_word_list(s11, need_filter=True))
    #
    # print(cut_word_list(s10, 'zh-CN', need_filter=False))
    # # print(en_filter_char(s5))
    print(get_word_list(s2))
    # print(get_word_list(s3))
    # print(get_word_list(s4))
    # print(get_word_list(s5))
    # print(get_word_list(s6))
    # print(get_word_list(s7))
    # print(get_word_list(s8))
    s12 = '广东省劳动和社会保障厅编制第<u>1</u>条我①是中国人'
    # print(get_word_list(s12))
    # print(get_word_list(s10))
    # print(zh_filter_char(s10))
    print(digit_to_star(s12))

    # print(get_word_list(s2) == get_word_list(s3))
    # ss = zh_filter_char(filter_text('受疫情影响城市数量数从31个回落至27个，GDP占比下降至30%，占全国总gdp的百分之20。 开始召回获得例句'))
    # print(ss)
    # print("句子长度 {}, 2元后 {}".format(len(ss), len(get_list_element(ss))))



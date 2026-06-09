#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@Time    : 2021/9/6 10:28
@Author  : Terry.tuyang
@Email   : 
@File    : distance.py
@Description: 
各种距离计算
"""
import Levenshtein
import pylcs
import distance
from utils.str_process import filter_html_emoji


def edit_distance(s1, s2):
    """
    # 动态规划求编辑距离
    代码来源：http://qinxuye.me/article/get-edit-distance-by-dynamic-programming/
    :param s1:
    :param s2:
    :return: 编辑距离(整数)
    """
    s1 = str(s1)
    s2 = str(s2)
    len1 = len(s1)
    len2 = len(s2)

    # 初始化矩阵
    matrix = [[i + j for j in range(len2 + 1)] for i in range(len1 + 1)]

    for row in range(len1):
        for col in range(len2):
            comp = [matrix[row + 1][col] + 1, matrix[row][col + 1] + 1]

            if s1[row] == s2[col]:
                comp.append(matrix[row][col])
            else:
                comp.append(matrix[row][col] + 1)

            # 对相邻字符交换位置的处理判断
            if row > 0 and col > 0:
                if s1[row] == s2[col - 1] and s1[row - 1] == s2[col]:
                    comp.append(matrix[row - 1][col - 1] + 1)

            matrix[row + 1][col + 1] = min(comp)

    # return matrix[len1][len2]
    return (len1+len2 - matrix[len1][len2]) / (len1+len2)


def jaccard_distance(s1, s2):
    """Jaccard 系数"""

    s1 = str(s1)
    s2 = str(s2)
    s1_set = set(list(s1))
    s2_set = set(list(s2))
    j1 = len(s1_set & s2_set)/len(s1_set | s2_set)

    """保证s2 更长"""
    if len(s1) > len(s2):
        temp = s1
        s1 = s2
        s2 = temp
    s1_list = list(s1)
    s2_list = list(s2)
    ret_a = [i for i in s1_list if i in s2_list] # 交集
    if len(ret_a) == len(s1_list):
        j2 = len(ret_a)/len(s2_list)
    else:
        ret_b = [i for i in s1_list if i not in s2_list]  # 交集
        ret_b.extend(ret_a)
        j2 = len(ret_a)/len(ret_b)
    return (j1+j2)/2


def hmd4str(s1, s2):
    """字符串的汉明距离"""
    s1 = str(s1)
    s2 = str(s2)
    if len(s1) != len(s2):
        raise ValueError("不等长")
    return sum(el1 != el2 for el1, el2 in zip(s1, s2))


def levenshtein_distance(s1, s2):
    s1 = str(s1)
    s2 = str(s2)
    return Levenshtein.distance(s1, s2)


def levenshtein_ratio(s1, s2):
    s1 = str(s1)
    s2 = str(s2)
    return Levenshtein.ratio(s1, s2)


def lcs_distance(s1, s2):
    s1 = str(s1)
    s2 = str(s2)
    """lcs the longest common subsequence"""
    len_1 = len(s1.strip())
    len_2 = len(s2.strip())
    sub_str = pylcs.lcs(s1, s2)
    return sub_str * 2 / (len_1 + len_2)


def hamming_distance(s1, s2):
    """Hamming 相似系数"""

    return 1 - distance.hamming(s1, s2)*2/(len(s1)+len(s2))


def sorensen_distance(s1, s2):
    s1 = str(s1)
    s2 = str(s2)
    """Sorensen 相似系数"""
    return 1 - distance.sorensen(s1, s2)


def get_distances(s1, s2):

    edit_dis = edit_distance(s1, s2)
    jaccard_dis = jaccard_distance(s1, s2)
    sorensen_dis = sorensen_distance(s1, s2)
    lcs_dis = lcs_distance(s1, s2)
    # hamming_dis = hamming_distance(s1, s2)
    return [edit_dis, jaccard_dis, sorensen_dis, lcs_dis]


def cal_distance(a, b):
    """2024.01.09 这里因为编辑距离运算时间长, 故此该处添加 长度超过50 则只计算杰卡德距离"""
    if len(a) > 50 or len(b) > 50:
        return jaccard_distance(a, b)
    ja_distance = jaccard_distance(a, b)
    ed_distance = edit_distance(a, b)
    # print("ja_distance {}, ed_distance {}".format(ja_distance, ed_distance))
    return (ja_distance+ed_distance)/2


def cal_distance1(s1, s2):

    le_distance = levenshtein_ratio(s1, s2)
    ja_distance = jaccard_distance(s1, s2)
    return (le_distance+ja_distance)/2


def dist_(s1, s2):
    if len(s1) > len(s2):
        temp = s1
        s1 = s2
        s2 = temp

    len_1 = len(s1)
    len_2 = len(s2)
    list_12 = [i for i in s1 if i in s2]
    len_12 = len(list_12)
    m = 0

    if len_12 > 1:

        for i in range(len_12 - 1):
            res = s2.index(list_12[i+1])-s2.index(list_12[i])
            m = m + res
        m = m + 1
    else:
        m = len_12
    t = Levenshtein.distance(s1, s2)
    if m == 0:
        d = 0
    else:
        d = (m/len_1 + m/len_2 + (m-t)/m)/3
    return d


def jaccard_distance2(s1, s2):
    """Jaccard 系数"""
    s1 = str(s1)
    s2 = str(s2)
    s1_set = set(list(s1))
    s2_set = set(list(s2))
    return len(s1_set & s2_set)/len(s1_set | s2_set)


if __name__ == '__main__':
    str1 = '我们都是好孩子'
    str2 = '天真的孩子都好'
    str1 = 'ammonia'
    str2 = 'Ammonia'
    str1 = '<font>address</font><p></p>'
    str1 = '<font>Address</font>'
    str2 = 'address'

    a = ["Qin", "Chuan"]
    b = ["Caio", " Reis"]

    print(levenshtein_ratio(a, b))
    print(get_distances(a, b))
    # print(jaccard_distance(str1, str2))
    # print(dist_(str1, str2))
    print(cal_distance(a, b))



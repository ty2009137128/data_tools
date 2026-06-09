#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@Time    : 2022/9/16 13:58
@Author  : Terry.tuyang
@Email   : 
@File    : distance_util.py
@Description: 

"""


def jaccard_distance(a, b):
    if a and b:
        a1 = set(a)
        b1 = set(b)
        # return len(a1.intersection(b1)) / len(a1.union(b1))
        return len(a1.intersection(b1)) / (len(a1.union(b1))+abs(len(a) - len(b)))
    else:
        return 0


def edit_distance(s1, s2):
    """
    # 动态规划求编辑距离
    代码来源：http://qinxuye.me/article/get-edit-distance-by-dynamic-programming/
    :param s1:
    :param s2:
    :return: 编辑距离(整数)
    """
    if not s1 and not s2:
        return 0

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
    # print(len1+len2 - matrix[len1][len2])
    return (len1+len2 - matrix[len1][len2]) / (len1+len2)


def cal_distance(a, b):
    """2024.01.09 这里因为编辑距离运算时间长, 故此该处添加 长度超过50 则只计算杰卡德距离"""
    if len(a) > 50 or len(b) > 50:
        return jaccard_distance(a, b)
    ja_distance = jaccard_distance(a, b)
    ed_distance = edit_distance(a, b)
    # print("ja_distance {}, ed_distance {}".format(ja_distance, ed_distance))
    return (ja_distance+ed_distance)/2


if __name__ == '__main__':
    a = '线下消费复苏，叠加年中消费季开始，商品房交易、观影数据回暖，家电线上销量同比回正。'
    b = '线下消费复苏，叠加年中消费季开始，商品房交易、观影数据回暖，家电线上销量同比回正。'
    a=['线', '下', '消', '费', '复', '苏', '，', '叠', '加', '年', '中', '消', '费', '季', '开', '始', '，', '商', '品', '房', '交', '易', '观',
     '影', '数', '据', '回', '暖', '，', '家', '电', '线', '上', '销', '量', '同', '比', '回', '正', '。']
    b=['线', '下', '消', '费', '复', '苏', '，', '叠', '加', '年', '中', '消', '费', '季', '开', '始', '，', '商', '品', '房', '交', '易', '、', '观', '影',
                                                                                            '数', '据', '回', '暖', '，',
                                                                                            '量', '同', '比', '回', '正',
                                                                                            '。']
    a = ["第", "九", "十", "六", "条"]
    b = ["第", "六", "十", "九", "条"]

    a = ["Qin", "Chuan"]
    b = ["Caio", " Reis"]
    print(cal_distance(a, b))


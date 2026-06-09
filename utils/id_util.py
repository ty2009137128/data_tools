#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@Time    : 2023/9/7 19:07
@Author  : Terry.tuyang
@Email   : 
@File    : id_util.py
@Description: 

"""
import hashlib

from snowflake import SnowflakeGenerator

# Create Snowflake instance
sf_gen = SnowflakeGenerator(
    instance=0,  # Instance iD
)


def get_hash_id(str):
    # 创建一个 hashlib 的 MD5 对象
    hash_object = hashlib.md5(str.encode())

    # 获取哈希值并返回唯一的哈希ID
    hash_id = hash_object.hexdigest()
    return hash_id


def get_sort_id():
    next_sf_id = next(sf_gen)

    return next_sf_id


def get_id():
    next_sf_id = next(sf_gen)
    return next_sf_id


if __name__ == '__main__':
    print(get_hash_id("El Hadj Issa NIANGADOU, Chargé d’études/DICLOCAV"))

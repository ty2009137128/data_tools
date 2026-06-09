#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@Time    : 2019/12/3 15:24
@Author  : tyang
@Email   : tuyang@yijiupi.com
@File    : txt_process.py
@Description: 

"""
import time
import os
from utils.log import log
import pickle


def load_data(file_path, class_type):
    if class_type == list:
        if os.path.exists(file_path):
            return texts_to_list(file_path)
        else:
            return []
    elif class_type == dict:
        if os.path.exists(file_path) or os.path.exists(file_path+'.pkl'):
            return load_dic(file_path)
        else:
            return dict()


def save_data(data_object, file_path):
    class_type = type(data_object)
    if class_type == list:
        save_texts(data_object, file_path, "")
    elif class_type == dict:
        save_dic(data_object, file_path)
    else:
        save_dic(data_object, file_path)


def del_model_file(path):
    if os.path.exists(path):  # 如果文件存在
        # 删除文件，可使用以下两种方法。
        os.remove(path)


def read_sql(path):
    sql = ""
    try:
        with open(path, 'r', encoding='utf-8') as f:
            sql = f.read()
    except Exception as err:
        print(err)
    return sql


def save_texts(texts, texts_path, sep=" "):
    time0 = time.time()
    del_model_file(texts_path)
    f = open(texts_path, 'w', encoding='utf-8')
    for text in texts:
        f.write(str(sep.join(text))+"\n")
    f.close()
    log.logger.info("save texts {} , cost time {}. ".format(texts_path, time.time() - time0))


def save_str_texts(text, texts_path):
    time0 = time.time()
    del_model_file(texts_path)
    f = open(texts_path, 'w', encoding='utf-8')
    f.write(text)
    f.close()
    log.logger.info("save texts {} , cost time {}. ".format(texts_path, time.time() - time0))


def write_data(sentences, texts_path):
    time0 = time.time()
    del_model_file(texts_path)
    out = open(texts_path, 'w', encoding='utf-8')
    for sentence in sentences:
        out.write(sentence + "\n")
    out.close()
    log.logger.info("save texts {} , cost time {}. ".format(texts_path, time.time() - time0))


def load_texts(texts_path):
    f = open(texts_path, 'r', encoding='utf-8')
    result_list = f.read().split("\n")
    result = [ii.split(" ") for ii in result_list]
    f.close()
    return result


def texts_to_list(texts_path):
    f = open(texts_path, 'r', encoding='utf-8')
    result_list = f.read().split("\n")
    f.close()
    return result_list


def save_dic(obj, name):
    if '.pkl' in name:
        #  避免.pkl 重复出现
        name = name.replace('.pkl', '')
    with open(name + '.pkl', 'wb') as f:
        pickle.dump(obj, f, pickle.HIGHEST_PROTOCOL)
    log.logger.info('save {} 成功'.format(name + '.pkl'))


def check_and_create_directory(directory):
    if not os.path.exists(directory):
        os.makedirs(directory)
        log.logger.info(f"目录 {directory} 创建成功")
    else:
        log.logger.info(f"目录 {directory} 已经存在")
#
# def load_dic(name):
#     try:
#         with open(name + '.pkl', 'rb') as f:
#             return pickle.load(f)
#         log.logger.info('load {} 成功'.format(name + '.pkl'))
#     except Exception as e:
#         log.logger.error(e)
#         return dict()
#         log.logger.info('load {} 失败, 返回空字典'.format(name + '.pkl'))
#


def load_dic(name):
    if '.pkl' in name:
        #  避免.pkl 重复出现
        name = name.replace('.pkl', '')
    with open(name + '.pkl', 'rb') as f:
        return pickle.load(f)
    log.logger.info('load {} 成功'.format(name + '.pkl'))


def dict_2_pickle(dic, dump_to_file_path):
    with open(dump_to_file_path, 'wb') as file:
        pickle.dump(dic, file)


def pickle_2_dict(load_file_path):
    with open(load_file_path, 'rb') as file:
        dic = pickle.load(file)
    return dic


def exists(file_path):
    return os.path.exists(file_path)


def is_change(path_):
    if not exists(path_):
        return False

    file_change_dict = load_data("./file_change_dict", dict)

    last_time = file_change_dict.get(path_, None)
    now_time = os.path.getmtime(path_)

    file_change_dict[path_] = now_time
    save_data(file_change_dict, "./file_change_dict")
    if last_time is None:
        return True
    if now_time > last_time:
        return True
    return False


def multi_dict_load(load_file_dir):
    files = os.listdir(load_file_dir)
    result = {}
    num = len(files)
    n = 0
    update_ = result.update
    for file_name in files:
        file_path = "{}/{}".format(load_file_dir.rstrip("/"), file_name)
        i_dict = load_dic(file_path)
        update_(i_dict)

        n = n + 1
        log.logger.info('共 {} 个, 已成功 load {} 个'.format(num, n))
    return result


from collections import ChainMap


def multi_dict_load2(load_file_dir):
    files = os.listdir(load_file_dir)

    num = len(files)
    n = 0
    chain_map = ChainMap()
    for file_name in files:
        file_path = "{}/{}".format(load_file_dir.rstrip("/"), file_name)
        chain_map.maps.append(load_dic(file_path))
        n = n + 1
        log.logger.info('共 {} 个, 已成功 load {} 个'.format(num, n))

    return chain_map


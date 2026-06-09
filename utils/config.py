# !/usr/bin/env python
# -*- coding:utf-8 -*-
import configparser
import os
import socket


def _init():
    global _global_dict
    _global_dict = {}


def set_value(name, value):
    _global_dict[name] = value


def get_value(name, defValue=None):
    try:
        return _global_dict[name]
    except KeyError:
        return defValue


def get_directory():
    current_directory = os.path.dirname(os.path.abspath(__file__))
    root_path = os.path.abspath(os.path.dirname(current_directory) + os.path.sep + ".")
    return str(root_path)


def get_host_ip():
    """
    查询本机ip地址
    :return: ip
    """
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
    finally:
        s.close()

    return ip


def get_nacos():
    """根据系统环境变量获取nacos"""
    env_dist = os.environ
    # env_dist["NACOS"] = '6772d69e-b842-4d09-be2b-df3fa03ee9ba'
    nacos = env_dist.get('NACOS_SAAS')
    return nacos


def get_nacos_emic():

    """根据系统环境变量获取nacos"""
    env_dist = os.environ
    # env_dist["NACOS"] = '6772d69e-b842-4d09-be2b-df3fa03ee9ba'
    nacos = env_dist.get('NACOS_EMIC')
    return nacos


def get_nacos_address():
    env_dist = os.environ
    # env_dist["NACOS"] = '6772d69e-b842-4d09-be2b-df3fa03ee9ba'
    nacos_address = env_dist.get('NACOS_ADDRESSES')
    return nacos_address


def get_nacos_emkc():

    """根据系统环境变量获取nacos"""
    env_dist = os.environ
    # env_dist["NACOS"] = '6772d69e-b842-4d09-be2b-df3fa03ee9ba'
    nacos = env_dist.get('NACOS_EMKC')
    return nacos


def get_nacos_emkc_address():
    env_dist = os.environ
    # env_dist["NACOS"] = '6772d69e-b842-4d09-be2b-df3fa03ee9ba'
    nacos_address = env_dist.get('NACOS_EMKC_ADDRESSES')
    return nacos_address

_init()

cf = configparser.RawConfigParser()
current_directory = os.path.dirname(os.path.abspath(__file__))
root_path = os.path.abspath(os.path.dirname(current_directory) + os.path.sep + ".")
print(str(root_path))
cf.read(str(root_path) + "/config/properties.ini", encoding='utf-8')
set_value('conf', cf)

project_name = root_path.split(os.path.sep)[-1]
project_root_path = os.path.abspath(os.path.dirname(__file__)).split(project_name)[0] + project_name
ip = get_host_ip()
host_name = socket.gethostname()
print(project_root_path)
print("本机名为 {},本地ip地址为 {}".format(host_name, ip))

python_root_path = os.path.abspath(os.path.dirname(__file__)).split(project_name)[0]
print(python_root_path)
nacos_env = get_nacos()
print("本机nacos为 {}".format(nacos_env))
nacos_emic_env = get_nacos_emic()
print("本机nacos emic为 {}".format(nacos_emic_env))

python_root_path = os.path.abspath(os.path.dirname(__file__)).split(project_name)[0]
print(python_root_path)
print("本机nacos 地址为 {}".format(get_nacos_address()))
nacos_address = get_nacos_address()


nacos_emkc_env = get_nacos_emkc()
print("本机emkc nacos为 {}".format(nacos_emkc_env))
nacos_emkc_address = get_nacos_emkc_address()
print("本机nacos emkc 地址为 {}".format(nacos_emkc_address))
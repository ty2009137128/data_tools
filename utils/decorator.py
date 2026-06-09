#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@Time    : 2020/10/23 17:57
@Author  : tyang
@Email   : tuyang@yijiupi.com
@File    : yjp_decorator.py
@Description: 

"""
import functools
import time
from utils.log import log


def cost_time(func: object) -> object:
    @functools.wraps(func)
    def clocked(*args, **kwargs):
        t0 = time.time()
        result = func(*args, **kwargs)
        elapsed = time.time() - t0
        name = func.__name__
        arg_lst = []
        if args:
            arg_lst.append(', '.join(repr(arg) for arg in args))
        if kwargs:
            pairs = ['%s=%r' % (k, w) for k, w in sorted(kwargs.items())]
            pairs = ['%s=%r' % (k, w) if not len(w) > 10 else '%s=%r' % (k, 'list') for k, w in sorted(kwargs.items())]

            arg_lst.append(', '.join(pairs))
        arg_str = ', '.join(arg_lst)
        if len(args) == 1:
            log.logger.info('[%0.10fs] %s -> **输入INPUT**: %s, **输出OUT**: %r ' % (elapsed, name, args[0],  result))
        else:
            log.logger.info('[%0.10fs] %s -> **输入INPUT**: %s, **输出OUT**: %r ' % (elapsed, name, args, result))
        return result

    return clocked


def get_time(f_name):
    def timer(func):
        def wrapper(*args, **kw):
            t1 = time.time()
            result = func(*args, **kw)
            t2 = time.time()
            log.logger.info('{} 方法, cost time: {} s'.format(f_name, t2 - t1))
            return result
        return wrapper

    return timer


def timer(func):
    def wrapper(*args, **kw):
        t1 = time.time()
        result = func(*args, **kw)
        t2 = time.time()
        log.logger.info('cost time: {} s'.format(t2 - t1))
        return result
    return wrapper


def suppress_errors(func):
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            print(f"Error in {func.__name__}: {e}")
            return False
    return wrapper


@get_time("test_func")
def test_func(a, b):
    return a + b


from cachetools import TTLCache


# 定义一个自定义的缓存函数
def custom_cache(maxsize, ttl):
    def _cache(func):
        cache = TTLCache(maxsize=maxsize, ttl=ttl)

        def wrapper(*args, **kwargs):
            key = (args, frozenset(kwargs.items()))

            # 如果缓存中已经存在该结果，则直接返回缓存的结果
            if key in cache:
                return cache[key]

            # 否则调用原始函数计算结果
            result = func(*args, **kwargs)

            # 如果结果不为空列表，则缓存结果
            if result != []:
                cache[key] = result

            return result

        return wrapper
    return _cache



import threading


class TimeoutError(Exception):
    pass


def timeout(seconds, default_result):
    def decorator(func):
        def wrapper(*args, **kwargs):
            result = [default_result]  # 使用列表来存储结果，以便在多线程中能够传递引用

            def target():
                result[0] = func(*args, **kwargs)  # 在子线程中执行函数，并将结果存储到result列表中

            timer = threading.Timer(seconds, lambda: None)  # 创建一个定时器，超时后不执行任何操作
            thread = threading.Thread(target=target)  # 创建一个子线程，用于执行函数

            timer.start()  # 启动定时器
            thread.start()  # 启动子线程

            thread.join(seconds)  # 等待子线程执行结束，最长等待时间为seconds秒

            if thread.is_alive():  # 如果子线程仍在运行，则说明函数执行超时
                timer.cancel()  # 取消定时器
                log.logger.info("超时.....")
                raise TimeoutError()

            return result[0]  # 返回函数执行结果

        return wrapper

    return decorator


if __name__ == '__main__':
    pass


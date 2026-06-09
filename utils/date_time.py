#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
@Time    : 2020/4/15 10:03
@Author  : tyang
@Email   : tuyang@yijiupi.com
@File    : date_time.py
@Description: 

"""
import datetime
import time


def get_period(time_stamp):
    time_array = time.localtime(int(time_stamp)/1000)
    # otherStyleTime = time.strftime("%Y-%m-%d %H:%M:%S", timeArray)
    return time_array.tm_hour


def get_now_period():
    time_stamp = int(round(time.time() * 1000))
    return get_period(time_stamp)


def get_now_pre_period():
    time_stamp = int(round((time.time()-3600) * 1000))
    return get_period(time_stamp)


def get_now_next_period():
    time_stamp = int(round((time.time()+3600) * 1000))
    return get_period(time_stamp)


def get_date_time(date_str):
    date_ = datetime.datetime.strptime(date_str, '%Y-%m-%d')
    return date_


def get_now_time_str():
    # 转换为字符串，格式为 年-月-日 时:分:秒
    return datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')


def get_hour_diff(datetime1, datetime2):
    td = datetime2 - datetime1
    return td.days * 24 + td.seconds / 3600


def get_day_diff(datetime1, datetime2):
    td = datetime2 - datetime1
    return td.days + td.seconds / 3600 / 24


def get_day_diff_by_str(date_str1, date_str2):
    datetime1 = get_date_time(date_str1)
    datetime2 = get_date_time(date_str2)
    return get_day_diff(datetime1, datetime2)


def get_day_num_diff(datetime1, datetime2):
    td = datetime2 - datetime1
    return td.days


def get_current_day():
    today = datetime.date.today()
    return today


def get_now_datetime():
    return datetime.datetime.now()


def get_current_day_str():
    today = datetime.date.today()
    return today.strftime("%Y-%m-%d")


def get_current_yesterday_str():
    today = get_current_day()
    oneday = datetime.timedelta(days=1)
    yesterday = today - oneday
    return yesterday.strftime("%Y-%m-%d")


def get_bak_day(input_date_str, date_num):
    """获取后date_num 的日期字符串"""
    input_datetime = get_date_time(input_date_str)
    one_day = datetime.timedelta(days=date_num)
    bak_day = input_datetime - one_day
    return bak_day.strftime("%Y-%m-%d")


def get_current_yesterday_datetime():
    today = get_now_datetime()
    oneday = datetime.timedelta(days=1)
    yesterday = today - oneday
    return yesterday


def get_yesterday(date_str):
    date_ = get_date_time(date_str)
    yesterday = date_ + datetime.timedelta(days=-1)
    return yesterday


def get_lastyesterday(date_str):
    date_ = get_date_time(date_str)
    lastyesterday = date_ + datetime.timedelta(days=-2)
    return lastyesterday


def get_lastweek_date(date_str):
    date_ = get_date_time(date_str)
    lastweek_date = date_ + datetime.timedelta(days=-7)
    return lastweek_date


def get_lastlastweek_date(date_str):
    date_ = get_date_time(date_str)
    lastlastweek_date = date_ + datetime.timedelta(days=-14)
    return lastlastweek_date


def get_lastweek_start_end_date(date_str):
    date_ = get_date_time(date_str)
    week = date_.strftime("%w")
    week = int(week)
    start_lastweek_date = date_ + datetime.timedelta(days=-(week + 6))
    end_lastweek_date = date_ + datetime.timedelta(days=-week)

    return start_lastweek_date, end_lastweek_date


def add_day(d_date, n):
    return (d_date + datetime.timedelta(days=n)).strftime("%Y-%m-%d")


def get_lastmonth_start_end_date(date_str):
    date_ = get_date_time(date_str)
    start_lastmonth_date = datetime.date(date_.year, date_.month - 1, 1)
    end_lastmonth_date = datetime.date(date_.year, date_.month, 1) - datetime.timedelta(1)
    return start_lastmonth_date, end_lastmonth_date


def get_date_time_by_timestamp(time_stamp):
    time_array = time.localtime(int(time_stamp)/1000)
    otherStyleTime = time.strftime("%Y-%m-%d %H:%M:%S", time_array)
    return otherStyleTime


def get_current_timestamp():
    current_timestamp = int(datetime.datetime.now().timestamp() * 1000)
    return current_timestamp


def get_current_time_str():

    return datetime.datetime.now().strftime("%Y-%m-%d")


if __name__ == "__main__":
    startDate = '2020-04-10'
    #
    # date_ = datetime.datetime.strptime(startDate, '%Y-%m-%d')
    # week = date_.strftime("%w")
    # yestoday = date_ + datetime.timedelta(days=-1)
    #
    # week = int(week)
    #
    # start_lastweekday = date_ + datetime.timedelta(days=-(week+6))
    # end_lastweekday = date_ + datetime.timedelta(days=-week)
    #
    # print(yestoday.strftime('%Y-%m-%d'))
    # print(start_lastweekday.strftime('%Y-%m-%d'))
    # print(end_lastweekday.strftime('%Y-%m-%d'))
    # # print((datetime.datetime.today() - datetime.timedelta(days=time.localtime().tm_wday + 1)).strftime("%Y-%m-%d"))
    #
    #
    # first = datetime.date(date_.year, date_.month-1, 1)
    # last = datetime.date(date_.year, date_.month, 1)-datetime.timedelta(1)
    # print(first)
    # print(last)
    # print(type(get_yesterday(startDate)))
    # print(get_lastweek_date(startDate))
    # print(get_lastweek_start_end_date(startDate))
    # print(get_lastmonth_start_end_date(startDate))
    # print(datetime.datetime.now().strftime("%H"))
    #
    # timeStamp = 1628500217645
    # print(get_date_time_by_timestamp(timeStamp))
    # date_str = '2021-09-23 15:02:11'
    # date_ = datetime.datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
    # print(date_.hour)
    # print(type(get_current_yesterday_datetime()))
    #
    # import datetime
    # d1 = datetime.datetime(2018, 10, 31)
    # d2 = datetime.datetime(2018, 11, 1)
    # interval = d2 - d1
    #
    # print(interval.days)  # 具体天数
    #
    print(get_bak_day("2023-03-15", 60))
    # print(get_now_pre_period())
    # print(get_day_diff_by_str('2013-04-17', '2022-03-21'))
    #
    # time_stamp = int(round((1661788800 - 3600) * 1000))
    # print(get_period(time_stamp)+1)

    print(get_day_diff_by_str('2022-01-05', '2022-02-02'))
    print(get_current_timestamp())

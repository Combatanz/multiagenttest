# -*- coding: utf-8 -*-
"""
时间工具函数
"""
from datetime import datetime
from config.settings import BJ_TZ


def bj_ts() -> int:
    """返回北京时区当前时间戳"""
    return int(datetime.now(BJ_TZ).timestamp())


def now_str() -> str:
    """返回北京时区当前时间字符串"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

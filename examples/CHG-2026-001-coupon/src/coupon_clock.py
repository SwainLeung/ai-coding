# -*- coding: utf-8 -*-
"""领域时钟适配器：把时间差换算成注册天数。"""

from datetime import datetime


def days_between(registered_at, now):
    """返回整天数；负数表示时间倒挂，直接抛出以暴露脏数据。"""
    delta = now - registered_at
    if delta.total_seconds() < 0:
        raise ValueError("registered_at is in the future")
    return delta.days


def registered_days_ago(registered_at, now=None):
    return days_between(registered_at, now or datetime.utcnow())

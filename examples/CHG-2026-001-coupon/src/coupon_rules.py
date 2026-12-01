# -*- coding: utf-8 -*-
"""优惠券报价规则（示例变更包的实现侧）。

业务真值在 examples/CHG-2026-001-coupon/oracle/business-rules.json，
实现只允许引用，不允许改写。
"""

from coupon_clock import days_between  # noqa: F401  领域时钟适配器，纯函数

NEW_USER_WINDOW_DAYS = 7
MIN_ORDER_CENTS = 10000
DISCOUNT_CENTS = 2000
MAX_DISCOUNT_PER_USER_CENTS = 5000


def is_new_user(registered_days_ago, has_paid_order):
    """注册 7 天内且无已支付订单。边界含第 7 天。"""
    if has_paid_order:
        return False
    return registered_days_ago <= NEW_USER_WINDOW_DAYS


def quote_coupon(order_cents, registered_days_ago, has_paid_order, used_discount_cents=0):
    """返回本次优惠金额（分）。纯函数，不读写任何外部状态。"""
    if order_cents <= 0:
        return 0
    if not is_new_user(registered_days_ago, has_paid_order):
        return 0
    if order_cents < MIN_ORDER_CENTS:
        return 0
    remaining = max(0, MAX_DISCOUNT_PER_USER_CENTS - used_discount_cents)
    return min(DISCOUNT_CENTS, remaining, order_cents)

# -*- coding: utf-8 -*-
"""可执行 step definitions。BDD 场景的真值必须落在代码里，而不是 prompt 里。"""

STEPS = {}


def given(pattern):
    def register(fn):
        STEPS[("given", pattern)] = fn
        return fn

    return register


def when(pattern):
    def register(fn):
        STEPS[("when", pattern)] = fn
        return fn

    return register


def then(pattern):
    def register(fn):
        STEPS[("then", pattern)] = fn
        return fn

    return register


@given("用户注册了 {days:d} 天且没有已支付订单")
def _new_user(ctx, days):
    ctx.update(days=days, has_paid_order=False)


@given("用户已有已支付订单")
def _paid_user(ctx):
    ctx.update(days=30, has_paid_order=True)


@given("用户是新用户")
def _fresh_user(ctx):
    ctx.update(days=3, has_paid_order=False)


@given("用户已用优惠 {used:d} 分")
def _used_discount(ctx, used):
    ctx["used"] = used


@when("订单金额为 {amount:d} 分")
def _order_amount(ctx, amount):
    ctx["order_cents"] = amount


@then("本次优惠为 {expected:d} 分")
def _assert_discount(ctx, expected):
    from coupon_rules import quote_coupon

    actual = quote_coupon(
        ctx["order_cents"], ctx["days"], ctx["has_paid_order"], ctx.get("used", 0)
    )
    assert actual == expected, f"expected {expected}, got {actual}"

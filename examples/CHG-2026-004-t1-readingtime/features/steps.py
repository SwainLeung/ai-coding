# -*- coding: utf-8 -*-
"""可执行 step definitions（T1 示例）。"""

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


@given("文章有 {words:d} 字且没有代码块")
def _plain_article(ctx, words):
    ctx.update(words=words, code_blocks=0)


@given("文章有 {words:d} 字和 {blocks:d} 个代码块")
def _article_with_code(ctx, words, blocks):
    ctx.update(words=words, code_blocks=blocks)


@when("计算阅读时长")
def _compute(ctx):
    from reading_time import estimate_minutes

    ctx["minutes"] = estimate_minutes(ctx["words"], ctx["code_blocks"])


@then("结果为 {expected:d} 分钟")
def _assert_minutes(ctx, expected):
    assert ctx["minutes"] == expected, f"expected {expected}, got {ctx['minutes']}"

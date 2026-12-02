# -*- coding: utf-8 -*-
"""可执行 step definitions（PILOT-AINOVEL-001）。"""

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


@given("第 {chapter:d} 章已有版本 {a:d}、{b:d}、{c:d}")
def _three_versions(ctx, chapter, a, b, c):
    ctx["versions"] = [{"chapter": chapter, "version": v, "kind": "manual", "sha256": str(v) * 8} for v in (a, b, c)]
    ctx["chapter"] = chapter


@given("第 {chapter:d} 章存在一个 baseline 版本")
def _baseline(ctx, chapter):
    ctx["versions"] = [{"chapter": chapter, "version": 1, "kind": "baseline", "sha256": "a" * 64}]
    ctx["target"] = ctx["versions"][0]


@given("基线包含第 1、2 章，目标包含第 2、3 章且第 2 章哈希变化")
def _diff_setup(ctx):
    ctx["base"] = [
        {"chapter": 1, "version": 1, "kind": "manual", "sha256": "a" * 64},
        {"chapter": 2, "version": 1, "kind": "manual", "sha256": "b" * 64},
    ]
    ctx["target_doc"] = [
        {"chapter": 2, "version": 1, "kind": "manual", "sha256": "c" * 64},
        {"chapter": 3, "version": 1, "kind": "manual", "sha256": "d" * 64},
    ]


@when("计算下一个版本号")
def _next(ctx):
    from archive_rules import next_version_number

    ctx["result"] = next_version_number(ctx["versions"], ctx["chapter"])


@when("尝试恢复该版本")
def _restore(ctx):
    from archive_rules import select_restore_target

    try:
        select_restore_target(ctx["versions"], ctx["target"]["chapter"], ctx["target"]["version"])
    except PermissionError:
        ctx["error"] = "PermissionError"


@when("对比两版")
def _compare(ctx):
    from archive_rules import compare_versions

    ctx["diff"] = compare_versions(ctx["base"], ctx["target_doc"])


@then("结果为 {expected:d}")
def _assert_number(ctx, expected):
    assert ctx["result"] == expected, f"expected {expected}, got {ctx['result']}"


@then("抛出权限错误")
def _assert_permission(ctx):
    assert ctx.get("error") == "PermissionError"


@then("added 为 [{added:d}]、removed 为 [{removed:d}]、changed 为 [{changed:d}]")
def _assert_diff(ctx, added, removed, changed):
    assert ctx["diff"] == {"added": [added], "removed": [removed], "changed": [changed]}, ctx["diff"]

# -*- coding: utf-8 -*-
"""09_问题台账：每条 fail/warn 都在台账中，且有负责人、截止与关闭证据。"""

from __future__ import annotations

from .base import Checker, SheetView

VALID = {"待整改", "整改中", "已关闭", "计划中"}


def audit(view: SheetView, inv: dict) -> tuple[list, int]:
    c = Checker(view)
    rows = view.rows()
    issues = inv["issues"]
    c.check(len(rows) == len(issues), "问题台账行数与账本不符", f"{len(rows)} != {len(issues)}")
    ids = [str(r[0]) for r in rows]
    c.check(len(ids) == len(set(ids)), "问题 ID 重复", str(ids))
    for row in rows:
        c.check(bool(str(row[6]).strip()), f"{row[0]} 缺负责人")
        c.check(str(row[7]).startswith("2026-"), f"{row[0]} 缺截止日期", str(row[7]))
        c.check(row[8] in VALID, f"{row[0]} 状态不在字典内", str(row[8]))
        c.check(bool(str(row[9]).strip()), f"{row[0]} 缺关闭证据路径")
        if row[4] == "高":
            c.check(str(row[7]) <= "2026-12-03", f"{row[0]} 高风险超过 3 天响应窗口", str(row[7]))
    fail_gates = [f for f in inv["findings"] if f.get("severity") == "fail"]
    c.check(len(rows) >= len(fail_gates), "存在 fail 但台账未收录", f"{len(rows)} < {len(fail_gates)}")
    c.check(any(r[1] == "采纳" for r in rows) == bool(inv["adoption_gaps"]), "采纳类缺口未进入台账")
    return c.result()

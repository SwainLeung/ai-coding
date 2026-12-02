# -*- coding: utf-8 -*-
"""04_变更包盘点：声明分级、状态、变异分数与本次门禁结果一致。"""

from __future__ import annotations

from .base import Checker, SheetView


def audit(view: SheetView, inv: dict) -> tuple[list, int]:
    c = Checker(view)
    pkg, m = inv["package"], inv["metrics"]
    pilots = inv.get("pilots", [])
    rows = view.rows()
    c.check(len(rows) == 1 + len(pilots), "变更包盘点行数与账本不符", f"实际 {len(rows)} / 期望 {1 + len(pilots)}")
    if not rows:
        return c.result()
    row = rows[0]
    c.check(row[0] == pkg["change_id"], "变更 ID 与账本不符")
    c.check(row[2] == pkg["declared_tier"], "声明分级与账本不符")
    c.check(row[3] == pkg["computed_tier"], "计算分级与账本不符")
    c.check(row[2] == row[3], "声明分级与计算分级不一致", f"{row[2]} != {row[3]}")
    c.check(row[4] == {"fail": "阻断", "warn": "有条件", "pass": "可发布"}.get(pkg["status"]), "变更状态与账本不符", str(row[4]))
    c.check(row[5] == m["spec_level"], "规范级别与账本不符")
    c.check(str(row[9]) == "100%", "追踪完整率应为 100%", str(row[9]))
    c.check(abs(float(row[10]) - float(m["mutation_score"])) < 1e-9, "变异分数与账本不符", f"{row[10]} != {m['mutation_score']}")
    c.check(row[4] != "可发布" or pkg["status"] == "pass", "状态被美化：包未通过却显示可发布")

    for expected, actual in zip(pilots, rows[1:]):
        c.check(list(actual[:10]) == expected[:10], "试点行与账本不符", f"{actual[0]}")
        c.check(actual[2] == actual[3], "试点声明/计算分级不一致", f"{actual[0]}: {actual[2]} != {actual[3]}")
        c.check(actual[4] in {"可发布", "已合并"}, "试点状态非法", f"{actual[0]}: {actual[4]}")
        if str(actual[10]) not in {"n/a", "—"}:
            c.check(0.0 <= float(actual[10]) <= 1.0, "试点变异分数越界", f"{actual[0]}: {actual[10]}")
    return c.result()

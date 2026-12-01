# -*- coding: utf-8 -*-
"""11_指标与证据：当前值必须来自本次账本，目标值不得伪装成已达成。"""

from __future__ import annotations

from .base import Checker, SheetView


def audit(view: SheetView, inv: dict) -> tuple[list, int]:
    c = Checker(view)
    m = inv["metrics"]
    rows = view.rows()
    metrics = {str(r[0]): r for r in rows}
    c.check(len(rows) >= 8, "指标少于 8 条", f"实际 {len(rows)}")
    issues_row = metrics.get("未关闭问题")
    c.check(issues_row is not None and str(issues_row[1]) == str(m["issues"]), "未关闭问题与账本不符", str(issues_row))
    mut_row = metrics.get("变异分数")
    c.check(mut_row is not None and str(mut_row[1]).startswith(str(m["mutation_score"])), "变异分数与账本不符", str(mut_row))
    t2_row = metrics.get("T2 门禁成本")
    c.check(t2_row is not None and str(t2_row[1]) == f"{m['gate_costs']['T2']}s", "T2 成本与账本不符", str(t2_row))
    c.check(len(metrics) == len(rows), "指标名重复", str(rows))
    for row in rows:
        c.check(bool(str(row[4]).strip()), f"{row[0]} 缺证据")
        c.check(bool(str(row[3]).strip()), f"{row[0]} 缺差距说明")
        c.check(str(row[1]).strip() != "", f"{row[0]} 当前值为空")
    return c.result()

# -*- coding: utf-8 -*-
"""07_成本与风险：门禁成本、预算余量与"方法论剧场"指标。"""

from __future__ import annotations

from ..constants import load_json
from .base import Checker, SheetView


def audit(view: SheetView, inv: dict) -> tuple[list, int]:
    c = Checker(view)
    policy = load_json("config/policy.json")
    costs = inv["gate_costs"]
    rows = view.rows()
    by_prefix = {str(r[0])[:2]: r for r in rows}
    for tier in ("T0", "T1", "T2"):
        row = by_prefix.get(tier)
        c.check(row is not None, f"{tier} 成本行缺失")
        if not row:
            continue
        c.check(int(row[2]) == int(costs[tier]), f"{tier} 成本与账本不符", f"{row[2]} != {costs[tier]}")
        c.check(int(row[3]) == int(policy["gate_budgets_seconds"][tier]), f"{tier} 预算与策略不符")
        c.check(int(row[4]) == int(row[3]) - int(row[2]), f"{tier} 余量计算错误")
        c.check(int(row[2]) <= int(row[3]), f"{tier} 门禁成本超预算", f"{row[2]} > {row[3]}")
    theater = next((r for r in rows if "剧场" in str(r[0])), None)
    c.check(theater is not None and int(theater[2]) == 0, "存在无 prevents 的门禁（方法论剧场）", str(theater))
    mutation_row = next((r for r in rows if "变异分数" in str(r[0])), None)
    c.check(mutation_row is not None and abs(float(mutation_row[2]) - inv["mutation"]["score"]) < 1e-9, "成本页变异分数与账本不符")
    c.check(float(policy["blocked_hours_budget_per_week"]) <= 8, "阻断工时预算过高，门禁会拖垮流水线", str(policy["blocked_hours_budget_per_week"]))
    return c.result()

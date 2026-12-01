# -*- coding: utf-8 -*-
"""00_总览：KPI 必须等于账本，结论不能是空话。"""

from __future__ import annotations

from .base import Checker, SheetView


def audit(view: SheetView, inv: dict) -> tuple[list, int]:
    c = Checker(view)
    m, overview = inv["metrics"], inv["overview"]
    values = [overview["kpis"][i][0] for i in range(6)]
    cells = [view.cell(6, 1), view.cell(6, 3), view.cell(6, 5), view.cell(10, 1), view.cell(10, 3), view.cell(10, 5)]
    for idx, (cell, expected) in enumerate(zip(cells, values)):
        c.check(str(cell) == str(expected), f"KPI 与账本不一致（第 {idx + 1} 个）", f"工作表 {cell!r}，账本 {expected!r}")
    c.check(str(view.cell(6, 1)) == str(m["sheets"]), "工作表数 KPI 错误", f"{view.cell(6, 1)} != {m['sheets']}")
    c.check(str(view.cell(6, 3)) == str(m["gates"]), "门禁数 KPI 错误", f"{view.cell(6, 3)} != {m['gates']}")
    c.check(str(view.cell(6, 5)) == str(m["issues"]), "未关闭问题 KPI 错误", f"{view.cell(6, 5)} != {m['issues']}")
    c.check(m["issues"] == m["gate_issues"] + m["adoption_gaps"], "问题总数拆分不成立", f"{m['issues']} != {m['gate_issues']}+{m['adoption_gaps']}")
    verdict = str(view.cell(4, 1) or "")
    c.check(len(verdict) >= 30, "总览结论过短", "一句话结论必须能独立说明状态与原因")
    conclusions = [view.cell(r, 1) for r in range(15, 23)]
    c.check(sum(1 for x in conclusions if str(x or "").startswith("结论")) == 4, "总览结论不是 4 条", str(conclusions))
    proof = " ".join(str(view.cell(r, 1) or "") for r in range(23, 27))
    c.check("reports/audit" in proof, "总览缺少证据入口", proof)
    return c.result()

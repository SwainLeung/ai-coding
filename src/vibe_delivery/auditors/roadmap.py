# -*- coding: utf-8 -*-
"""08_落地路线图：先低风险跳过、再逐步加码，CI 必须在最后一阶段前接入。"""

from __future__ import annotations

from .base import Checker, SheetView


def audit(view: SheetView, inv: dict) -> tuple[list, int]:
    c = Checker(view)
    rows = view.rows()
    c.check(len(rows) == 4, "路线图阶段数应为 4", f"实际 {len(rows)}")
    phases = [str(r[0]) for r in rows]
    c.check([p[:2] for p in phases] == ["P0", "P1", "P2", "P3"], "阶段顺序不是 P0–P3", str(phases))
    c.check("G-TIER-01" in str(rows[0][3]), "第一阶段未先上分级门禁", "没有分层就叠满门禁会变成方法论剧场")
    c.check("G-BDD-01" in str(rows[1][3]) and "G-TDD-01" in str(rows[1][3]), "第二阶段未接行为与实现纪律")
    c.check("G-MUT-01" in str(rows[2][3]), "第三阶段未接变异测试")
    c.check("CI" in str(rows[3][2]) or "CI" in str(rows[3][4]), "最后阶段未接入 CI", "门禁不接入流水线等于建议")
    for row in rows:
        c.check(bool(str(row[4]).strip()), f"{row[0]} 缺退出标准")
    return c.result()

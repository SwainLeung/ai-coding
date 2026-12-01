# -*- coding: utf-8 -*-
"""01_方法栈：五层齐全，声明的成本等于门禁成本之和。"""

from __future__ import annotations

from ..constants import load_json
from .base import Checker, SheetView


def audit(view: SheetView, inv: dict) -> tuple[list, int]:
    c = Checker(view)
    gates = {g["id"]: g for g in load_json("config/gates.json")["gates"]}
    rows = view.rows()
    c.check(len(rows) == 5, "方法栈不是 5 层", f"实际 {len(rows)} 行")
    costs = {r[0]: int(r[7]) for r in rows if len(r) > 7 and str(r[7]).isdigit()}
    for row in rows:
        layer_id, gate_ids = row[0], str(row[5] or "")
        ids = [g.strip() for g in gate_ids.replace("、", ",").split(",") if g.strip()]
        c.check(bool(ids), f"{layer_id} 未绑定门禁")
        c.check(all(i in gates for i in ids), f"{layer_id} 引用了未注册门禁", str([i for i in ids if i not in gates]))
        expected = sum(int(gates[i]["cost_seconds"]) for i in ids if i in gates)
        c.check(costs.get(layer_id) == expected, f"{layer_id} 成本与门禁之和不符", f"{costs.get(layer_id)} != {expected}")
        c.check(bool(row[5]) and bool(row[8]), f"{layer_id} 缺门禁或越界说明", "must_not 不能为空")
    c.check(len(set(costs)) == 5, "方法栈层 ID 重复", str(costs))
    return c.result()

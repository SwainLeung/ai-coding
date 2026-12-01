# -*- coding: utf-8 -*-
"""03_分级规则：预算、必需门禁与策略配置一致。"""

from __future__ import annotations

from ..constants import load_json
from .base import Checker, SheetView


def audit(view: SheetView, inv: dict) -> tuple[list, int]:
    c = Checker(view)
    cfg = load_json("config/tiers.json")["tiers"]
    policy = load_json("config/policy.json")
    gates = {g["id"] for g in load_json("config/gates.json")["gates"]}
    rows = view.rows()
    c.check(len(rows) == len(cfg), "分级行数与配置不符", f"{len(rows)} != {len(cfg)}")
    for row, tier in zip(rows, cfg):
        c.check(str(row[0]).startswith(tier["id"]), f"{tier['id']} 顺序或标识不符", str(row[0]))
        ids = set(str(row[3]).replace("、", ",").split(","))
        c.check(ids == set(tier["required_gates"]), f"{tier['id']} 必需门禁与配置不符", str(ids ^ set(tier["required_gates"])))
        c.check(int(row[5]) == int(policy["gate_budgets_seconds"][tier["id"]]), f"{tier['id']} 预算与策略不符")
        c.check((row[4] == "是") == bool(tier["human_approval"]), f"{tier['id']} 人工批准标记不符")
        c.check(ids <= gates, f"{tier['id']} 引用了未注册门禁", str(ids - gates))
    c.check(rows[2][4] == "是" and rows[0][4] == "否", "T2 必须签核且 T0 不需签核", "分级签核门槛被削弱")
    return c.result()

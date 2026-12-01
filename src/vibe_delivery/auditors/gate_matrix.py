# -*- coding: utf-8 -*-
"""02_门禁矩阵：覆盖全部门禁，成本/分级/阻断状态与配置一致。"""

from __future__ import annotations

from ..constants import load_json
from .base import Checker, SheetView

STATUS = {"通过", "警告", "失败", "跳过"}


def audit(view: SheetView, inv: dict) -> tuple[list, int]:
    c = Checker(view)
    cfg = load_json("config/gates.json")["gates"]
    expected = {g["id"]: g for g in cfg}
    rows = view.rows()
    c.check(len(rows) == len(cfg), "门禁矩阵行数与配置不符", f"{len(rows)} != {len(cfg)}")
    seen = set()
    for row in rows:
        gid = row[0]
        seen.add(gid)
        c.check(gid in expected, f"未注册门禁：{gid}")
        if gid not in expected:
            continue
        g = expected[gid]
        c.check(int(row[6]) == int(g["cost_seconds"]), f"{gid} 成本与配置不符", f"{row[6]} != {g['cost_seconds']}")
        c.check(row[7] == ("是" if g["blocking"] else "否"), f"{gid} 阻断标记不符")
        c.check(len(str(row[8] or "")) >= 8, f"{gid} 未写清防止的真实失败")
        c.check(row[9] in STATUS, f"{gid} 本次结果不在字典内", str(row[9]))
        c.check(row[1] == g["layer"], f"{gid} 层不符", f"{row[1]} != {g['layer']}")
        c.check(set(str(row[2]).split("/")) == set(g["tiers"]), f"{gid} 适用分级不符", str(row[2]))
    c.check(seen == set(expected), "门禁矩阵未覆盖全部注册门禁", str(set(expected) - seen))
    fails = [r[0] for r in rows if r[9] == "失败"]
    c.check(bool(fails), "阻断门禁失败但矩阵未体现", "应至少有一道门禁失败") if inv["package"]["status"] == "fail" else None
    return c.result()

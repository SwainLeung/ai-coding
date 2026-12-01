# -*- coding: utf-8 -*-
"""10_角色与权限：Agent 可代行边界与策略一致，真值只能人写。"""

from __future__ import annotations

from ..constants import load_json
from .base import Checker, SheetView


def audit(view: SheetView, inv: dict) -> tuple[list, int]:
    c = Checker(view)
    policy = load_json("config/policy.json")
    rows = view.rows()
    c.check(len(rows) >= 6, "角色不足 6 个", f"实际 {len(rows)}")
    roles = {r[0]: r for r in rows}
    for name in ("delivery-lead", "spec-owner", "domain-owner", "qa-owner", "impl-owner", "product-owner"):
        c.check(name in roles, f"缺少角色 {name}")
    c.check(roles.get("product-owner", [None] * 6)[5] == "否", "product-owner 不应由 Agent 代行签核")
    impl = roles.get("impl-owner", [""] * 6)
    c.check("oracle" in str(impl[3]), "impl-owner 的禁止路径未包含 oracle/")
    c.check("oracle" in str(policy["agent_write_deny"][0]) or any("oracle" in p for p in policy["agent_write_deny"]), "策略未禁止 Agent 写 oracle/")
    for row in rows:
        c.check(row[5] in ("是", "否"), f"{row[0]} 代行标记不在字典内", str(row[5]))
        c.check(bool(str(row[2]).strip()) and bool(str(row[3]).strip()), f"{row[0]} 缺可写/禁止路径")
    return c.result()

# -*- coding: utf-8 -*-
"""12_字典与规则：下拉选项有定义，组内取值不重复，所有数据校验都有字典支撑。"""

from __future__ import annotations

from .base import Checker, SheetView

REQUIRED_GROUPS = {"分级", "结果", "风险等级", "状态", "规范级别", "门禁状态", "证据类型", "角色", "追踪状态", "代行"}


def audit(view: SheetView, inv: dict) -> tuple[list, int]:
    c = Checker(view)
    rows = view.rows()
    c.check(len(rows) >= 28, "字典条目少于 28 条", f"实际 {len(rows)}")
    groups: dict[str, set] = {}
    for row in rows:
        groups.setdefault(str(row[0]), set()).add(str(row[1]))
        c.check(bool(str(row[2]).strip()), f"{row[0]}/{row[1]} 缺定义")
        c.check(bool(str(row[3]).strip()), f"{row[0]}/{row[1]} 缺量化锚点")
    c.check(REQUIRED_GROUPS <= set(groups), "字典缺少必需分组", str(REQUIRED_GROUPS - set(groups)))
    for group, values in groups.items():
        c.check(len(values) > 0, f"{group} 没有取值")
    total = sum(len(v) for v in groups.values())
    c.check(total == len(rows), "字典存在组内重复取值", f"{total} != {len(rows)}")
    return c.result()

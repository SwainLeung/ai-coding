# -*- coding: utf-8 -*-
"""05_追踪链：每条需求都能落到任务、代码与测试，孤儿文件被显式标记。"""

from __future__ import annotations

from ..constants import load_json
from .base import Checker, SheetView


def audit(view: SheetView, inv: dict) -> tuple[list, int]:
    c = Checker(view)
    trace = load_json("examples/CHG-2026-001-coupon/trace.json")["links"]
    spec = load_json("examples/CHG-2026-001-coupon/spec.json")
    rows = view.rows()
    reqs = {r["id"] for r in spec["requirements"]}
    linked = {r[0] for r in rows if str(r[0]).startswith("REQ-")}
    c.check(linked == reqs, "追踪链未覆盖全部需求", str(reqs ^ linked))
    c.check(len(rows) >= len(trace), "追踪链行数少于链路数", f"{len(rows)} < {len(trace)}")
    for row in rows:
        if not str(row[0]).startswith("REQ-"):
            continue
        c.check(bool(str(row[2]).strip()) and str(row[2]) != "—", f"{row[0]} 缺任务")
        c.check(bool(str(row[4]).strip()) and str(row[4]) != "—", f"{row[0]} 缺测试")
        c.check(row[5] in ("已追踪", "未追踪"), f"{row[0]} 追踪状态不在字典内", str(row[5]))
    orphans = [r for r in rows if r[5] == "未追踪"]
    manifest = load_json("examples/CHG-2026-001-coupon/manifest.json")
    traced = {f for link in trace for f in link.get("files", [])}
    expected_orphans = [f for f in manifest["files"] if f.startswith("src/") and f not in traced]
    c.check(len(orphans) == len(expected_orphans), "孤儿文件数与账本不符", f"{len(orphans)} != {len(expected_orphans)}")
    for orphan in orphans:
        c.check(bool(str(orphan[6]).strip()), "孤儿文件缺少缺口说明", str(orphan[0]))
    return c.result()

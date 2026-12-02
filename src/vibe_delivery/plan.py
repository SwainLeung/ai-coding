# -*- coding: utf-8 -*-
"""批量估算 backlog，给出排序、总量与区间。"""

from __future__ import annotations

from .estimate import estimate

TIER_ORDER = {"T0": 0, "T1": 1, "T2": 2}


def plan(backlog: dict, config: dict | None = None) -> dict:
    items = []
    for raw in backlog.get("items", []):
        est = estimate(
            raw["tier"],
            files=raw.get("files", 2),
            diff_lines=raw.get("diff_lines", 50),
            scenarios=raw.get("scenarios", 1),
            tests=raw.get("tests", 5),
            config=config,
        )
        items.append(
            {
                "id": raw["id"],
                "project": raw.get("project", ""),
                "title": raw.get("title", ""),
                "tier": raw["tier"],
                **est,
            }
        )
    items.sort(key=lambda item: (item["human_hours"]["expected"], TIER_ORDER.get(item["tier"], 9)))
    totals = {
        "expected": round(sum(i["human_hours"]["expected"] for i in items), 2),
        "low": round(sum(i["human_hours"]["low"] for i in items), 2),
        "high": round(sum(i["human_hours"]["high"] for i in items), 2),
        "test_seconds": round(sum(i["test_seconds"] for i in items), 3),
    }
    by_tier = {tier: sum(1 for i in items if i["tier"] == tier) for tier in TIER_ORDER}
    return {
        "schema_version": "vibe-delivery-plan@1.0.0",
        "count": len(items),
        "items": items,
        "totals": totals,
        "by_tier": by_tier,
        "confidence": "low" if items else "none",
        "note": "按 expected 升序；区间来自小样本模型。",
    }

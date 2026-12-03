# -*- coding: utf-8 -*-
"""基于真实试点的工期/测试耗时估算。

样本极小，输出区间而非承诺；公式与基线都在 config/estimates.json。
"""

from __future__ import annotations

from .constants import load_json


def estimate(
    tier: str,
    files: int = 2,
    diff_lines: int = 50,
    scenarios: int = 1,
    tests: int = 5,
    config: dict | None = None,
) -> dict:
    cfg = config or load_json("config/estimates.json")
    model = cfg["model"]
    if tier not in model["base_hours"]:
        raise ValueError(f"unknown tier: {tier}")
    for name, value in {"files": files, "diff_lines": diff_lines, "scenarios": scenarios, "tests": tests}.items():
        if int(value) < 0:
            raise ValueError(f"{name} must be >= 0")

    hours = (
        model["base_hours"][tier]
        + int(files) * model["per_file_hours"]
        + (int(diff_lines) / 100.0) * model["per_100_diff_lines_hours"]
        + int(scenarios) * model["per_scenario_hours"]
        + int(tests) * model["per_test_hours"]
    )
    hours = hours * float(model.get("calibration_factor", 1.0))
    hours = max(model["min_hours"], round(hours, 2))
    spread = model.get("range_pct_by_tier", {}).get(tier, model["range_pct"])
    low = max(model["min_hours"], round(hours * (1 - spread), 2))
    high = round(hours * (1 + spread), 2)

    test_seconds = round(int(tests) * model["test_seconds_per_test"], 3)
    baselines = [b for b in cfg["baselines"] if b["tier"] == tier]
    return {
        "tier": tier,
        "inputs": {"files": int(files), "diff_lines": int(diff_lines), "scenarios": int(scenarios), "tests": int(tests)},
        "human_hours": {"expected": hours, "low": low, "high": high},
        "test_seconds": test_seconds,
        "confidence": "low" if (not baselines or max(b["sample_size"] for b in baselines) < 3) else "medium",
        "baselines": [
            {
                "id": b["id"],
                "project": b["project"],
                "human_hours": b["human_hours"],
                "test_seconds": b["test_seconds"],
                "sample_size": b["sample_size"],
            }
            for b in baselines
        ],
        "note": "区间来自小样本模型；实际以试点回填为准。",
    }

# -*- coding: utf-8 -*-
"""用试点实测反校准估算系数。"""

from __future__ import annotations

from .constants import load_json


def _raw_hours(tier: str, files: int, diff_lines: int, scenarios: int, tests: int, cfg: dict) -> float:
    m = cfg["model"]
    return (
        m["base_hours"][tier]
        + files * m["per_file_hours"]
        + (diff_lines / 100.0) * m["per_100_diff_lines_hours"]
        + scenarios * m["per_scenario_hours"]
        + tests * m["per_test_hours"]
    )


def calibrate(cfg: dict | None = None) -> dict:
    cfg = cfg or load_json("config/estimates.json")
    rows = []
    for b in cfg["baselines"]:
        raw = _raw_hours(b["tier"], b["files"], b["diff_lines"], b["scenarios"], b["tests"], cfg)
        actual = float(b["human_hours"])
        rows.append(
            {
                "id": b["id"],
                "tier": b["tier"],
                "actual_hours": actual,
                "predicted_raw_hours": round(raw, 3),
                "residual_pct": round((actual - raw) / raw * 100, 1),
                "factor": round(actual / raw, 3),
            }
        )
    mean_actual = sum(r["actual_hours"] for r in rows) / len(rows)
    mean_raw = sum(r["predicted_raw_hours"] for r in rows) / len(rows)
    suggested = round(mean_actual / mean_raw, 3)
    current = float(cfg["model"].get("calibration_factor", 1.0))
    return {
        "rows": rows,
        "current_factor": current,
        "suggested_factor": suggested,
        "mean_abs_residual_pct": round(sum(abs(r["residual_pct"]) for r in rows) / len(rows), 1),
        "sample_size": len(rows),
    }


def apply_factor(cfg: dict, factor: float) -> dict:
    cfg = dict(cfg)
    cfg["model"] = dict(cfg["model"])
    cfg["model"]["calibration_factor"] = round(float(factor), 3)
    return cfg

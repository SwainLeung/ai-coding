# -*- coding: utf-8 -*-
"""CLI：用试点实测校准估算系数。"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.calibrate import apply_factor, calibrate  # noqa: E402
from vibe_delivery.constants import load_json  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Calibrate estimation factor from pilot baselines.")
    parser.add_argument("--write", action="store_true", help="Write suggested factor into config/estimates.json")
    args = parser.parse_args(argv)

    cfg = load_json("config/estimates.json")
    result = calibrate(cfg)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if not args.write:
        print("dry-run: pass --write to update calibration_factor")
        return 0
    if abs(result["suggested_factor"] - result["current_factor"]) < 0.001:
        print("factor already up to date")
        return 0
    updated = apply_factor(cfg, result["suggested_factor"])
    path = ROOT / "config" / "estimates.json"
    path.write_text(json.dumps(updated, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"calibration_factor: {result['current_factor']} -> {result['suggested_factor']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

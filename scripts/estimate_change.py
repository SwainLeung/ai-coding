# -*- coding: utf-8 -*-
"""CLI：按 T1/T2 基线与变更规模估算工期。"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.estimate import estimate  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Estimate delivery hours from pilot baselines.")
    parser.add_argument("--tier", choices=["T0", "T1", "T2"], required=True)
    parser.add_argument("--files", type=int, default=2)
    parser.add_argument("--diff-lines", type=int, default=50)
    parser.add_argument("--scenarios", type=int, default=1)
    parser.add_argument("--tests", type=int, default=5)
    args = parser.parse_args(argv)
    try:
        result = estimate(args.tier, args.files, args.diff_lines, args.scenarios, args.tests)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

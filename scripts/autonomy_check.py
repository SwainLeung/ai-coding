# -*- coding: utf-8 -*-
"""CLI for A5: assess one-way door and autonomy level (classification only)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.autonomy import assess, load_policy  # noqa: E402


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Assess one-way door and autonomy matrix for one change manifest")
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--tiers", type=Path, default=ROOT / "config" / "tiers.json")
    parser.add_argument("--policy", type=Path, default=ROOT / "config" / "autonomy-policy.json")
    parser.add_argument("--verification-status", default=None)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)
    manifest = json.loads(args.manifest.read_text(encoding="utf-8-sig"))
    tiers = json.loads(args.tiers.read_text(encoding="utf-8-sig"))
    report = assess(manifest, tiers, load_policy(args.policy), verification_status=args.verification_status)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

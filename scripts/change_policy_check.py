# -*- coding: utf-8 -*-
"""Validate the hash-bound change policy chain before or after apply."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.change_policy import render_markdown, validate_change  # noqa: E402


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Check local map / self-review / human approval / apply / verification")
    parser.add_argument("--change", required=True, type=Path)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)
    change = json.loads(args.change.read_text(encoding="utf-8-sig"))
    report = validate_change(change, args.root)
    if args.out:
        out = args.out; out.mkdir(parents=True, exist_ok=True)
        (out / "CHANGE_POLICY_REPORT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (out / "CHANGE_POLICY_REPORT.md").write_text(render_markdown(report), encoding="utf-8")
    print(json.dumps({"ok": report["status"] == "pass", "status": report["status"], "stage": report["stage"], "errors": report["errors"], "warnings": report["warnings"], "next_action": report["next_action"]}, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())

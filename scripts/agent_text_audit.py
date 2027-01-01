# -*- coding: utf-8 -*-
"""Built-in CLI: Agent text inventory and blind-ablation preregistration."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.agent_text_audit import build_inventory, build_preregistration, render_inventory_markdown, render_preregistration_markdown  # noqa: E402


def _write(out: Path, name: str, text: str) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / name).write_text(text, encoding="utf-8")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="agent-text-audit")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("inventory", help="Read-only inventory of agent-facing text")
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p = sub.add_parser("preregister", help="Write a blind-ablation preregistration")
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--tasks-file", type=Path, default=None)
    p.add_argument("--threshold-points", type=int, default=2)
    p.add_argument("--runs-per-condition", type=int, default=3)
    args = parser.parse_args(argv)
    if args.command == "inventory":
        report = build_inventory(args.root)
        _write(args.out, "agent-text-inventory.json", json.dumps(report, ensure_ascii=False, indent=2) + "\n")
        _write(args.out, "agent-text-inventory.md", render_inventory_markdown(report))
        print(json.dumps({"ok": True, "summary": report["summary"], "out": str(args.out.resolve())}, ensure_ascii=False, indent=2))
        return 0
    tasks = None
    if args.tasks_file:
        data = json.loads(args.tasks_file.read_text(encoding="utf-8-sig"))
        tasks = data.get("tasks", data) if isinstance(data, dict) else data
    report = build_preregistration(tasks, threshold_points=args.threshold_points, runs_per_condition=args.runs_per_condition)
    _write(args.out, "ablation-preregistration.json", json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    _write(args.out, "ablation-preregistration.md", render_preregistration_markdown(report))
    print(json.dumps({"ok": True, "status": report["status"], "preregistration_hash": report["preregistration_hash"], "out": str(args.out.resolve())}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

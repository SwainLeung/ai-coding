# -*- coding: utf-8 -*-
"""CLI for materializing isolated A/B/C ablation condition directories."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from vibe_delivery.agent_text_ablation import materialize, prepare_all, render_scorecard_markdown, score_conditions  # noqa: E402


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="agent-text-ablation")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare", help="Copy a source repo into a fresh A/B/C condition directory")
    p.add_argument("--source", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--condition", required=True, choices=["A", "B", "C"])
    p.add_argument("--domain-doc", action="append", default=None, help="B condition: repeatable relative doc path to keep")
    p = sub.add_parser("prepare-all", help="Create runs-per-condition copies for A/B/C")
    p.add_argument("--source", required=True, type=Path)
    p.add_argument("--out-base", required=True, type=Path)
    p.add_argument("--runs", type=int, default=3)
    p.add_argument("--domain-doc", action="append", default=None)
    p = sub.add_parser("score", help="Aggregate externally recorded scores with the preregistered rule")
    p.add_argument("--prereg", required=True, type=Path)
    p.add_argument("--scores", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    args = parser.parse_args(argv)
    if args.command == "prepare":
        try:
            report = materialize(args.source, args.out, args.condition, domain_docs=args.domain_doc)
        except (FileExistsError, ValueError) as exc:
            print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
            return 2
        print(json.dumps({"ok": True, "condition": report["condition"], "workspace": report["workspace"], "removed_files": len(report["removed_files"]), "kept_agent_files": report["kept_agent_files"]}, ensure_ascii=False, indent=2))
        return 0
    if args.command == "prepare-all":
        try:
            manifest = prepare_all(args.source, args.out_base, runs=args.runs, domain_docs=args.domain_doc)
        except (FileExistsError, ValueError) as exc:
            print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
            return 2
        print(json.dumps({"ok": True, "runs_per_condition": manifest["runs_per_condition"], "workspaces": len(manifest["workspaces"]), "out_base": str(args.out_base.resolve())}, ensure_ascii=False, indent=2))
        return 0
    prereg = json.loads(args.prereg.read_text(encoding="utf-8-sig"))
    scores = json.loads(args.scores.read_text(encoding="utf-8-sig"))
    report = score_conditions(prereg, scores)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "ablation-scorecard.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (args.out / "ablation-scorecard.md").write_text(render_scorecard_markdown(report), encoding="utf-8")
    print(json.dumps({"ok": report["status"] == "scored", "status": report["status"], "recommendations": {k: v["recommendation"] for k, v in report["tasks"].items()}, "errors": report["errors"]}, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "scored" else 1


if __name__ == "__main__":
    raise SystemExit(main())

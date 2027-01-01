# -*- coding: utf-8 -*-
"""CLI for materializing isolated A/B/C ablation condition directories."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from vibe_delivery.agent_text_ablation import materialize  # noqa: E402


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="agent-text-ablation")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare", help="Copy a source repo into a fresh A/B/C condition directory")
    p.add_argument("--source", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--condition", required=True, choices=["A", "B", "C"])
    p.add_argument("--domain-doc", action="append", default=None, help="B condition: repeatable relative doc path to keep")
    args = parser.parse_args(argv)
    try:
        report = materialize(args.source, args.out, args.condition, domain_docs=args.domain_doc)
    except (FileExistsError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        return 2
    print(json.dumps({"ok": True, "condition": report["condition"], "workspace": report["workspace"], "removed_files": len(report["removed_files"]), "kept_agent_files": report["kept_agent_files"]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# -*- coding: utf-8 -*-
"""CLI for A1/A2: failure -> rule proposals and the pattern registry."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.failure_to_rule import DEFAULT_MIN_COUNT, dump, propose_rules, render_markdown  # noqa: E402
from vibe_delivery.pattern_registry import ingest_failures, load_registry, summarize, write_registry  # noqa: E402


def _failures(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if isinstance(data, dict):
        data = data.get("failures", [])
    if not isinstance(data, list):
        raise ValueError("input must be a list or {'failures': [...]}")
    return [item for item in data if isinstance(item, dict)]


def cmd_propose(args) -> int:
    failures = _failures(args.input)
    report = propose_rules(failures, min_count=args.min_count)
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    (out / "FAILURE_RULE_PROPOSALS.json").write_text(dump(report), encoding="utf-8")
    (out / "FAILURE_RULE_PROPOSALS.md").write_text(render_markdown(report), encoding="utf-8")
    registry_summary = None
    if args.registry:
        registry = ingest_failures(load_registry(args.registry), failures, min_count=args.min_count)
        if args.write_registry:
            write_registry(args.registry, registry)
        registry_summary = registry.get("summary")
    print(json.dumps({"ok": True, "summary": report["summary"], "registry": registry_summary, "written": [str(out / "FAILURE_RULE_PROPOSALS.json"), str(out / "FAILURE_RULE_PROPOSALS.md")], "registry_written": bool(args.registry and args.write_registry), "auto_apply": False}, ensure_ascii=False, indent=2))
    return 0


def cmd_registry(args) -> int:
    registry = load_registry(args.registry)
    if args.input:
        registry = ingest_failures(registry, _failures(args.input), min_count=args.min_count)
        if args.write:
            write_registry(args.registry, registry)
    print(summarize(registry) if args.markdown else json.dumps(registry, ensure_ascii=False, indent=2))
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="failure-to-rule")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("propose", help="Group repeated failures into proposal-only rules")
    p.add_argument("--input", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--registry", type=Path, default=None)
    p.add_argument("--write-registry", action="store_true")
    p.add_argument("--min-count", type=int, default=DEFAULT_MIN_COUNT)
    p.set_defaults(func=cmd_propose)
    p = sub.add_parser("registry", help="Inspect or ingest the pattern registry")
    p.add_argument("--registry", required=True, type=Path)
    p.add_argument("--input", type=Path, default=None)
    p.add_argument("--write", action="store_true")
    p.add_argument("--markdown", action="store_true")
    p.add_argument("--min-count", type=int, default=DEFAULT_MIN_COUNT)
    p.set_defaults(func=cmd_registry)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())

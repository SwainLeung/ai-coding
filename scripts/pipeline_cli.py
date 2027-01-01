# -*- coding: utf-8 -*-
"""CLI for the vibe-delivery host-level pipeline orchestrator."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.pipeline import PipelineError, load_plugin_manifests, run_pipeline, validate_pipeline  # noqa: E402


def cmd_plugins(args) -> int:
    manifests = load_plugin_manifests((args.plugins_dir or ROOT / "plugins").resolve())
    rows = []
    for plugin_id, manifest in sorted(manifests.items()):
        execution = manifest.get("execution") or {}
        rows.append({"id": plugin_id, "version": manifest.get("version"), "kind": manifest.get("kind") or "runtime", "execution": execution})
    print(json.dumps({"schema_version": "vibe-delivery-pipeline-plugins@1.0.0", "plugins": rows}, ensure_ascii=False, indent=2))
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="vibe-delivery-pipeline")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("plugins", help="List plugin execution contracts")
    p.add_argument("--plugins-dir", type=Path, default=None)
    p = sub.add_parser("validate", help="Validate a pipeline JSON")
    p.add_argument("--pipeline", required=True, type=Path)
    p.add_argument("--plugins-dir", type=Path, default=None)
    p = sub.add_parser("run", help="Run a DAG pipeline")
    p.add_argument("--pipeline", required=True, type=Path)
    p.add_argument("--run-dir", type=Path, default=None)
    p.add_argument("--run-id", default=None)
    p.add_argument("--approve", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--max-concurrency", type=int, default=None)
    p.add_argument("--summary-chars", type=int, default=None)
    args = parser.parse_args(argv)
    if args.command == "plugins":
        return cmd_plugins(args)
    if args.command == "validate":
        pipeline = json.loads(args.pipeline.read_text(encoding="utf-8-sig"))
        errors = validate_pipeline(pipeline, ROOT, args.plugins_dir)
        print(json.dumps({"ok": not errors, "errors": errors}, ensure_ascii=False, indent=2))
        return 0 if not errors else 1
    try:
        report = run_pipeline(args.pipeline, root=ROOT, run_dir=args.run_dir, run_id=args.run_id, approve=args.approve, dry_run=args.dry_run, max_concurrency=args.max_concurrency, summary_chars=args.summary_chars)
    except PipelineError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        return 2
    print(json.dumps({"ok": report["status"] == "passed", "run_id": report["run_id"], "status": report["status"], "elapsed_ms": report["elapsed_ms"], "errors": report["errors"], "nodes": [{"id": n["id"], "status": n["status"], "mode": n["mode"], "cache_hit": n["cache_hit"], "elapsed_ms": n["elapsed_ms"], "artifacts": len(n["artifacts"])} for n in report["nodes"]]}, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())

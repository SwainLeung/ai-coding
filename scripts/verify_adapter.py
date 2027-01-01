# -*- coding: utf-8 -*-
"""CLI for A3: run a generic verification adapter and write VERIFICATION.json."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.verification import run_adapter  # noqa: E402


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Run a project-defined verification adapter (tests/e2e/Playwright/health check)")
    parser.add_argument("--adapter", required=True, type=Path)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args(argv)
    adapter = json.loads(args.adapter.read_text(encoding="utf-8-sig"))
    report = run_adapter(adapter, root=args.root, out_dir=args.out)
    print(json.dumps({"ok": report["status"] == "pass", "status": report["status"], "adapter_id": report["adapter_id"], "checks": report["checks"], "runtime_errors": report["runtime_errors"], "compare_status": report["compare_status"], "out": str(args.out.resolve())}, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())

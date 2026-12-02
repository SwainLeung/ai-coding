# -*- coding: utf-8 -*-
"""对任意变更包跑门禁并记录指标（试点测量用）。

用法：
  python scripts/audit_change.py --change examples/PILOT-AINOVEL-001-candidate-archive \
      --out reports/pilot/ai-novel/gate-run.json
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.package import run_package  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run gates for one change package and record metrics.")
    parser.add_argument("--change", required=True)
    parser.add_argument("--out", default=None)
    args = parser.parse_args(argv)

    started = time.perf_counter()
    result = run_package(ROOT, args.change)
    elapsed = round(time.perf_counter() - started, 2)

    executed = [g for g in result["gates"] if g["status"] != "skip"]
    payload = {
        "schema_version": "vibe-delivery-gate-run@1.0.0",
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "change": args.change,
        "change_id": result["change_id"],
        "tier": result["computed_tier"],
        "status": result["status"],
        "audit_seconds": elapsed,
        "executed_gates": len(executed),
        "gate_cost_seconds": sum(g["cost_seconds"] for g in executed),
        "gates": [{"id": g["gate_id"], "status": g["status"], "cost": g["cost_seconds"]} for g in result["gates"]],
        "mutation": {
            "score": result["mutation"]["score"],
            "killed": result["mutation"]["killed"],
            "total": result["mutation"]["total"],
        },
        "findings": [
            {"gate": f["gate"], "severity": f["severity"], "title": f["title"]}
            for f in result["findings"]
        ],
    }
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        f"{payload['change_id']}  tier={payload['tier']}  status={payload['status']}  "
        f"gates={len(executed)}  wall={elapsed}s  mutation={payload['mutation']['killed']}/{payload['mutation']['total']}"
    )
    for gate in result["gates"]:
        if gate["status"] != "pass":
            print(f"  [{gate['status']}] {gate['gate_id']}: {gate['detail'][:100]}")
    if args.out:
        print(f"evidence: {args.out}")
    return 0 if result["status"] == "pass" else 2


if __name__ == "__main__":
    raise SystemExit(main())

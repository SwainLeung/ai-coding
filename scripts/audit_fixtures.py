# -*- coding: utf-8 -*-
"""三级门禁矩阵：对 examples/ 下所有变更包跑门禁并核对预期。

失败即返回 1，用于 CI 证明“分级真的会改变启用门禁与成本”，而不只是单元测试。
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.package import run_package  # noqa: E402

EXPECTED = [
    {
        "dir": "examples/CHG-2026-001-coupon",
        "id": "CHG-2026-001",
        "status": "pass",
        "computed_tier": "T2",
        "executed": 14,
        "cost": 209,
        "must_skip": [],
    },
    {
        "dir": "examples/CHG-2026-002-docs",
        "id": "CHG-2026-002",
        "status": "pass",
        "computed_tier": "T0",
        "executed": 5,
        "cost": 10,
        "must_skip": ["G-BDD-01", "G-TDD-01", "G-MUT-01", "G-ORACLE-01", "G-REVIEW-01"],
    },
    {
        "dir": "examples/CHG-2026-003-downgrade",
        "id": "CHG-2026-003",
        "status": "fail",
        "computed_tier": "T2",
        "executed": 5,
        "cost": 10,
        "must_skip": ["G-BDD-01", "G-MUT-01"],
    },
    {
        "dir": "examples/CHG-2026-004-t1-readingtime",
        "id": "CHG-2026-004",
        "status": "pass",
        "computed_tier": "T1",
        "executed": 10,
        "cost": 70,
        "must_skip": ["G-SPEC-L3", "G-ORACLE-01", "G-MUT-01", "G-REVIEW-01"],
    },
    {
        "dir": "examples/PILOT-AINOVEL-001-candidate-archive",
        "id": "PILOT-AINOVEL-001",
        "status": "pass",
        "computed_tier": "T2",
        "executed": 14,
        "cost": 209,
        "must_skip": [],
    },
]


def main() -> int:
    rows = []
    failures = []
    for spec in EXPECTED:
        result = run_package(ROOT, spec["dir"])
        executed = [g for g in result["gates"] if g["status"] != "skip"]
        skipped = {g["gate_id"] for g in result["gates"] if g["status"] == "skip"}
        cost = sum(g["cost_seconds"] for g in executed)
        row = {
            "change_id": spec["id"],
            "declared_tier": result["declared_tier"],
            "computed_tier": result["computed_tier"],
            "status": result["status"],
            "executed_gates": len(executed),
            "cost_seconds": cost,
            "skipped": sorted(skipped),
        }
        rows.append(row)
        checks = [
            ("status", result["status"], spec["status"]),
            ("computed_tier", result["computed_tier"], spec["computed_tier"]),
            ("executed", len(executed), spec["executed"]),
            ("cost", cost, spec["cost"]),
        ]
        for name, actual, expected in checks:
            if actual != expected:
                failures.append(f"{spec['id']} {name}: {actual!r} != {expected!r}")
        for gate_id in spec["must_skip"]:
            if gate_id not in skipped:
                failures.append(f"{spec['id']} expected {gate_id} to be skipped")

    payload = {
        "schema_version": "vibe-delivery-fixture-matrix@1.0.0",
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "status": "pass" if not failures else "fail",
        "rows": rows,
        "failures": failures,
    }
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports" / "fixture-matrix.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print(f"{'change':16} {'tier':4} {'status':7} {'gates':5} {'cost':5}")
    for row in rows:
        print(
            f"{row['change_id']:16} {row['computed_tier']:4} {row['status']:7} "
            f"{row['executed_gates']:5} {row['cost_seconds']:4}s"
        )
    if failures:
        print("\nFAILURES:")
        for failure in failures:
            print(" -", failure)
        return 1
    print("\nmatrix: pass")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

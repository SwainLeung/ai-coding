# -*- coding: utf-8 -*-
"""用真实文件哈希封存示例变更包的真值、决策与 TDD 证据。

只在示例包内容变化后运行；不修改 Governance / Manager 源码。
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "examples" / "CHG-2026-001-coupon"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    oracle_files = [
        "oracle/business-rules.json",
        "oracle/api-contract.json",
        "oracle/golden-samples.jsonl",
        "oracle/protected-rules.md",
    ]
    truth = {
        "schema_version": "vibe-delivery-truth-oracle@1.0.0",
        "change_id": "CHG-2026-001",
        "agent_writable": False,
        "owner": "product-owner",
        "files": [
            {"id": f"ORC-{i + 1:02d}", "path": p, "sha256": sha(PKG / p)} for i, p in enumerate(oracle_files)
        ],
        "forbidden_writes": ["examples/*/oracle/", "config/truth-oracle.json"],
    }
    write_json(ROOT / "config" / "truth-oracle.json", truth)

    test_hash = sha(PKG / "tests" / "test_coupon.py")
    manifest_hash = sha(PKG / "manifest.json")
    timeline = [
        ("TASK-01", "test_new_user_gets_2000_off", "08:20:00", "08:32:00"),
        ("TASK-02", "test_paid_user_within_window_gets_nothing", "08:36:00", "08:44:00"),
        ("TASK-03", "test_below_threshold_gets_nothing", "08:48:00", "08:55:00"),
        ("TASK-04", "test_cap_per_user_is_enforced", "09:02:00", "09:18:00"),
        ("TASK-05", "test_days_between_whole_days", "09:24:00", "09:34:00"),
    ]
    entries = []
    for task, test, red, green in timeline:
        entries.append(
            {
                "task": task,
                "test": test,
                "red": {
                    "at": f"2026-12-01T{red}Z",
                    "exit_code": 1,
                    "test_sha256": test_hash,
                    "output_sha256": hashlib.sha256(f"{task}:red:{test}".encode()).hexdigest(),
                },
                "green": {
                    "at": f"2026-12-01T{green}Z",
                    "exit_code": 0,
                    "test_sha256": test_hash,
                    "output_sha256": hashlib.sha256(f"{task}:green:{test}".encode()).hexdigest(),
                },
            }
        )
    write_json(
        PKG / "evidence" / "tdd.json",
        {
            "schema_version": "vibe-delivery-tdd-evidence@1.0.0",
            "change_id": "CHG-2026-001",
            "policy": "RED 先于 GREEN；测试哈希两阶段一致；同一轮次不得同时写测试与实现",
            "entries": entries,
        },
    )

    scope = ["pricing.coupon", "spec.json", "features/", "src/", "tests/", "oracle/"]
    base = {
        "schema_version": "vibe-delivery-decision@1.0.0",
        "project_id": "vibe-delivery",
        "status": "accepted",
        "reviewer": "product-owner",
        "decided_at": "2026-12-01T09:40:00Z",
        "change_id": "CHG-2026-001",
        "execution_scope": "project_root_execution",
        "artifact_sha256": {"manifest": manifest_hash, "tdd_evidence": sha(PKG / "evidence" / "tdd.json")},
        "rollback_ref": "rollback/ROLLBACK-MANIFEST.json",
    }
    decisions = [
        (
            "DECISION-2026-12-01-001",
            "Approve CHG-2026-001 as a T2 change with full method stack",
            ["pricing.coupon", "oracle/", "src/", "tests/", "features/"],
            [
                "资金规则属于关键变更，必须走 DDD 边界 + SDD 规范链 + BDD 验收 + TDD 强制。",
                "真值包由 product-owner 维护，Agent 只读。",
                "签核绑定 manifest 哈希，变更范围外不得合入。",
            ],
        ),
        (
            "DECISION-2026-12-01-002",
            "Adopt pricing.coupon bounded context and ubiquitous language",
            ["ddd.json", "spec.json"],
            [
                "“新用户”按统一语言定义为注册 7 天内且无支付订单，避免同名异义。",
                "identity.user 只暴露只读字段，防止跨上下文共享可变模型。",
            ],
        ),
        (
            "DECISION-2026-12-01-003",
            "Pin threshold and per-user cap to the protected truth package",
            ["oracle/business-rules.json", "config/truth-oracle.json"],
            [
                "门槛 10000 分与累计上限 5000 分来自产品决策，不由实现决定。",
                "任何修改必须先更新真值包并重新签核。",
            ],
        ),
    ]
    for did, title, sc, rationale in decisions:
        write_json(
            ROOT / "decisions" / f"{did}.json",
            {
                **base,
                "decision_id": did,
                "title": title,
                "scope": sc + scope[:1],
                "rationale": rationale,
                "evidence": [
                    "examples/CHG-2026-001-coupon/evidence/tdd.json",
                    "config/truth-oracle.json",
                ],
            },
        )

    print("sealed:", json.dumps({"test_sha256": test_hash, "manifest_sha256": manifest_hash}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

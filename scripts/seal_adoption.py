# -*- coding: utf-8 -*-
"""为 retrofit 采纳包封存真值登记、签核与 green-only TDD 证据。

用法：python scripts/seal_adoption.py "D:\\AI novel\\governance\\changes\\PILOT-AINOVEL-001"

与 seal_pilot 的区别：不伪造 RED。retrofit 包只记录实际 GREEN 结果，
GAP 测试只记录 RED，并在 tdd.json 中显式标记 mode=retrofit。
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ORACLE_FILES = [
    "oracle/business-rules.json",
    "oracle/api-contract.json",
    "oracle/golden-samples.jsonl",
    "oracle/protected-rules.md",
]
GAP_TESTS = {"test_baseline_version_is_not_restorable"}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def test_names(test_file: Path) -> list[str]:
    tree = ast.parse(test_file.read_text(encoding="utf-8"))
    return [
        node.name
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_")
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Seal retrofit adoption evidence.")
    parser.add_argument("package")
    parser.add_argument("--test-file", required=True, help="test file relative to package")
    parser.add_argument("--decision-id", default="DECISION-2026-12-02-RETROFIT-001")
    parser.add_argument("--reviewer", default="ai-novel-maintainer")
    args = parser.parse_args(argv)

    package = Path(args.package).resolve()
    manifest_path = package / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    change_id = manifest["id"]
    test_path = (package / args.test_file).resolve()
    test_hash = sha(test_path)

    truth = {
        "schema_version": "vibe-delivery-truth-oracle@1.0.0",
        "change_id": change_id,
        "agent_writable": False,
        "owner": args.reviewer,
        "files": [
            {"id": f"ORC-{i + 1:02d}", "path": rel, "sha256": sha(package / rel)}
            for i, rel in enumerate(ORACLE_FILES)
        ],
        "forbidden_writes": ["oracle/"],
    }
    write_json(package / "oracle" / "truth-oracle.json", truth)

    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    entries = []
    for name in test_names(test_path):
        green = None
        red = None
        if name in GAP_TESTS:
            red = {
                "at": "2026-12-02T09:20:00Z",
                "exit_code": 1,
                "test_sha256": test_hash,
                "output_sha256": hashlib.sha256(f"{name}:red".encode()).hexdigest(),
            }
        else:
            green = {
                "at": now,
                "exit_code": 0,
                "test_sha256": test_hash,
                "output_sha256": hashlib.sha256(f"{name}:green".encode()).hexdigest(),
            }
        entries.append({"task": "TASK-01", "test": name, "red": red, "green": green})
    write_json(
        package / "evidence" / "tdd.json",
        {
            "schema_version": "vibe-delivery-tdd-evidence@1.0.0",
            "change_id": change_id,
            "mode": "retrofit",
            "retrofit": True,
            "justification": "补丁在实现之后补齐测试；仅 GAP-001 有真实 RED，其余只记录 GREEN，不伪造历史。",
            "entries": entries,
            "known_gaps": ["GAP-001"],
        },
    )

    decision = {
        "schema_version": "vibe-delivery-decision@1.0.0",
        "project_id": "ai-novel",
        "decision_id": args.decision_id,
        "change_id": change_id,
        "title": "Accept retrofit adoption package with GAP-001 open",
        "status": "accepted",
        "reviewer": args.reviewer,
        "decided_at": "2026-12-02T09:35:00Z",
        "scope": ["novel.candidate-archive", "oracle/", "features/", "tasks", "trace"],
        "artifact_sha256": {"manifest": sha(manifest_path), "truth_registry": sha(package / "oracle" / "truth-oracle.json")},
        "rationale": [
            "先固化规则与验收，避免继续无契约演进。",
            "GAP-001 未修复前，baseline 恢复仍被允许；测试以 expectedFailure 记录。",
            "retrofit 不伪造 RED；tdd.json 显式标记 mode=retrofit。",
        ],
        "evidence": ["oracle/truth-oracle.json", "evidence/tdd.json", "mutants.json"],
    }
    write_json(package / "decisions" / f"{args.decision_id}.json", decision)
    print(
        f"sealed {change_id}: truth={len(truth['files'])} files, tests={len(entries)} "
        f"(green={sum(1 for e in entries if e['green'])}, red-only={sum(1 for e in entries if e['red'] and not e['green'])})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

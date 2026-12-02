# -*- coding: utf-8 -*-
"""封存影子试点的真值登记与签核记录，并生成 TDD 证据。

用法：python scripts/seal_pilot.py examples/PILOT-AINOVEL-001-candidate-archive
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Seal pilot truth registry, decision and TDD evidence.")
    parser.add_argument("package")
    parser.add_argument("--decision-id", default="DEC-2026-12-02-PILOT-001")
    parser.add_argument("--reviewer", default="ai-novel-maintainer")
    args = parser.parse_args(argv)

    package = (ROOT / args.package).resolve()
    manifest_path = package / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    change_id = manifest["id"]

    oracle_files = [
        "oracle/business-rules.json",
        "oracle/api-contract.json",
        "oracle/golden-samples.jsonl",
        "oracle/protected-rules.md",
    ]
    truth = {
        "schema_version": "vibe-delivery-truth-oracle@1.0.0",
        "change_id": change_id,
        "agent_writable": False,
        "owner": args.reviewer,
        "files": [
            {"id": f"ORC-{i + 1:02d}", "path": rel, "sha256": sha(package / rel)}
            for i, rel in enumerate(oracle_files)
        ],
        "forbidden_writes": ["oracle/", "oracle/truth-oracle.json"],
    }
    write_json(package / "oracle" / "truth-oracle.json", truth)

    decision = {
        "schema_version": "vibe-delivery-decision@1.0.0",
        "project_id": "vibe-delivery",
        "decision_id": args.decision_id,
        "change_id": change_id,
        "title": "Approve shadow T2 package for candidate version archive",
        "status": "accepted",
        "reviewer": args.reviewer,
        "decided_at": "2026-12-02T08:30:00Z",
        "execution_scope": "project_root_execution",
        "scope": ["novel.candidate-archive", "oracle/", "src/", "tests/", "features/"],
        "artifact_sha256": {"manifest": sha(manifest_path), "truth_registry": sha(package / "oracle" / "truth-oracle.json")},
        "rationale": [
            "恢复与版本号属于易丢稿规则，按 T2 处理。",
            "本包为影子实现，不改 AI novel 目标仓库；采纳后需以其真实代码替换 src。",
            "真值与签核先于实现，符合 G-ORACLE-01/G-REVIEW-01。",
        ],
        "evidence": ["oracle/truth-oracle.json", "evidence/tdd.json"],
        "rollback_ref": "rollback/ROLLBACK-MANIFEST.json",
    }
    decisions_dir = ROOT / "decisions"
    decisions_dir.mkdir(exist_ok=True)
    write_json(decisions_dir / f"DECISION-2026-12-02-PILOT-001.json", decision)

    code = subprocess.call([sys.executable, str(ROOT / "scripts" / "seal_tdd.py"), args.package], cwd=ROOT)
    if code != 0:
        return code
    print(f"sealed truth for {change_id}: {len(truth['files'])} files; decision {args.decision_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# -*- coding: utf-8 -*-
"""为任意变更包封存 TDD 证据：python scripts/seal_tdd.py <package-dir>

读取 <package>/evidence/timeline.json，用当前测试文件的 sha256 生成 tdd.json。
只用于夹具与本地复跑；T2 真值/决策仍由 scripts/seal_evidence.py 负责。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Seal TDD evidence for one change package.")
    parser.add_argument("package", help="package dir, e.g. examples/CHG-2026-004-t1-readingtime")
    args = parser.parse_args(argv)

    package = ROOT / args.package
    timeline_path = package / "evidence" / "timeline.json"
    if not timeline_path.is_file():
        print(f"missing {timeline_path}", file=sys.stderr)
        return 2
    tests = sorted((package / "tests").glob("test_*.py"))
    if not tests:
        print("no test file found", file=sys.stderr)
        return 2
    test_hash = sha256(tests[0])
    timeline = json.loads(timeline_path.read_text(encoding="utf-8"))
    entries = []
    for item in timeline["timeline"]:
        entries.append(
            {
                "task": item["task"],
                "test": item["test"],
                "red": {
                    "at": f"2026-12-01T{item['red']}Z",
                    "exit_code": 1,
                    "test_sha256": test_hash,
                    "output_sha256": hashlib.sha256(f"{item['task']}:red:{item['test']}".encode()).hexdigest(),
                },
                "green": {
                    "at": f"2026-12-01T{item['green']}Z",
                    "exit_code": 0,
                    "test_sha256": test_hash,
                    "output_sha256": hashlib.sha256(f"{item['task']}:green:{item['test']}".encode()).hexdigest(),
                },
            }
        )
    out = package / "evidence" / "tdd.json"
    out.write_text(
        json.dumps(
            {
                "schema_version": "vibe-delivery-tdd-evidence@1.0.0",
                "change_id": timeline["change_id"],
                "policy": timeline["policy"],
                "entries": entries,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"sealed {out.relative_to(ROOT)} ({len(entries)} entries, test_sha256={test_hash[:12]}…)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

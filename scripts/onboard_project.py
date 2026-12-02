# -*- coding: utf-8 -*-
"""为一个新项目生成采纳包骨架（默认 dry-run，只写 governance/changes/<id>/）。

用法：
  python scripts/onboard_project.py --root "D:\\SomeProject" --id PILOT-SOMEPROJECT-001
  python scripts/onboard_project.py --root ... --id ... --tier T2 --write

安全边界：
- 只在 <root>/governance/changes/<id>/ 下写文件；
- 不修改业务代码、配置、CI；
- 目标已存在 manifest.json 时拒绝覆盖。
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.estimate import estimate  # noqa: E402

TEMPLATES = {
    "manifest.json": """{
  "schema_version": "vibe-delivery-change@1.0.0",
  "id": "{change_id}",
  "title": "TODO: 一句话说明变更",
  "owner": "TODO-owner",
  "declared_tier": "{tier}",
  "tier_reason": "TODO: 为什么是这个分级",
  "signals": [],
  "diff_lines": 0,
  "files": [],
  "known_gaps": ["GAP-001"],
  "created_at": "{now}"
}
""",
    "spec.json": """{
  "schema_version": "vibe-delivery-spec@1.0.0",
  "spec_version": "0.1.0",
  "level": "L1",
  "change_id": "{change_id}",
  "intent": "TODO: 做什么、为什么",
  "scope": ["TODO"],
  "non_goals": ["TODO"],
  "acceptance": ["TODO: 可观察、可测试"],
  "requirements": []
}
""",
    "ddd.json": """{
  "schema_version": "vibe-delivery-ddd@1.0.0",
  "bounded_context": "TODO.context",
  "contexts": [
    {"name": "TODO.context", "responsibility": "TODO"}
  ],
  "language": {
    "术语1": "TODO 定义",
    "术语2": "TODO 定义",
    "术语3": "TODO 定义"
  },
  "invariants": [
    "TODO 不变量1",
    "TODO 不变量2"
  ]
}
""",
    "features/change.feature": """# language: zh-CN
功能: TODO 功能名

  @req:REQ-001 @test:test_todo
  场景: TODO 场景
    假如 TODO 前置条件
    当 TODO 动作
    那么 TODO 可观察结果
""",
    "tasks.json": """{
  "schema_version": "vibe-delivery-tasks@1.0.0",
  "change_id": "{change_id}",
  "tasks": [
    {
      "id": "TASK-01",
      "req": "REQ-001",
      "title": "TODO",
      "files": [],
      "test": "test_todo",
      "depends_on": []
    }
  ]
}
""",
    "trace.json": """{
  "schema_version": "vibe-delivery-trace@1.0.0",
  "change_id": "{change_id}",
  "links": [
    {
      "req": "REQ-001",
      "task": "TASK-01",
      "files": [],
      "tests": ["test_todo"],
      "status": "draft"
    }
  ]
}
""",
    "README.md": """# {change_id} · 采纳包骨架

由 `scripts/onboard_project.py` 生成。填写顺序：

1. `manifest.json`：范围、负责人、分级理由
2. `spec.json` + `ddd.json`：做什么、边界与不变量
3. `features/`：Gherkin 场景（`@req` / `@test`）
4. `tasks.json` + `trace.json`：任务与链路
5. 测试先 RED 再实现 GREEN；补 `evidence/tdd.json`
6. T2 需 `oracle/` 真值、`mutants.json`、`decisions/` 签核

验证：`python -c "import json,pathlib;[json.loads(p.read_text(encoding='utf-8')) for p in pathlib.Path('.').rglob('*.json')]"`
""",
}


def scaffold(root: Path, project_id: str, tier: str, write: bool) -> dict:
    target = root / "governance" / "changes" / project_id
    manifest = target / "manifest.json"
    if manifest.exists():
        raise FileExistsError(f"{manifest} already exists; refusing to overwrite")
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    files = {
        rel: content.replace("{change_id}", project_id).replace("{tier}", tier).replace("{now}", now)
        for rel, content in TEMPLATES.items()
    }
    if write:
        for rel, content in files.items():
            path = target / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
    return {
        "root": str(root),
        "change_id": project_id,
        "tier": tier,
        "target": str(target),
        "files": list(files),
        "written": write,
        "estimate": estimate(tier, files=3, diff_lines=80, scenarios=1, tests=4),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Scaffold a governance change package for a project.")
    parser.add_argument("--root", required=True)
    parser.add_argument("--id", required=True, dest="project_id")
    parser.add_argument("--tier", choices=["T0", "T1", "T2"], default="T1")
    parser.add_argument("--write", action="store_true", help="Actually create files (default: dry-run)")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"root not found: {root}", file=sys.stderr)
        return 2
    try:
        result = scaffold(root, args.project_id, args.tier, args.write)
    except FileExistsError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    result["mode"] = "write" if args.write else "dry-run"
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if not args.write:
        print("dry-run: pass --write to create the files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

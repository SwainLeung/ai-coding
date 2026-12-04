# -*- coding: utf-8 -*-
"""一键把 SDD/DDD/BDD/TDD 方法栈注入新项目（默认 dry-run）。

在目标项目根执行；只新增缺失文件，不覆盖、不改业务代码。
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "templates" / "spec-kit"
METHOD = ROOT / "templates" / "method-stack"


def _constitution() -> str:
    text = (SPEC / "constitution-template.md").read_text(encoding="utf-8")
    return text.replace("TODO-DATE", date.today().isoformat())


def _method_stack(project_id: str) -> str:
    return f"""# 方法栈（SDD / DDD / BDD / TDD）

项目：`{project_id}`　｜　由 `vibe-delivery/scripts/enable_method_stack.py` 注入。

## 分层

| 分级 | 适用 | 必需产物 |
|---|---|---|
| T0 | 文档/格式，≤2 文件 ≤30 行 | 变更说明 |
| T1 | 单一上下文行为变更 | `spec`（L2）/`ddd`/`feature`/`tasks`/`trace`/`evidence/tdd.json` |
| T2 | 资金、权限、迁移、真值 | T1 + `oracle/` + `mutants.json` + `decisions/` |

## 四层

- **SDD**：`.specify/memory/constitution.md` + `specs/<feature>/spec.md`；无 `NEEDS CLARIFICATION`。
- **DDD**：每个变更声明上下文、统一语言、不变量；不变量必须有测试。
- **BDD**：`features/*.feature`，`@req`/`@test` 映射真实测试名。
- **TDD**：RED→GREEN，测试哈希一致；`evidence/tdd.json`。

## 目录

```text
.specify/memory/constitution.md
specs/<feature>/{{spec,plan,tasks}}.md + checklists/requirements.md
governance/
  METHOD-STACK.md
  ddd/context-map.json
  templates/{{ddd.json,feature.feature,tdd.json,trace.json}}
  changes/<CHANGE-ID>/...
scripts/sdd_check.py
scripts/governance_selfcheck.py
```

## 机检

```powershell
python scripts/sdd_check.py
python scripts/governance_selfcheck.py
```

首次接入允许 0 feature / 0 变更包（warning）；设置 `SDD_STRICT=1` 与 `METHOD_STACK_STRICT=1` 后变为失败。

## 第一个变更

```powershell
python "D:\\AI coding\\vibe-delivery\\scripts\\onboard_project.py" --root . --id PILOT-<PROJECT>-001 --tier T1 --write
```

然后按 `governance/templates/` 填充，先 RED 再 GREEN。
"""


def _ddd_seed(project_id: str) -> str:
    return json.dumps(
        {
            "schema_version": "vibe-delivery-ddd-seed@1.0.0",
            "project_id": project_id,
            "contexts": [{"name": f"{project_id}.core", "responsibility": "TODO: 核心职责"}],
            "language": {"术语": "TODO: 定义", "不变量": "TODO: 约束"},
            "invariants": ["TODO: 不变量1", "TODO: 不变量2"],
        },
        ensure_ascii=False,
        indent=2,
    ) + "\n"


def _workflow(with_tests: bool) -> str:
    tests = "\n      - name: Unit tests\n        run: python -m unittest discover -s tests -v" if with_tests else ""
    return f"""name: method-stack
on:
  push:
  pull_request:
  workflow_dispatch:
permissions:
  contents: read
jobs:
  checks:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.11"
      - name: SDD artifacts
        run: python scripts/sdd_check.py
      - name: Governance self-check
        run: python scripts/governance_selfcheck.py
      - name: BDD scenarios
        run: python scripts/bdd_run.py{tests}
"""


def enable(root: Path, project_id: str, write: bool = False) -> dict:
    target = root.resolve()
    if not target.is_dir():
        raise FileNotFoundError(f"root not found: {target}")

    tests = sorted((target / "tests").glob("test_*.py")) if (target / "tests").is_dir() else []
    has_git = (target / ".git").exists()
    warnings: list[str] = []
    if not has_git:
        warnings.append("not a git repo: PR/rollback/Ruleset unavailable")
    if not tests:
        warnings.append("no tests/test_*.py found: TDD checker will have no test names")

    plan: list[dict] = []

    def add(rel: str, source: Path | None = None, content: str | None = None) -> None:
        dest = target / rel
        if dest.exists():
            plan.append({"path": rel, "action": "skip", "reason": "exists"})
            return
        plan.append({"path": rel, "action": "create"})
        if write:
            dest.parent.mkdir(parents=True, exist_ok=True)
            if source is not None:
                shutil.copyfile(source, dest)
            else:
                dest.write_text(content or "", encoding="utf-8")

    add(".specify/memory/constitution.md", content=_constitution())
    add("governance/METHOD-STACK.md", content=_method_stack(project_id))
    add("governance/ddd/context-map.json", content=_ddd_seed(project_id))
    add(
        "governance/templates/ddd.json",
        content=json.dumps(
            {
                "schema_version": "vibe-delivery-ddd@1.0.0",
                "bounded_context": f"{project_id}.change",
                "contexts": [{"name": f"{project_id}.change", "responsibility": "TODO"}],
                "language": {"术语1": "TODO", "术语2": "TODO", "术语3": "TODO"},
                "invariants": ["TODO 不变量1", "TODO 不变量2"],
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
    )
    add(
        "governance/templates/feature.feature",
        content=f"""# language: zh-CN
功能: TODO 功能名

  @req:REQ-001 @test:test_todo
  场景: TODO 场景
    假如 TODO 前置条件
    当 TODO 动作
    那么 TODO 可观察结果
""",
    )
    add(
        "governance/templates/tdd.json",
        content=json.dumps(
            {
                "schema_version": "vibe-delivery-tdd-evidence@1.0.0",
                "change_id": "TODO",
                "mode": "tdd-real",
                "entries": [
                    {
                        "task": "TASK-01",
                        "test": "test_todo",
                        "red": {"at": "TODO", "exit_code": 1, "test_sha256": "TODO", "output_sha256": "TODO"},
                        "green": {"at": "TODO", "exit_code": 0, "test_sha256": "TODO", "output_sha256": "TODO"},
                    }
                ],
                "known_gaps": [],
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
    )
    add(
        "governance/templates/trace.json",
        content=json.dumps(
            {
                "schema_version": "vibe-delivery-trace@1.0.0",
                "change_id": "TODO",
                "links": [
                    {
                        "req": "REQ-001",
                        "task": "TASK-01",
                        "files": [],
                        "tests": ["test_todo"],
                        "status": "draft",
                    }
                ],
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
    )
    add(
        "specs/README.md",
        content="""# Specs

每个 feature 一个目录：`specs/<NNN-slug>/`（spec/plan/tasks/checklists）。

模板见 `vibe-delivery/templates/spec-kit/`；实现前运行 `python scripts/sdd_check.py`。
""",
    )
    add("scripts/sdd_check.py", source=SPEC / "sdd_check.py")
    add("scripts/governance_selfcheck.py", source=METHOD / "governance_selfcheck.py")
    add("scripts/bdd_run.py", source=METHOD / "bdd_run.py")
    add(".github/workflows/method-stack.yml", content=_workflow(bool(tests)))
    add(
        ".gitattributes",
        content="* text=auto eol=lf\n*.pdf binary\n*.xls binary\n*.xlsx binary\n*.png binary\n*.jpg binary\n",
    )

    return {
        "root": str(target),
        "project_id": project_id,
        "write": write,
        "git": has_git,
        "tests_found": len(tests),
        "plan": plan,
        "created": [p["path"] for p in plan if p["action"] == "create"],
        "warnings": warnings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Enable SDD/DDD/BDD/TDD method stack in a project.")
    parser.add_argument("--root", required=True)
    parser.add_argument("--id", required=True, dest="project_id")
    parser.add_argument("--write", action="store_true", help="Create files (default: dry-run)")
    args = parser.parse_args(argv)
    try:
        result = enable(Path(args.root), args.project_id, write=args.write)
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if not args.write:
        print("dry-run: pass --write to create the files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# -*- coding: utf-8 -*-
"""给新项目注入 Spec Kit 兼容的治理模板与自检（默认 dry-run）。

在 `specify init` 之后运行，或加 --manual 在没有 CLI 时生成最小宪法。
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "templates" / "spec-kit"


def bootstrap(root: Path, manual: bool = False, write: bool = False) -> dict:
    target = root.resolve()
    if not target.is_dir():
        raise FileNotFoundError(f"root not found: {target}")

    plan: list[dict] = []
    errors: list[str] = []

    def add(rel: str, source: Path | None, content: str | None = None) -> None:
        dest = target / rel
        if dest.exists():
            plan.append({"path": rel, "action": "skip", "reason": "exists"})
            return
        plan.append({"path": rel, "action": "create", "source": str(source) if source else None})
        if write:
            dest.parent.mkdir(parents=True, exist_ok=True)
            if source is not None:
                shutil.copyfile(source, dest)
            else:
                dest.write_text(content or "", encoding="utf-8")

    constitution = target / ".specify" / "memory" / "constitution.md"
    if not constitution.exists():
        if manual:
            text = (TEMPLATES / "constitution-template.md").read_text(encoding="utf-8")
            text = text.replace("TODO-DATE", date.today().isoformat())
            add(".specify/memory/constitution.md", None, text)
        else:
            errors.append("constitution missing; run specify init or pass --manual")

    add("specs/README.md", None, SPECS_README)
    add("governance/SPEC-KIT.md", None, GOVERNANCE_NOTE)
    add("scripts/sdd_check.py", TEMPLATES / "sdd_check.py")

    return {
        "root": str(target),
        "manual": manual,
        "write": write,
        "plan": plan,
        "errors": errors,
        "created": [p["path"] for p in plan if p["action"] == "create"],
    }


SPECS_README = """# Specs

每个 feature 一个目录：`specs/<NNN-slug>/`。

必需文件：

- `spec.md`：用户故事、FR、验收、成功标准
- `plan.md`：技术方案与 Constitution Check
- `tasks.md`：T001…，映射 FR
- `checklists/requirements.md`：需求质量检查

模板见 `vibe-delivery/templates/spec-kit/`。实现前运行 `python scripts/sdd_check.py`。
"""

GOVERNANCE_NOTE = """# Spec Kit 治理桥

本文件记录 Spec Kit 产物与项目治理的关系。

- 叙述层：`specs/<feature>/`（spec/plan/tasks/checklist）
- 机器层：项目既有治理包（如 `governance/changes/`）
- 桥接：FR ↔ REQ 映射见 `specs/<feature>/bridge.json`（可选）
- 自检：`python scripts/sdd_check.py`
- 来源模板：`vibe-delivery/templates/spec-kit/`
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Bootstrap Spec Kit governance templates.")
    parser.add_argument("--root", required=True)
    parser.add_argument("--manual", action="store_true", help="Create a minimal constitution without specify CLI")
    parser.add_argument("--write", action="store_true", help="Actually create files (default: dry-run)")
    args = parser.parse_args(argv)
    try:
        result = bootstrap(Path(args.root), manual=args.manual, write=args.write)
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["errors"]:
        return 2
    if not args.write:
        print("dry-run: pass --write to create the files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

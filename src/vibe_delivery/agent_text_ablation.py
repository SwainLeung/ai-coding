# -*- coding: utf-8 -*-
"""Materialize isolated A/B/C text conditions for the blind ablation.

This is a setup tool only. It copies a repository to a NEW directory and never
modifies the source checkout. Running model tasks and independent judging are
intentionally external to this module.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from .agent_text_audit import classify_statement, discover_agent_files

SCHEMA = "vibe-delivery-agent-text-ablation-condition@1.0.0"
IGNORE = shutil.ignore_patterns(".git", "reports", "artifacts", "node_modules", ".venv", "venv", "__pycache__", ".pytest_cache", "dist", "build")
ROOT_DOCS = ("README.md", "CHECKLIST.md", "CHANGELOG.md", "REPORT.md", "SECURITY.md", ".cursorrules", ".windsurfrules", ".github/copilot-instructions.md")
DEFAULT_DOMAIN_DOCS = ("docs/ARCHITECTURE.md", "docs/GATE-POLICY.md", "docs/METHOD-STACK.md", "docs/CHANGE-POLICY.md")


def _remove(path: Path, root: Path, removed: list[str]) -> None:
    if path.exists():
        if path.is_dir():
            for item in sorted(path.rglob("*"), reverse=True):
                if item.is_file():
                    removed.append(item.relative_to(root).as_posix())
            shutil.rmtree(path)
        else:
            removed.append(path.relative_to(root).as_posix())
            path.unlink()


def _minimal_agents(path: Path) -> str:
    if not path.is_file():
        return "# Minimal Agent Contract\n\nFollow the task and existing automated checks.\n"
    kept = []
    for number, raw in enumerate(path.read_text(encoding="utf-8-sig", errors="replace").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("```"):
            continue
        info = classify_statement(line, "agent_instruction")
        if info["classification"] == "irreducible_judgment":
            kept.append(raw)
    return "# Minimal Agent Contract\n\n" + "\n".join(kept).strip() + "\n"


def materialize(source: str | Path, out: str | Path, condition: str, *, domain_docs: list[str] | tuple[str, ...] | None = None) -> dict[str, Any]:
    source_path = Path(source).expanduser().resolve()
    out_path = Path(out).expanduser().resolve()
    condition = condition.upper()
    if condition not in ("A", "B", "C"):
        raise ValueError("condition must be A, B or C")
    if out_path.exists():
        raise FileExistsError(f"condition directory already exists: {out_path}")
    if source_path == out_path:
        raise ValueError("out must differ from source")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source_path, out_path, ignore=IGNORE)
    removed: list[str] = []
    kept: list[str] = []
    if condition == "B":
        allowed = set(domain_docs or DEFAULT_DOMAIN_DOCS)
        for name in ROOT_DOCS:
            _remove(out_path / name, out_path, removed)
        docs = out_path / "docs"
        if docs.is_dir():
            for path in sorted(docs.rglob("*.md")):
                rel = path.relative_to(out_path).as_posix()
                if rel not in allowed:
                    _remove(path, out_path, removed)
                else:
                    kept.append(rel)
        for folder in ("skills", ".cursor"):
            _remove(out_path / folder, out_path, removed)
    elif condition == "C":
        agents_path = out_path / "AGENTS.md"
        minimal = _minimal_agents(agents_path)
        for name in ROOT_DOCS:
            _remove(out_path / name, out_path, removed)
        for folder in ("docs", "skills", ".cursor"):
            _remove(out_path / folder, out_path, removed)
        agents_path.write_text(minimal, encoding="utf-8")
        kept.append("AGENTS.md")
    else:
        kept = [p.relative_to(out_path).as_posix() for p in discover_agent_files(out_path)]
    report = {
        "schema_version": SCHEMA,
        "condition": condition,
        "source": str(source_path),
        "workspace": str(out_path),
        "removed_files": sorted(removed),
        "kept_agent_files": sorted(kept),
        "policy": "Setup only. Source checkout is untouched. Each condition is a fresh copy; run model tasks externally and score blindly.",
    }
    (out_path / "ablation-condition.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report

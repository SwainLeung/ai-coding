# -*- coding: utf-8 -*-
"""Materialize isolated A/B/C text conditions for the blind ablation.

This is a setup tool only. It copies a repository to a NEW directory and never
modifies the source checkout. Running model tasks and independent judging are
intentionally external to this module.
"""

from __future__ import annotations

import json
import statistics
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


def prepare_all(source: str | Path, out_base: str | Path, *, runs: int = 3, conditions: tuple[str, ...] = ("A", "B", "C"), domain_docs: list[str] | None = None) -> dict[str, Any]:
    base = Path(out_base).expanduser().resolve()
    if base.exists() and any(base.iterdir()):
        raise FileExistsError(f"out-base must be absent or empty: {base}")
    workspaces = []
    for condition in conditions:
        for index in range(1, max(1, int(runs)) + 1):
            report = materialize(source, base / condition / f"run-{index}", condition, domain_docs=domain_docs)
            workspaces.append({"condition": condition, "run": index, "workspace": report["workspace"]})
    manifest = {"schema_version": "vibe-delivery-agent-text-ablation-workspaces@1.0.0", "source": str(Path(source).expanduser().resolve()), "runs_per_condition": int(runs), "conditions": list(conditions), "workspaces": workspaces}
    base.mkdir(parents=True, exist_ok=True)
    (base / "ablations-workspaces.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def score_conditions(preregistration: dict[str, Any], scores: dict[str, Any]) -> dict[str, Any]:
    """Aggregate externally recorded scores using the preregistered keep rule.

    Expected scores shape: {"T1": {"A": [s1, s2, s3], "B": [...], "C": [...]}}.
    Missing/incorrect run counts are errors, not silently padded.
    """
    expected_runs = int(preregistration.get("runs_per_condition") or 3)
    threshold = int((preregistration.get("keep_rule") or {}).get("threshold_points") or 2)
    tasks = {}
    errors: list[str] = []
    for task_id, conditions in scores.items():
        if not isinstance(conditions, dict):
            errors.append(f"task_invalid:{task_id}")
            continue
        stats = {}
        for condition in ("A", "B", "C"):
            values = conditions.get(condition)
            if not isinstance(values, list) or len(values) != expected_runs:
                errors.append(f"run_count_invalid:{task_id}:{condition}:expected_{expected_runs}")
                continue
            try:
                numeric = [float(v) for v in values]
            except (TypeError, ValueError):
                errors.append(f"score_invalid:{task_id}:{condition}")
                continue
            stats[condition] = {"median": round(statistics.median(numeric), 2), "min": min(numeric), "max": max(numeric), "runs": len(numeric)}
        if set(stats) == {"A", "B", "C"}:
            a, b, c = stats["A"]["median"], stats["B"]["median"], stats["C"]["median"]
            if a >= max(b, c) + threshold:
                recommendation = "keep_A"
            elif b >= c + threshold:
                recommendation = "keep_B"
            else:
                recommendation = "prefer_smaller_C"
            tasks[task_id] = {"conditions": stats, "recommendation": recommendation, "rule": f"keep A if A>=max(B,C)+{threshold}; else keep B if B>=C+{threshold}; else prefer C"}
    return {"schema_version": "vibe-delivery-agent-text-ablation-scorecard@1.0.0", "preregistration_hash": preregistration.get("preregistration_hash"), "status": "invalid" if errors else "scored", "threshold_points": threshold, "expected_runs_per_condition": expected_runs, "tasks": tasks, "errors": sorted(set(errors)), "policy": "Scores must be entered manually from blind runs; this tool does not invent runs or decide edits automatically."}


def render_scorecard_markdown(report: dict[str, Any]) -> str:
    lines = ["# Agent Text Ablation Scorecard", "", f"- Status: **{report.get('status')}**", f"- Preregistration hash: `{report.get('preregistration_hash')}`", f"- Threshold: {report.get('threshold_points')} points · expected runs/condition: {report.get('expected_runs_per_condition')}", f"- Policy: {report.get('policy')}", ""]
    for task_id, data in report.get("tasks", {}).items():
        lines.append(f"## {task_id} — recommendation: `{data['recommendation']}`")
        lines.append(f"- Rule: {data['rule']}")
        for condition, stats in data["conditions"].items():
            lines.append(f"- {condition}: median={stats['median']} range=[{stats['min']}, {stats['max']}] runs={stats['runs']}")
        lines.append("")
    if report.get("errors"):
        lines.append("## Errors")
        lines.extend(f"- {e}" for e in report["errors"])
    return "\n".join(lines).rstrip() + "\n"

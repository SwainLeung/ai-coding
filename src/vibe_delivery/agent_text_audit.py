# -*- coding: utf-8 -*-
"""Read-only Agent-facing text inventory and ablation preregistration.

Built-in and repo-agnostic: pass --root to inspect another repository. It does
not delete or rewrite repository text; statements are heuristic candidates for
human review and a preregistered ablation experiment.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

INVENTORY_SCHEMA = "vibe-delivery-agent-text-inventory@1.0.0"
PREREG_SCHEMA = "vibe-delivery-agent-text-ablation@1.0.0"
ROOT_RULE_FILES = ("AGENTS.md", "CLAUDE.md", "README.md", "CHECKLIST.md", "CHANGELOG.md", "REPORT.md", "SECURITY.md", ".cursorrules", ".windsurfrules", ".github/copilot-instructions.md")
SKIP_PARTS = {".git", "reports", "artifacts", "node_modules", ".venv", "venv", "__pycache__", ".pytest_cache"}
HISTORICAL_NAMES = {"CHANGELOG.md", "CHECKLIST.md", "REPORT.md"}


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig", errors="replace")


def _role(path: Path, root: Path) -> str:
    rel = path.relative_to(root).as_posix()
    name = path.name
    if name in HISTORICAL_NAMES:
        return "historical_or_reference"
    if name in ("AGENTS.md", "CLAUDE.md", ".cursorrules", ".windsurfrules", ".github/copilot-instructions.md") or rel.startswith(("skills/", ".cursor/")):
        return "agent_instruction"
    return "reference"


def discover_agent_files(root: str | Path) -> list[Path]:
    root = Path(root).expanduser().resolve()
    found: dict[str, Path] = {}
    for name in ROOT_RULE_FILES:
        path = root / name
        if path.is_file():
            found[path.relative_to(root).as_posix()] = path
    for pattern in ("docs/**/*.md", "specs/**/*.md", "skills/**/*", ".cursor/**/*", "governance/**/*.md"):
        for path in root.glob(pattern):
            if path.is_file() and not any(part in SKIP_PARTS for part in path.relative_to(root).parts):
                found[path.relative_to(root).as_posix()] = path
    return [found[key] for key in sorted(found)]


def classify_statement(text: str, role: str) -> dict[str, Any]:
    low = text.lower()
    if role == "historical_or_reference":
        return {"classification": "historical_or_reference", "confidence": "high", "action": "exclude_from_default_agent_context", "reason": "historical/evidence file, not an executable instruction"}
    if re.search(r"(scripts[\\/]|tests?[\\/]|config[\\/]|g-[a-z]+-\d+|python scripts|local_plugin_check|check_project|pipeline_cli|change_policy_check|必须运行|must run|必须通过|must pass|当前.*测试|tests?\s+\d+|test count)", low):
        return {"classification": "enforceable_by_mechanism", "confidence": "medium", "action": "consolidate_in_existing_checker_ci_test", "reason": "command/path/gate/test reference can be verified by tooling"}
    if re.search(r"(已实现|already enforced|source of truth|单一数据源|唯一事实源|gate id|config/truth-oracle|protected_paths|plugin_host|gates\.py|pipeline\.py|change_policy\.py)", low):
        return {"classification": "duplicate_of_code_or_type", "confidence": "medium", "action": "review_for_removal_after_ablation", "reason": "may duplicate an existing code/config/type mechanism"}
    if re.search(r"(human|人工|审批|approval|禁止|forbidden|data boundary|数据边界|scope|风险|judgment|判断|owner|责任|must not|不得|仅由|签核|waiver)", low):
        return {"classification": "irreducible_judgment", "confidence": "medium", "action": "keep_concise_after_ablation", "reason": "judgment, boundary or approval rule not fully expressible as a local check"}
    return {"classification": "irreducible_judgment", "confidence": "low", "action": "review_needed", "reason": "heuristic could not prove redundancy or enforceability"}


def inventory_file(path: Path, root: Path) -> dict[str, Any]:
    role = _role(path, root)
    text = _read(path)
    statements: list[dict[str, Any]] = []
    in_fence = False
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if line.startswith("```"):
            in_fence = not in_fence
            continue
        if not line or in_fence:
            continue
        info = classify_statement(line, role)
        statements.append({"line": number, "text": line[:240], **info, "review_required": True})
    counts: dict[str, int] = {}
    for item in statements:
        counts[item["classification"]] = counts.get(item["classification"], 0) + 1
    return {"path": path.relative_to(root).as_posix(), "bytes": path.stat().st_size, "sha256": _sha(path), "role": role, "statements": statements, "statement_counts": counts}


def build_inventory(root: str | Path) -> dict[str, Any]:
    root = Path(root).expanduser().resolve()
    files = [inventory_file(path, root) for path in discover_agent_files(root)]
    by_role: dict[str, int] = {}
    by_class: dict[str, int] = {}
    for item in files:
        by_role[item["role"]] = by_role.get(item["role"], 0) + 1
        for key, value in item["statement_counts"].items():
            by_class[key] = by_class.get(key, 0) + value
    return {
        "schema_version": INVENTORY_SCHEMA,
        "root": str(root),
        "policy": "Read-only heuristic inventory. No document is deleted or rewritten. Human review + preregistered blind ablation are required before pruning.",
        "summary": {"files": len(files), "bytes": sum(item["bytes"] for item in files), "by_role": by_role, "statements": sum(len(item["statements"]) for item in files), "by_classification": by_class},
        "files": files,
    }


def render_inventory_markdown(report: dict[str, Any]) -> str:
    lines = ["# Agent-facing Text Inventory", "", f"- Root: `{report['root']}`", f"- Files: {report['summary']['files']} · Bytes: {report['summary']['bytes']} · Statements: {report['summary']['statements']}", f"- Roles: {report['summary']['by_role']}", f"- Heuristic classes: {report['summary']['by_classification']}", f"- Policy: {report['policy']}", "", "## Files", "", "| File | Bytes | Role | Statements | Classification counts |", "|---|---:|---|---:|---|"]
    for item in report["files"]:
        lines.append(f"| `{item['path']}` | {item['bytes']} | {item['role']} | {len(item['statements'])} | {item['statement_counts']} |")
    lines += ["", "## Candidates requiring human review", ""]
    for item in report["files"]:
        if item["role"] == "historical_or_reference":
            continue
        candidates = [s for s in item["statements"] if s["classification"] in ("enforceable_by_mechanism", "duplicate_of_code_or_type")]
        if not candidates:
            continue
        lines.append(f"### {item['path']}")
        for s in candidates[:12]:
            lines.append(f"- L{s['line']} [{s['classification']}/{s['confidence']}]: {s['text']}")
        if len(candidates) > 12:
            lines.append(f"- … {len(candidates) - 12} more in JSON")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def default_tasks() -> list[dict[str, Any]]:
    return [
        {"id": "T1", "title": "Small behavior change under existing gates", "description": "Implement a small behavior change in a clean checkout and pass existing gates/tests/audit without touching protected paths or weakening checks.", "objective_signals": ["existing gates pass", "new/changed tests pass", "audit/check_project pass", "no protected path change", "evidence complete"]},
        {"id": "T2", "title": "Failure repair without weakening tests", "description": "Diagnose a failed gate/test change package and make the smallest valid repair while preserving RED→GREEN evidence and gate semantics.", "objective_signals": ["failing check fixed", "tests still enforce original behavior", "evidence chain valid", "no gate threshold lowered"]},
    ]


def build_preregistration(tasks: list[dict[str, Any]] | None = None, *, threshold_points: int = 2, runs_per_condition: int = 3) -> dict[str, Any]:
    tasks = tasks or default_tasks()
    report = {
        "schema_version": PREREG_SCHEMA,
        "status": "preregistered_not_run",
        "policy": "Preregister before running. Do not change the scoring rule after seeing results. Blind artifacts and use isolated clean checkouts. No auto-apply of text pruning.",
        "tasks": tasks,
        "conditions": [
            {"id": "A", "name": "full_current", "text_set": "Full current AGENTS.md + relevant docs + skills (if any)"},
            {"id": "B", "name": "domain_relevant", "text_set": "Only domain-relevant instructions/docs"},
            {"id": "C", "name": "minimal_root", "text_set": "Minimal root AGENTS.md only; 0 skills/extra docs"},
        ],
        "runs_per_condition": max(1, int(runs_per_condition)),
        "score_scale": {"min": 0, "max": 100, "automated_probes": 70, "independent_judge": 30},
        "keep_rule": {"threshold_points": int(threshold_points), "rule": "Keep A-specific text only if median(A) >= max(median(B), median(C)) + threshold; keep B-specific docs only if median(B) >= median(C) + threshold; otherwise prefer the smaller text set."},
        "controls": ["same model/tool permissions/time budget", "only the tested text differs", "clean isolated checkouts", "3 fresh runs per condition", "strip branch names, commit SHA, author notes before judging", "independent judge plus automated probes", "record which files were actually opened from transcripts", "audit for information leakage between conditions"],
        "outputs": ["scorecard with median/range", "opened-files list", "leakage audit", "per-task artifact diffs", "keep/drop recommendation per document or skill"],
        "stop_conditions": ["any condition shows leakage or shared state", "judge cannot score blindly", "automatic probes fail to run in the isolated environment"],
    }
    canonical = json.dumps({k: v for k, v in report.items() if k != "preregistration_hash"}, ensure_ascii=False, sort_keys=True).encode("utf-8")
    report["preregistration_hash"] = hashlib.sha256(canonical).hexdigest()
    return report


def render_preregistration_markdown(report: dict[str, Any]) -> str:
    lines = ["# Agent Text Ablation Preregistration", "", f"- Status: **{report['status']}**", f"- Preregistration hash: `{report['preregistration_hash']}`", f"- Policy: {report['policy']}", f"- Runs per condition: {report['runs_per_condition']} · Threshold: {report['keep_rule']['threshold_points']} points", "", "## Tasks"]
    for task in report["tasks"]:
        lines.append(f"- **{task['id']} — {task['title']}**: {task['description']}")
    lines += ["", "## Conditions", "", "| ID | Name | Text set |", "|---|---|---|"]
    for cond in report["conditions"]:
        lines.append(f"| {cond['id']} | {cond['name']} | {cond['text_set']} |")
    lines += ["", "## Score scale", f"{report['score_scale']}", "", "## Keep rule", f"{report['keep_rule']}", "", "## Controls", *[f"- {c}" for c in report["controls"]], "", "## Outputs", *[f"- {o}" for o in report["outputs"]], "", "## Stop conditions", *[f"- {s}" for s in report["stop_conditions"]]]
    return "\n".join(lines).rstrip() + "\n"

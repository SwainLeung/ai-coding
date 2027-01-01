# -*- coding: utf-8 -*-
"""A1: turn repeated Agent failures into reviewable rule proposals.

This module never edits gates, tests, lint config, skills or docs. A repeated
failure only produces a deterministic proposal with "auto_apply": false.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any

SCHEMA = "vibe-delivery-failure-rule-proposal@1.0.0"
DEFAULT_MIN_COUNT = 2
SUPPORTED_TARGETS = ("gate", "test", "lint", "type", "skill", "docs")


def _text(value: Any, limit: int = 180) -> str:
    return " ".join(str(value or "").replace("\n", " ").split())[:limit]


def normalize_failure(item: dict[str, Any]) -> dict[str, Any]:
    item = item if isinstance(item, dict) else {}
    gate = _text(item.get("gate"), 60)
    failure_class = _text(item.get("failure_class") or item.get("class") or "", 100)
    signal = _text(item.get("signal"), 80)
    signature = _text(item.get("pattern_signature") or item.get("signature") or "", 180)
    if not signature:
        signature = "|".join(part.lower() for part in (gate, failure_class, signal) if part) or "unclassified"
    return {
        "id": _text(item.get("id") or item.get("failure_id"), 80),
        "change_id": _text(item.get("change_id"), 80),
        "gate": gate,
        "failure_class": failure_class,
        "signal": signal,
        "pattern_signature": signature,
        "summary": _text(item.get("summary") or item.get("title"), 180),
        "severity": _text(item.get("severity") or "unknown", 20).lower(),
        "evidence_ref": _text(item.get("evidence_ref") or item.get("evidence"), 180),
    }


def _suggest_target(records: list[dict[str, Any]]) -> str:
    haystack = " ".join(f"{r['gate']} {r['failure_class']} {r['signal']} {r['summary']}" for r in records).lower()
    if any(token in haystack for token in ("type", "typing", "mypy", "pyright")):
        return "type"
    if any(token in haystack for token in ("lint", "format", "style", "ruff", "eslint")):
        return "lint"
    if any(token in haystack for token in ("test", "tdd", "assert", "coverage", "regression")):
        return "test"
    if any(token in haystack for token in ("skill", "workflow")):
        return "skill"
    if any(token in haystack for token in ("doc", "readme", "guideline")):
        return "docs"
    return "gate"


def _suggest_rule(records: list[dict[str, Any]], target: str) -> str:
    gates = sorted({r["gate"] for r in records if r["gate"]})
    classes = sorted({r["failure_class"] for r in records if r["failure_class"]})
    label = ", ".join(classes or gates) or "repeated failure"
    examples = {
        "gate": "Add or tighten a blocking gate with prevents/evidence/cost and a test.",
        "test": "Add a regression test and run RED→GREEN evidence before adopting.",
        "lint": "Add a lint/static rule that catches the pattern before review.",
        "type": "Tighten the type/contract so the failure cannot compile or pass validation.",
        "skill": "Add a reviewed skill step; do not auto-publish from this proposal.",
        "docs": "Document the decision rule and add a concrete checklist example.",
    }
    return f"{examples[target]} Pattern: {label}. Current gates: {gates or ['(none)']}."


def propose_rules(failures: list[dict[str, Any]], *, min_count: int = DEFAULT_MIN_COUNT) -> dict[str, Any]:
    min_count = max(1, int(min_count))
    normalized = [normalize_failure(item) for item in failures if isinstance(item, dict)]
    groups: dict[str, list[dict[str, Any]]] = {}
    for item in normalized:
        groups.setdefault(item["pattern_signature"], []).append(item)
    proposals: list[dict[str, Any]] = []
    one_offs: list[dict[str, Any]] = []
    for signature, records in sorted(groups.items()):
        if len(records) < min_count:
            one_offs.extend(records)
            continue
        target = _suggest_target(records)
        proposal_id = "FRP-" + hashlib.sha256(signature.encode("utf-8")).hexdigest()[:10]
        proposals.append({
            "proposal_id": proposal_id,
            "pattern_signature": signature,
            "occurrence_count": len(records),
            "failure_ids": [r["id"] for r in records if r["id"]][:10],
            "gates": sorted({r["gate"] for r in records if r["gate"]}),
            "failure_classes": sorted({r["failure_class"] for r in records if r["failure_class"]}),
            "failure_signals": sorted({r["signal"] for r in records if r["signal"]}),
            "examples": [{"id": r["id"], "gate": r["gate"], "summary": r["summary"], "evidence_ref": r["evidence_ref"]} for r in records[:3]],
            "recommendation_target": target,
            "suggested_rule": _suggest_rule(records, target),
            "requires_human_approval": True,
            "auto_apply": False,
            "status": "proposal_only",
        })
    return {
        "schema_version": SCHEMA,
        "policy": "Failure-to-rule is proposal-only. Repeated patterns require human approval before changing gates, tests, lint, types, skills or docs; one-off failures are not escalated by default.",
        "min_count": min_count,
        "summary": {"input_failures": len(normalized), "patterns": len(groups), "proposals": len(proposals), "one_offs": len(one_offs), "auto_applied": 0},
        "proposals": proposals,
        "one_offs": one_offs,
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = ["# Failure → Rule Proposals", ""]
    s = report.get("summary", {})
    lines.append(f"- Input failures: {s.get('input_failures')} · Patterns: {s.get('patterns')} · Proposals: {s.get('proposals')} · One-offs: {s.get('one_offs')} · Auto-applied: {s.get('auto_applied')}")
    lines.append(f"- Policy: {report.get('policy')}")
    lines.append("")
    if not report.get("proposals"):
        lines.append("No repeated pattern reached the proposal threshold.")
    for p in report.get("proposals", []):
        lines.append(f"## {p['proposal_id']} — {p['pattern_signature']} (count={p['occurrence_count']})")
        lines.append(f"- Target: `{p['recommendation_target']}`")
        lines.append(f"- Gates: {', '.join(p['gates']) or '(none)'}")
        lines.append(f"- Classes: {', '.join(p['failure_classes']) or '(none)'}")
        lines.append(f"- Suggested rule: {p['suggested_rule']}")
        lines.append("- Status: proposal_only · requires_human_approval=true · auto_apply=false")
        if p.get("examples"):
            lines.append("- Examples: " + "; ".join(f"{e.get('id') or '?'}: {e.get('summary') or e.get('gate')}" for e in p["examples"]))
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def dump(report: dict[str, Any]) -> str:
    return json.dumps(report, ensure_ascii=False, indent=2) + "\n"

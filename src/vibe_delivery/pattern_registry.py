# -*- coding: utf-8 -*-
"""A2: deterministic pattern registry for repeated Agent failures."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .failure_to_rule import DEFAULT_MIN_COUNT, normalize_failure

SCHEMA = "vibe-delivery-pattern-registry@1.0.0"


def load_registry(path: str | Path) -> dict[str, Any]:
    p = Path(path)
    if not p.is_file():
        return {"schema_version": SCHEMA, "patterns": [], "policy": "Pattern registry is observational. It never changes gates or tests."}
    data = json.loads(p.read_text(encoding="utf-8-sig"))
    if data.get("schema_version") != SCHEMA:
        raise ValueError("pattern registry schema version mismatch")
    data.setdefault("patterns", [])
    return data


def ingest_failures(registry: dict[str, Any], failures: list[dict[str, Any]], *, min_count: int = DEFAULT_MIN_COUNT) -> dict[str, Any]:
    """Merge failures into a registry in memory; caller decides whether to write it."""
    result = json.loads(json.dumps(registry, ensure_ascii=False))
    result.setdefault("schema_version", SCHEMA)
    result.setdefault("patterns", [])
    by_signature = {p.get("pattern_signature"): p for p in result["patterns"] if isinstance(p, dict)}
    for raw in failures:
        if not isinstance(raw, dict):
            continue
        item = normalize_failure(raw)
        signature = item["pattern_signature"]
        entry = by_signature.get(signature)
        if entry is None:
            entry = {
                "pattern_signature": signature, "count": 0, "failure_ids": [], "gates": [], "failure_classes": [],
                "failure_signals": [], "examples": [], "status": "observed", "requires_human_approval": True, "auto_apply": False,
            }
            by_signature[signature] = entry
        entry["count"] = int(entry.get("count", 0)) + 1
        if item["id"] and item["id"] not in entry["failure_ids"]:
            entry["failure_ids"].append(item["id"])
        for key, list_key in (("gate", "gates"), ("failure_class", "failure_classes"), ("signal", "failure_signals")):
            if item[key] and item[key] not in entry[list_key]:
                entry[list_key].append(item[key])
        if len(entry["examples"]) < 3:
            example = {"id": item["id"], "gate": item["gate"], "summary": item["summary"], "evidence_ref": item["evidence_ref"]}
            if example not in entry["examples"]:
                entry["examples"].append(example)
        if entry["count"] >= max(1, int(min_count)) and entry["status"] == "observed":
            entry["status"] = "candidate"
    result["patterns"] = sorted(by_signature.values(), key=lambda p: p.get("pattern_signature") or "")
    result["summary"] = {
        "patterns": len(result["patterns"]),
        "candidates": sum(1 for p in result["patterns"] if p.get("status") == "candidate"),
        "observations": sum(int(p.get("count", 0)) for p in result["patterns"]),
    }
    return result


def write_registry(path: str | Path, registry: dict[str, Any]) -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return p


def summarize(registry: dict[str, Any]) -> str:
    lines = ["# Pattern Registry", ""]
    s = registry.get("summary") or {}
    lines.append(f"- Patterns: {s.get('patterns', len(registry.get('patterns', [])))} · Candidates: {s.get('candidates', 0)} · Observations: {s.get('observations', 0)}")
    lines.append(f"- Policy: {registry.get('policy', '')}")
    lines.append("")
    for p in registry.get("patterns", []):
        lines.append(f"- `{p.get('pattern_signature')}`: count={p.get('count')} status={p.get('status')} gates={p.get('gates')} auto_apply={p.get('auto_apply')}")
    return "\n".join(lines).rstrip() + "\n"

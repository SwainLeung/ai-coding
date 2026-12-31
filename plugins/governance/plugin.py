# -*- coding: utf-8 -*-
"""Governance plugin: expose gate_checkpoint as a model-facing tool."""

from __future__ import annotations

import json
import time
from pathlib import Path

from vibe_delivery.package import DEFAULT_CHANGE, package_fingerprint, run_package

TTL_SECONDS = 5.0


def apply(ctx) -> None:
    def _checkpoint(args: dict) -> dict:
        change = args.get("change") or DEFAULT_CHANGE
        phase = args["phase"]
        fingerprint = package_fingerprint(ctx.root, change)
        cache_path = ctx.root / "reports" / "checkpoint-dedupe.json"
        cache: dict = {}
        if cache_path.is_file():
            try:
                cache = json.loads(cache_path.read_text(encoding="utf-8-sig"))
            except (json.JSONDecodeError, OSError):
                cache = {}
        key = f"{change}|{phase}"
        now = time.time()
        entry = cache.get(key)
        if entry and entry.get("fingerprint") == fingerprint and now - float(entry.get("at", 0)) < TTL_SECONDS:
            return {**entry["result"], "deduplicated": True}

        result = run_package(ctx.root, change, phases=[phase])
        compact = {
            "phase": phase,
            "change_id": result["change_id"],
            "status": result["status"],
            "gates": [{"id": g["gate_id"], "status": g["status"]} for g in result["gates"] if g["status"] != "skip"],
            "findings": [
                {"gate": f["gate"], "severity": f["severity"], "title": f["title"]}
                for f in result["findings"]
            ],
        }
        cache[key] = {"fingerprint": fingerprint, "at": now, "result": compact}
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return compact

    ctx.register_service("governance", "1.0.0", {"checkpoint": _checkpoint})
    ctx.register_tool(
        {
            "name": "gate_checkpoint",
            "description": (
                "Run phase gates: spec (6: META/TIER/SPEC/DDD), test (9: + BDD/TDD/TRACE), "
                "verify (all 14 incl. Oracle/MUT/Cost/Review). Call after editing specs/** or governance spec/DDD files (spec), "
                "after features/** or evidence/tdd.json (test), and before opening a PR (verify). Returns compact gates/findings."
            ),
            "danger": "read",
            "parameters": {
                "type": "object",
                "properties": {
                    "phase": {"type": "string", "enum": ["spec", "test", "verify"]},
                    "change": {"type": "string", "description": "Change dir (default CHG-2026-001)"},
                },
                "required": ["phase"],
                "additionalProperties": False,
            },
            "handler": _checkpoint,
        }
    )
    ctx.log("governance ready")


def dispose(ctx) -> None:
    ctx.log("governance disposed")

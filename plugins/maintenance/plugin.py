# -*- coding: utf-8 -*-
"""Maintenance plugin: a write tool gated by tool-level approval records."""

from __future__ import annotations

import json
from pathlib import Path

from vibe_delivery.context_index import build


def apply(ctx) -> None:
    def _refresh(_args: dict) -> dict:
        index = build(ctx.root)
        out = ctx.root / "reports" / "context-index.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return {"path": str(out), "entries": len(index["entries"])}

    ctx.register_tool(
        {
            "name": "refresh_context_index",
            "description": "Write reports/context-index.json from current specs, evidence and docs. Requires approval.",
            "danger": "write",
            "parameters": {"type": "object", "properties": {}, "additionalProperties": False},
            "handler": _refresh,
        }
    )
    ctx.log("maintenance ready")


def dispose(ctx) -> None:
    ctx.log("maintenance disposed")

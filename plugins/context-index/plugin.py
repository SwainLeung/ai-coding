# -*- coding: utf-8 -*-
"""Context Index plugin: CEM lightweight context service and tools."""

from __future__ import annotations

from vibe_delivery.context_index import build, search


def apply(ctx) -> None:
    def _search_tool(args: dict) -> list[dict]:
        index = build(ctx.root)
        return search(index, args["query"], limit=int(args.get("limit", 10)))

    def _stats_tool(_args: dict) -> dict:
        index = build(ctx.root)
        return {"entries": len(index["entries"]), "kinds": sorted({e["kind"] for e in index["entries"]})}

    ctx.register_service("context", "1.0.0", {"build": build, "search": search})
    ctx.register_tool(
        {
            "name": "context_search",
            "description": "Keyword search across specs, DDD, features, evidence, oracle, docs and pilot reports.",
            "danger": "read",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Keyword(s)"},
                    "limit": {"type": "integer", "description": "Max results (default 10)"},
                },
                "required": ["query"],
                "additionalProperties": False,
            },
            "handler": _search_tool,
        }
    )
    ctx.register_tool(
        {
            "name": "context_index_stats",
            "description": "Return entry count and kinds in the CEM context index.",
            "danger": "read",
            "parameters": {"type": "object", "properties": {}, "additionalProperties": False},
            "handler": _stats_tool,
        }
    )
    ctx.log("context-index ready")


def dispose(ctx) -> None:
    ctx.log("context-index disposed")

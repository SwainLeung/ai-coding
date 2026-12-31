# -*- coding: utf-8 -*-
"""Planner plugin: consumes estimate + context services to produce contextual estimates."""

from __future__ import annotations


def apply(ctx) -> None:
    estimate_service = ctx.get_service("estimate")
    context_service = ctx.get_service("context")

    def _contextual(args: dict) -> dict:
        result = estimate_service["estimate"](
            args["tier"],
            files=args.get("files", 2),
            diff_lines=args.get("diff_lines", 50),
            scenarios=args.get("scenarios", 1),
            tests=args.get("tests", 5),
        )
        index = context_service["build"](ctx.root)
        hits = context_service["search"](index, args["query"], limit=3)
        return {
            "estimate": result,
            "context": [{"path": h["path"], "kind": h["kind"], "score": h["score"]} for h in hits],
        }

    ctx.register_service("planning", "1.0.0", {"contextual_estimate": _contextual})
    ctx.register_tool(
        {
            "name": "contextual_estimate",
            "description": "Estimate a change and attach matching repo context (CEM + estimator).",
            "danger": "read",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Context query"},
                    "tier": {"type": "string", "enum": ["T0", "T1", "T2"]},
                    "files": {"type": "integer"},
                    "diff_lines": {"type": "integer"},
                    "scenarios": {"type": "integer"},
                    "tests": {"type": "integer"},
                },
                "required": ["query", "tier"],
                "additionalProperties": False,
            },
            "handler": _contextual,
        }
    )
    ctx.log("planner ready")


def dispose(ctx) -> None:
    ctx.log("planner disposed")

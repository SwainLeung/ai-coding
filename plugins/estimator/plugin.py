# -*- coding: utf-8 -*-
"""Estimator plugin: exposes estimate/plan as a service and two tools."""

from __future__ import annotations

import json
from pathlib import Path

from vibe_delivery.estimate import estimate
from vibe_delivery.plan import plan


def _estimate_tool(args: dict) -> dict:
    return estimate(
        args["tier"],
        files=args.get("files", 2),
        diff_lines=args.get("diff_lines", 50),
        scenarios=args.get("scenarios", 1),
        tests=args.get("tests", 5),
    )


def apply(ctx) -> None:
    def _plan_tool(args: dict) -> dict:
        path = Path(args["input"])
        if not path.is_absolute():
            path = ctx.root / path
        return plan(json.loads(path.read_text(encoding="utf-8")))

    ctx.register_service("estimate", "1.0.0", {"estimate": estimate, "plan": plan})
    ctx.register_tool(
        {
            "name": "estimate_change",
            "description": "Estimate delivery hours and test seconds for one change from pilot baselines.",
            "danger": "read",
            "parameters": {
                "type": "object",
                "properties": {
                    "tier": {"type": "string", "enum": ["T0", "T1", "T2"], "description": "Change tier"},
                    "files": {"type": "integer", "description": "Changed files"},
                    "diff_lines": {"type": "integer", "description": "Changed lines"},
                    "scenarios": {"type": "integer", "description": "BDD scenarios"},
                    "tests": {"type": "integer", "description": "Number of tests"},
                },
                "required": ["tier"],
                "additionalProperties": False,
            },
            "handler": _estimate_tool,
        }
    )
    ctx.register_tool(
        {
            "name": "plan_changes",
            "description": "Estimate a backlog JSON file and return items sorted by expected hours with totals.",
            "danger": "read",
            "parameters": {
                "type": "object",
                "properties": {"input": {"type": "string", "description": "Backlog JSON path (absolute or repo-relative)"}},
                "required": ["input"],
                "additionalProperties": False,
            },
            "handler": _plan_tool,
        }
    )
    ctx.log("estimator ready")


def dispose(ctx) -> None:
    ctx.log("estimator disposed")

# -*- coding: utf-8 -*-
"""A5: one-way door and autonomy matrix.

The matrix classifies autonomy only. It never grants auto-merge or auto-approval.
T2, protected paths/signals and one-way/irreversible signals always require human approval.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .tiers import compute_tier

SCHEMA = "vibe-delivery-autonomy@1.0.0"


def default_policy() -> dict[str, Any]:
    return {
        "schema_version": SCHEMA,
        "one_way_signals": ["one_way", "one_way_door", "irreversible", "irreversible_change", "destructive", "data_loss", "hard_to_reverse"],
        "levels": {
            "human_required": {"human_approval_required": True, "auto_merge_allowed": False, "description": "T2, protected path/signal, or one-way/irreversible change; human approval required."},
            "gated_assistance": {"human_approval_required": False, "auto_merge_allowed": False, "description": "T1 reversible change: normal gates + independent verification; no automatic merge."},
            "routine_verified": {"human_approval_required": False, "auto_merge_allowed": False, "description": "T0 reversible docs/format change: routine verification and audit; no automatic merge in this policy."},
        },
        "merge_policy": "No automatic merge is granted by this policy. Existing tier/PR/CI rules remain authoritative.",
    }


def load_policy(path: str | Path | None = None) -> dict[str, Any]:
    if not path:
        return default_policy()
    p = Path(path)
    if not p.is_file():
        return default_policy()
    data = json.loads(p.read_text(encoding="utf-8-sig"))
    base = default_policy()
    base.update(data)
    base.setdefault("one_way_signals", default_policy()["one_way_signals"])
    return base


def assess(manifest: dict[str, Any], tiers_cfg: dict[str, Any], policy: dict[str, Any] | None = None, *, verification_status: str | None = None) -> dict[str, Any]:
    policy = policy or default_policy()
    tier, tier_reasons = compute_tier(manifest, tiers_cfg)
    files = [str(f) for f in manifest.get("files", [])]
    signals = {str(s) for s in manifest.get("signals", [])}
    protected_paths = [p for p in tiers_cfg.get("protected_paths", []) if any(f.startswith(p) for f in files)]
    protected_signals = sorted(signals & set(tiers_cfg.get("protected_signals", [])))
    one_way = sorted(signals & set(policy.get("one_way_signals", [])))
    reasons = list(tier_reasons)
    if one_way:
        reasons.append(f"one_way_signals={one_way}")
    if protected_paths:
        reasons.append(f"protected_paths={protected_paths}")
    if protected_signals:
        reasons.append(f"protected_signals={protected_signals}")
    needs_human = tier == "T2" or bool(one_way) or bool(protected_paths) or bool(protected_signals)
    if needs_human:
        level = "human_required"
    elif tier == "T1":
        level = "gated_assistance"
    else:
        level = "routine_verified"
    level_cfg = (policy.get("levels") or {}).get(level, {})
    return {
        "schema_version": SCHEMA,
        "change_id": manifest.get("id"),
        "declared_tier": manifest.get("declared_tier"),
        "computed_tier": tier,
        "autonomy_level": level,
        "one_way": bool(one_way),
        "one_way_signals": one_way,
        "protected_paths_hit": protected_paths,
        "protected_signals_hit": protected_signals,
        "human_approval_required": bool(needs_human or level_cfg.get("human_approval_required")),
        "auto_merge_allowed": False,
        "verification_required": tier != "T0" or bool(one_way) or bool(protected_paths) or bool(protected_signals),
        "verification_status": verification_status,
        "reasons": reasons,
        "merge_policy": policy.get("merge_policy", "No automatic merge is granted by this policy."),
    }

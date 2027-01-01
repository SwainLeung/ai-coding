# -*- coding: utf-8 -*-
"""Versioned change policy for code/workspace changes.

The policy is enforced from artifacts, not caller-asserted stages:
source map -> self-review -> hash-bound human approval -> guarded apply ->
independent verification. It is self-contained in vibe-delivery.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA = "vibe-delivery-change-policy@1.0.0"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _resolve(root: Path, value: str | Path) -> Path:
    path = Path(str(value)).expanduser()
    return path.resolve() if path.is_absolute() else (root / path).resolve()


def _check_file(root: Path, label: str, value: Any, expected_hash: Any, errors: list[str], *, required: bool = True) -> str | None:
    if not value:
        if required:
            errors.append(f"missing:{label}")
        return None
    path = _resolve(root, value)
    if not path.is_file():
        errors.append(f"missing_file:{label}:{value}")
        return None
    actual = _sha(path)
    if expected_hash and str(expected_hash) != actual:
        errors.append(f"hash_mismatch:{label}")
    return actual


def _bundle_hash(evidence: list[dict[str, Any]]) -> str:
    rows = sorted(f"{str(item.get('path'))}:{str(item.get('sha256'))}" for item in evidence)
    return hashlib.sha256(json.dumps(rows, ensure_ascii=False).encode("utf-8")).hexdigest()


def _parse_time(value: Any) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


def validate_change(change: dict[str, Any], root: str | Path | None = None) -> dict[str, Any]:
    root_path = Path(root).expanduser().resolve() if root else Path.cwd().resolve()
    errors: list[str] = []
    warnings: list[str] = []
    if change.get("schema_version") != SCHEMA:
        errors.append("schema_version_invalid")
    target = change.get("target") if isinstance(change.get("target"), dict) else {}
    source_map = change.get("source_map") if isinstance(change.get("source_map"), dict) else {}
    _check_file(root_path, "source_map.source_path", source_map.get("source_path"), source_map.get("source_hash"), errors)
    _check_file(root_path, "source_map.artifact_path", source_map.get("artifact_path"), source_map.get("artifact_hash"), errors)
    if not source_map.get("target_id") or not target.get("id"):
        errors.append("target_id_missing")
    elif str(source_map.get("target_id")) != str(target.get("id")):
        errors.append("source_map_target_id_mismatch")
    if not target.get("reference"):
        warnings.append("target_reference_missing")

    before_after = change.get("before_after") if isinstance(change.get("before_after"), dict) else {}
    _check_file(root_path, "before_after.before_path", before_after.get("before_path"), before_after.get("before_hash"), errors)
    _check_file(root_path, "before_after.after_path", before_after.get("after_path"), before_after.get("after_hash"), errors)
    rollback = before_after.get("rollback") if isinstance(before_after.get("rollback"), dict) else {}
    _check_file(root_path, "before_after.rollback.backup_path", rollback.get("backup_path"), rollback.get("restore_hash"), errors)
    if not rollback.get("strategy"):
        errors.append("rollback_strategy_missing")
    if before_after.get("before_hash") and before_after.get("after_hash") and before_after["before_hash"] == before_after["after_hash"]:
        warnings.append("before_after_identical_hash")

    self_review = change.get("self_review") if isinstance(change.get("self_review"), dict) else {}
    evidence = self_review.get("evidence") if isinstance(self_review.get("evidence"), list) else []
    if not evidence:
        errors.append("self_review_evidence_missing")
    for index, item in enumerate(evidence):
        if not isinstance(item, dict):
            errors.append(f"self_review_evidence_invalid:{index}")
            continue
        _check_file(root_path, f"self_review.evidence[{index}]", item.get("path"), item.get("sha256"), errors)
        if item.get("status") not in ("pass", "warn"):
            errors.append(f"self_review_evidence_not_passed:{item.get('gate') or index}:{item.get('status')}")
    computed_bundle = _bundle_hash([item for item in evidence if isinstance(item, dict)])
    if self_review.get("bundle_hash") and str(self_review.get("bundle_hash")) != computed_bundle:
        errors.append("self_review_bundle_hash_mismatch")
    if not self_review.get("bundle_hash"):
        errors.append("self_review_bundle_hash_missing")
    if self_review.get("status") not in ("pass", "warn"):
        errors.append("self_review_not_passed")

    approval = change.get("approval") if isinstance(change.get("approval"), dict) else {}
    approved = bool(approval.get("approved")) and approval.get("status") == "approved"
    if approved:
        if not approval.get("approver"):
            errors.append("approval_approver_missing")
        if not approval.get("approved_at"):
            errors.append("approval_time_missing")
        if str(approval.get("approved_source_hash") or "") != str(source_map.get("source_hash") or ""):
            errors.append("approval_source_hash_mismatch")
        if str(approval.get("approved_artifact_hash") or "") != str(source_map.get("artifact_hash") or ""):
            errors.append("approval_artifact_hash_mismatch")
        if str(approval.get("approved_review_bundle_hash") or "") != computed_bundle:
            errors.append("approval_review_bundle_hash_mismatch")
        expires = _parse_time(approval.get("expires_at"))
        if expires is not None and expires < datetime.now(timezone.utc):
            errors.append("approval_expired")
    elif approval and approval.get("status") not in (None, "pending"):
        errors.append("approval_status_invalid")

    apply_info = change.get("apply") if isinstance(change.get("apply"), dict) else {}
    applied = apply_info.get("status") == "applied"
    if applied:
        if not approved:
            errors.append("apply_without_approval")
        if str(apply_info.get("approved_source_hash") or "") != str(source_map.get("source_hash") or ""):
            errors.append("apply_source_hash_mismatch")
        if str(apply_info.get("approved_artifact_hash") or "") != str(source_map.get("artifact_hash") or ""):
            errors.append("apply_artifact_hash_mismatch")
        _check_file(root_path, "apply.backup_path", apply_info.get("backup_path"), None, errors)
        if apply_info.get("readback_verified") is not True:
            errors.append("apply_readback_not_verified")

    verify = change.get("verify") if isinstance(change.get("verify"), dict) else {}
    if applied:
        _check_file(root_path, "verify.report_path", verify.get("report_path"), verify.get("sha256"), errors)
        if verify.get("status") != "pass":
            errors.append("verify_not_passed")
        checks = verify.get("checks") if isinstance(verify.get("checks"), dict) else {}
        if not checks or not all(value is True for value in checks.values()):
            errors.append("verify_checks_failed")
        if int(verify.get("runtime_errors") or 0) != 0:
            errors.append("verify_runtime_errors")
        if verify.get("compare_status") == "regressed":
            errors.append("verify_regressed")
    elif verify:
        warnings.append("verify_present_before_apply")

    if any(error.startswith(("missing:", "missing_file:", "hash_mismatch:source_map", "source_map_target_id")) for error in errors):
        stage = "local_map_missing"
    elif any(error.startswith(("self_review", "hash_mismatch:self_review")) for error in errors):
        stage = "self_review_pending"
    elif not approved:
        stage = "approval_pending"
    elif not applied:
        stage = "approved_ready_to_apply"
    elif any(error.startswith("apply") or error in ("apply_without_approval", "apply_readback_not_verified") for error in errors):
        stage = "apply_blocked"
    elif any(error.startswith("verify") for error in errors):
        stage = "verify_failed"
    else:
        stage = "verified"
    next_action = {
        "local_map_missing": "record local source/artifact hashes and target mapping",
        "self_review_pending": "run tests/lint/security and bind the self-review evidence bundle",
        "approval_pending": "present exact source/artifact/review hashes for human approval",
        "approved_ready_to_apply": "apply through the guarded apply path",
        "apply_blocked": "fix the apply/readback mismatch before continuing",
        "verify_failed": "run post-apply verification and rollback if the workspace is wrong",
        "verified": "change is verified; keep before/after and verification evidence",
    }.get(stage, "inspect errors")
    return {
        "schema_version": SCHEMA, "change_id": change.get("change_id"), "workspace": change.get("workspace"),
        "stage": stage, "status": "pass" if not errors else "blocked", "errors": sorted(set(errors)), "warnings": sorted(set(warnings)),
        "next_action": next_action,
        "hashes": {"source": source_map.get("source_hash"), "artifact": source_map.get("artifact_hash"), "self_review_bundle": computed_bundle, "before": before_after.get("before_hash"), "after": before_after.get("after_hash")},
        "policy": "Every change carries local source/artifact map, before/after plus rollback, hash-bound self-review and human approval, guarded apply and independent post-apply verification.",
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [f"# Change Policy Report — {report.get('workspace') or ''} / {report.get('change_id') or ''}", ""]
    lines.append(f"- Status: **{report.get('status')}** · Stage: **{report.get('stage')}**")
    lines.append(f"- Next action: {report.get('next_action')}")
    lines.append("")
    lines.append("## Bound hashes")
    for key, value in (report.get("hashes") or {}).items():
        lines.append(f"- `{key}`: `{value}`")
    lines.append("")
    lines.append("## Errors")
    lines.extend([f"- {item}" for item in report.get("errors", [])] or ["- none"])
    lines.append("")
    lines.append("## Warnings")
    lines.extend([f"- {item}" for item in report.get("warnings", [])] or ["- none"])
    return "\n".join(lines).rstrip() + "\n"

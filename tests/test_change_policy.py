# -*- coding: utf-8 -*-
"""Tests for the generic vibe-delivery change policy state machine."""

from __future__ import annotations

import copy
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from vibe_delivery.change_policy import SCHEMA, _bundle_hash, validate_change  # noqa: E402


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class ChangePolicyTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(); self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        for name, text in {
            "source.py": "print('new')\n", "artifact.txt": "built artifact", "before.txt": "old", "after.txt": "new",
            "backup.json": '{"revision":"old"}', "tests.json": '{"status":"pass"}', "verify.json": '{"status":"pass"}',
        }.items():
            (self.root / name).write_text(text, encoding="utf-8")
        self.evidence = [{"gate": "tests", "path": "tests.json", "status": "pass", "sha256": sha(self.root / "tests.json")}]
        self.base = {
            "schema_version": SCHEMA, "change_id": "CHG-1", "workspace": "example",
            "target": {"kind": "workspace", "id": "main", "reference": "workspace"},
            "source_map": {"source_path": "source.py", "source_hash": sha(self.root / "source.py"), "artifact_path": "artifact.txt", "artifact_hash": sha(self.root / "artifact.txt"), "target_id": "main"},
            "before_after": {"before_path": "before.txt", "before_hash": sha(self.root / "before.txt"), "after_path": "after.txt", "after_hash": sha(self.root / "after.txt"), "rollback": {"backup_path": "backup.json", "restore_hash": sha(self.root / "backup.json"), "strategy": "restore previous artifact"}},
            "self_review": {"status": "pass", "evidence": self.evidence, "bundle_hash": _bundle_hash(self.evidence)},
            "approval": {"status": "pending", "approved": False},
            "apply": {"status": "pending"},
        }

    def approved(self):
        change = copy.deepcopy(self.base)
        change["approval"] = {"status": "approved", "approved": True, "approver": "owner", "approved_at": "2027-01-01T00:00:00+00:00", "approved_source_hash": change["source_map"]["source_hash"], "approved_artifact_hash": change["source_map"]["artifact_hash"], "approved_review_bundle_hash": change["self_review"]["bundle_hash"]}
        return change

    def applied(self):
        change = self.approved()
        change["apply"] = {"status": "applied", "approved_source_hash": change["source_map"]["source_hash"], "approved_artifact_hash": change["source_map"]["artifact_hash"], "backup_path": "backup.json", "readback_verified": True}
        change["verify"] = {"status": "pass", "report_path": "verify.json", "sha256": sha(self.root / "verify.json"), "checks": {"tests_pass": True, "expected_output": True}, "runtime_errors": 0, "compare_status": "improved"}
        return change

    def test_stages_from_approval_to_verified(self):
        pending = validate_change(self.base, self.root)
        self.assertEqual(pending["status"], "pass"); self.assertEqual(pending["stage"], "approval_pending")
        ready = validate_change(self.approved(), self.root)
        self.assertEqual(ready["status"], "pass"); self.assertEqual(ready["stage"], "approved_ready_to_apply")
        done = validate_change(self.applied(), self.root)
        self.assertEqual(done["status"], "pass"); self.assertEqual(done["stage"], "verified")

    def test_source_change_invalidates_approval(self):
        change = self.approved(); change["source_map"]["source_hash"] = "changed"
        report = validate_change(change, self.root)
        self.assertEqual(report["status"], "blocked")
        self.assertIn("approval_source_hash_mismatch", report["errors"])
        self.assertIn("hash_mismatch:source_map.source_path", report["errors"])

    def test_apply_without_approval_blocks(self):
        change = self.applied(); change["approval"] = {"status": "pending", "approved": False}
        report = validate_change(change, self.root)
        self.assertEqual(report["status"], "blocked")
        self.assertIn("apply_without_approval", report["errors"])

    def test_self_review_failure_blocks(self):
        change = self.approved(); change["self_review"]["evidence"][0]["status"] = "blocked"; change["self_review"]["bundle_hash"] = _bundle_hash(change["self_review"]["evidence"])
        report = validate_change(change, self.root)
        self.assertEqual(report["status"], "blocked")
        self.assertIn("self_review_evidence_not_passed:tests:blocked", report["errors"])

    def test_verify_failure_blocks(self):
        change = self.applied(); change["verify"]["checks"]["expected_output"] = False
        report = validate_change(change, self.root)
        self.assertEqual(report["status"], "blocked"); self.assertEqual(report["stage"], "verify_failed")
        self.assertIn("verify_checks_failed", report["errors"])
        self.assertIn("backup_path", change["before_after"]["rollback"])


if __name__ == "__main__":
    unittest.main()

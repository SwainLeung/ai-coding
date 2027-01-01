# -*- coding: utf-8 -*-
"""Tests for A1 failure->rule proposals and A2 pattern registry."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from vibe_delivery.failure_to_rule import propose_rules  # noqa: E402
from vibe_delivery.pattern_registry import ingest_failures, load_registry, write_registry  # noqa: E402


class FailureToRuleTests(unittest.TestCase):
    def failures(self):
        return [
            {"id": "F1", "gate": "G-TDD-01", "failure_class": "missing_red_test", "summary": "regression test missing before implementation"},
            {"id": "F2", "gate": "G-TDD-01", "failure_class": "missing_red_test", "summary": "another missing regression test"},
            {"id": "F3", "gate": "G-META-01", "failure_class": "typo_in_summary", "summary": "one-off typo"},
        ]

    def test_repeated_pattern_creates_proposal_only(self):
        report = propose_rules(self.failures())
        self.assertEqual(report["summary"]["proposals"], 1)
        proposal = report["proposals"][0]
        self.assertEqual(proposal["occurrence_count"], 2)
        self.assertEqual(proposal["recommendation_target"], "test")
        self.assertTrue(proposal["requires_human_approval"])
        self.assertFalse(proposal["auto_apply"])
        self.assertEqual(proposal["status"], "proposal_only")
        self.assertEqual(report["summary"]["one_offs"], 1)

    def test_one_off_never_becomes_a_proposal(self):
        report = propose_rules([{"id": "F1", "gate": "G-META-01", "failure_class": "typo"}])
        self.assertEqual(report["proposals"], [])
        self.assertEqual(report["summary"]["auto_applied"], 0)

    def test_pattern_registry_is_observational_and_persistent(self):
        registry = ingest_failures(load_registry(self.missing_path()), self.failures())
        self.assertEqual(registry["summary"]["patterns"], 2)
        self.assertEqual(registry["summary"]["candidates"], 1)
        self.assertTrue(all(p["auto_apply"] is False for p in registry["patterns"]))
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "patterns.json"
            write_registry(path, registry)
            loaded = load_registry(path)
            self.assertEqual(loaded["summary"]["candidates"], 1)

    def missing_path(self):
        return Path(tempfile.gettempdir()) / "vd-pattern-registry-does-not-exist.json"


if __name__ == "__main__":
    unittest.main()

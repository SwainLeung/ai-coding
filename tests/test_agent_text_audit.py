# -*- coding: utf-8 -*-
"""Tests for the built-in read-only agent text inventory and preregistration."""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from vibe_delivery.agent_text_audit import build_inventory, build_preregistration, render_inventory_markdown  # noqa: E402


class AgentTextAuditTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(); self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        (self.root / "AGENTS.md").write_text("# Rules\n\n- Run python scripts/check_project.py before commit\n- Human approval is required for T2\n- Never modify governance data\n", encoding="utf-8")
        (self.root / "README.md").write_text("# Repo\n\nEntry point.\n", encoding="utf-8")
        (self.root / "CHANGELOG.md").write_text("# Changelog\n\n- old change\n", encoding="utf-8")
        (self.root / "docs").mkdir()
        (self.root / "docs" / "arch.md").write_text("The source of truth is defined in src/gates.py.\n", encoding="utf-8")
        (self.root / "skills").mkdir()
        (self.root / "skills" / "demo.md").write_text("# Skill\n\nRun python scripts/audit.py\n", encoding="utf-8")

    def test_inventory_is_read_only_and_classifies_candidates(self):
        before = {p.relative_to(self.root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in self.root.rglob("*") if p.is_file()}
        report = build_inventory(self.root)
        after = {p.relative_to(self.root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in self.root.rglob("*") if p.is_file()}
        self.assertEqual(before, after)
        self.assertEqual(report["summary"]["files"], 5)
        self.assertEqual(report["summary"]["by_role"]["agent_instruction"], 2)
        self.assertEqual(report["summary"]["by_role"]["historical_or_reference"], 1)
        by_path = {item["path"]: item for item in report["files"]}
        self.assertEqual(by_path["CHANGELOG.md"]["role"], "historical_or_reference")
        classes = {s["classification"] for s in by_path["AGENTS.md"]["statements"]}
        self.assertIn("enforceable_by_mechanism", classes)
        self.assertIn("irreducible_judgment", classes)
        self.assertTrue(all(item.get("review_required") for item in by_path["AGENTS.md"]["statements"]))
        self.assertIn("Agent-facing Text Inventory", render_inventory_markdown(report))

    def test_preregistration_freezes_conditions_runs_and_rule(self):
        report = build_preregistration()
        self.assertEqual(report["status"], "preregistered_not_run")
        self.assertEqual([c["id"] for c in report["conditions"]], ["A", "B", "C"])
        self.assertEqual(report["runs_per_condition"], 3)
        self.assertEqual(report["keep_rule"]["threshold_points"], 2)
        self.assertEqual(len(report["preregistration_hash"]), 64)
        self.assertEqual(report, build_preregistration())
        self.assertTrue(report["controls"])


if __name__ == "__main__":
    unittest.main()

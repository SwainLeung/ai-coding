# -*- coding: utf-8 -*-
"""Tests for A5 one-way door and autonomy matrix."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from vibe_delivery.autonomy import assess, load_policy  # noqa: E402

TIERS = json.loads((ROOT / "config" / "tiers.json").read_text(encoding="utf-8"))


class AutonomyTests(unittest.TestCase):
    def test_reversible_t0_is_routine_but_no_auto_merge(self):
        report = assess({"id": "C1", "declared_tier": "T0", "files": ["README.md"], "diff_lines": 4, "signals": []}, TIERS, load_policy(ROOT / "config" / "autonomy-policy.json"))
        self.assertEqual(report["computed_tier"], "T0")
        self.assertEqual(report["autonomy_level"], "routine_verified")
        self.assertFalse(report["human_approval_required"])
        self.assertFalse(report["auto_merge_allowed"])
        self.assertIn("No automatic merge", report["merge_policy"])

    def test_t1_is_gated_assistance(self):
        report = assess({"id": "C2", "declared_tier": "T1", "files": ["src/app.py"], "diff_lines": 20, "signals": []}, TIERS)
        self.assertEqual(report["computed_tier"], "T1")
        self.assertEqual(report["autonomy_level"], "gated_assistance")
        self.assertTrue(report["verification_required"])

    def test_protected_path_and_one_way_signal_require_human(self):
        protected = assess({"id": "C3", "declared_tier": "T2", "files": ["oracle/data.json"], "diff_lines": 2, "signals": []}, TIERS)
        self.assertEqual(protected["computed_tier"], "T2")
        self.assertEqual(protected["autonomy_level"], "human_required")
        self.assertTrue(protected["human_approval_required"])
        one_way = assess({"id": "C4", "declared_tier": "T1", "files": ["README.md"], "diff_lines": 2, "signals": ["one_way"]}, TIERS)
        self.assertTrue(one_way["one_way"])
        self.assertTrue(one_way["human_approval_required"])
        self.assertFalse(one_way["auto_merge_allowed"])
        self.assertTrue(one_way["verification_required"])


if __name__ == "__main__":
    unittest.main()

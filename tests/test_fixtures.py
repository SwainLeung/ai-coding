# -*- coding: utf-8 -*-
"""分级夹具：T0 轻量档与“降级声明”反例。"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.package import run_package  # noqa: E402

T0_CHANGE = "examples/CHG-2026-002-docs"
T1_CHANGE = "examples/CHG-2026-004-t1-readingtime"
DOWNGRADE_CHANGE = "examples/CHG-2026-003-downgrade"
PILOT_CHANGE = "examples/PILOT-AINOVEL-001-candidate-archive"


class T0PackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = run_package(ROOT, T0_CHANGE)

    def test_t0_package_passes(self):
        self.assertEqual(self.result["status"], "pass")
        self.assertEqual(self.result["declared_tier"], "T0")
        self.assertEqual(self.result["computed_tier"], "T0")

    def test_only_five_gates_run(self):
        executed = [g for g in self.result["gates"] if g["status"] != "skip"]
        skipped = {g["gate_id"] for g in self.result["gates"] if g["status"] == "skip"}
        self.assertEqual(len(executed), 5)
        for gate_id in ("G-BDD-01", "G-TDD-01", "G-MUT-01", "G-ORACLE-01", "G-REVIEW-01"):
            self.assertIn(gate_id, skipped)

    def test_cost_within_t0_budget(self):
        cost = sum(g["cost_seconds"] for g in self.result["gates"] if g["status"] != "skip")
        self.assertEqual(cost, 10)
        self.assertLessEqual(cost, 60)


class T1PackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = run_package(ROOT, T1_CHANGE)

    def test_t1_package_passes(self):
        self.assertEqual(self.result["status"], "pass")
        self.assertEqual(self.result["declared_tier"], "T1")
        self.assertEqual(self.result["computed_tier"], "T1")

    def test_ten_gates_run_and_heavy_ones_skip(self):
        executed = [g for g in self.result["gates"] if g["status"] != "skip"]
        skipped = {g["gate_id"] for g in self.result["gates"] if g["status"] == "skip"}
        self.assertEqual(len(executed), 10)
        for gate_id in ("G-SPEC-L3", "G-ORACLE-01", "G-MUT-01", "G-REVIEW-01"):
            self.assertIn(gate_id, skipped)

    def test_cost_within_t1_budget(self):
        cost = sum(g["cost_seconds"] for g in self.result["gates"] if g["status"] != "skip")
        self.assertEqual(cost, 70)
        self.assertLessEqual(cost, 300)


class PilotPackageTests(unittest.TestCase):
    """外部变更包自带真值与变异配置（AI novel 影子试点）。"""

    @classmethod
    def setUpClass(cls):
        cls.result = run_package(ROOT, PILOT_CHANGE)

    def test_pilot_t2_passes_all_gates(self):
        self.assertEqual(self.result["status"], "pass")
        self.assertEqual(self.result["computed_tier"], "T2")
        self.assertTrue(all(g["status"] == "pass" for g in self.result["gates"]))

    def test_pilot_uses_local_truth_and_mutants(self):
        oracle = next(g for g in self.result["gates"] if g["gate_id"] == "G-ORACLE-01")
        mutation = next(g for g in self.result["gates"] if g["gate_id"] == "G-MUT-01")
        self.assertIn("files=4", oracle["detail"])
        self.assertIn("6/6", mutation["detail"])
        self.assertEqual(self.result["mutation"]["score"], 1.0)


class DowngradePackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = run_package(ROOT, DOWNGRADE_CHANGE)

    def test_computed_tier_is_t2(self):
        self.assertEqual(self.result["computed_tier"], "T2")

    def test_tier_gate_blocks_downgrade(self):
        tier = next(g for g in self.result["gates"] if g["gate_id"] == "G-TIER-01")
        self.assertEqual(tier["status"], "fail")
        self.assertTrue(any("降级" in f["title"] for f in tier["findings"]))

    def test_package_is_blocked(self):
        self.assertEqual(self.result["status"], "fail")


if __name__ == "__main__":
    unittest.main()

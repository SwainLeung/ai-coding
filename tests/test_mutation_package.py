# -*- coding: utf-8 -*-
"""变异测试与变更包整体判定。"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.constants import load_json  # noqa: E402
from vibe_delivery.mutation import run_mutation  # noqa: E402
from vibe_delivery.package import run_package  # noqa: E402


class MutationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mutation = run_mutation(ROOT, load_json("config/mutation.json"))

    def test_all_mutants_executed(self):
        self.assertEqual(self.mutation["total"], 6)
        self.assertEqual(self.mutation["errors"], 0)

    def test_no_mutant_survives(self):
        survivors = [r["id"] for r in self.mutation["results"] if r["status"] == "survived"]
        self.assertEqual(survivors, [])

    def test_score_meets_threshold(self):
        self.assertAlmostEqual(self.mutation["score"], 1.0, places=3)
        self.assertGreaterEqual(self.mutation["score"], 0.9)


class PackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = run_package(ROOT)

    def test_package_passes_after_repair(self):
        self.assertEqual(self.result["status"], "pass")

    def test_all_gates_pass(self):
        failing = [g["gate_id"] for g in self.result["gates"] if g["status"] != "pass"]
        self.assertEqual(failing, [])

    def test_declared_equals_computed_tier(self):
        self.assertEqual(self.result["declared_tier"], self.result["computed_tier"])
        self.assertEqual(self.result["declared_tier"], "T2")

    def test_trace_coverage_complete(self):
        self.assertEqual(self.result["trace_coverage"], 1.0)


if __name__ == "__main__":
    unittest.main()

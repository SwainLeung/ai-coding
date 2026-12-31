# -*- coding: utf-8 -*-
"""门禁分阶段检查点测试：spec/test/verify 打破后置线性执行。"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.package import run_package  # noqa: E402


def _statuses(result):
    return {g["gate_id"]: g["status"] for g in result["gates"]}


class CheckpointTests(unittest.TestCase):
    def test_spec_phase_only_sdd_ddd_gates(self):
        result = run_package(ROOT, phases=["spec"])
        statuses = _statuses(result)
        self.assertEqual(statuses["G-SPEC-L3"], "pass")
        self.assertEqual(statuses["G-DDD-01"], "pass")
        self.assertEqual(statuses["G-BDD-01"], "skip")
        self.assertEqual(statuses["G-MUT-01"], "skip")
        self.assertEqual(statuses["G-REVIEW-01"], "skip")

    def test_test_phase_skips_oracle_mutation_review_cost(self):
        result = run_package(ROOT, phases=["test"])
        statuses = _statuses(result)
        self.assertEqual(statuses["G-BDD-01"], "pass")
        self.assertEqual(statuses["G-TDD-01"], "pass")
        self.assertEqual(statuses["G-TRACE-01"], "pass")
        self.assertEqual(statuses["G-ORACLE-01"], "skip")
        self.assertEqual(statuses["G-MUT-01"], "skip")
        self.assertEqual(statuses["G-COST-01"], "skip")
        self.assertEqual(statuses["G-REVIEW-01"], "skip")

    def test_verify_phase_runs_all_required(self):
        result = run_package(ROOT, phases=["verify"])
        statuses = _statuses(result)
        self.assertEqual(sum(1 for s in statuses.values() if s != "skip"), 14)
        self.assertEqual(statuses["G-MUT-01"], "pass")

    def test_unknown_phase_rejected(self):
        with self.assertRaises(ValueError):
            run_package(ROOT, phases=["nope"])


if __name__ == "__main__":
    unittest.main()

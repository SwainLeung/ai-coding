# -*- coding: utf-8 -*-
"""工期估算器测试。"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.estimate import estimate  # noqa: E402


class EstimateTests(unittest.TestCase):
    def test_t1_matches_ssot_baseline_order_of_magnitude(self):
        result = estimate("T1", files=2, diff_lines=24, scenarios=1, tests=10)
        self.assertAlmostEqual(result["human_hours"]["expected"], 0.92, places=2)
        self.assertLess(result["human_hours"]["low"], result["human_hours"]["expected"])
        self.assertLess(result["human_hours"]["expected"], result["human_hours"]["high"])
        self.assertEqual(result["baselines"][0]["id"], "SSOT-T1")
        self.assertEqual(result["baselines"][0]["human_hours"], 1.0)
        self.assertEqual(result["test_seconds"], 0.2)

    def test_larger_change_estimates_more(self):
        small = estimate("T1", files=2, diff_lines=20, scenarios=1, tests=4)
        large = estimate("T1", files=10, diff_lines=400, scenarios=4, tests=20)
        self.assertGreater(large["human_hours"]["expected"], small["human_hours"]["expected"])

    def test_tier_ordering(self):
        t0 = estimate("T0", files=2, diff_lines=20, scenarios=0, tests=2)
        t1 = estimate("T1", files=2, diff_lines=20, scenarios=1, tests=4)
        t2 = estimate("T2", files=2, diff_lines=20, scenarios=1, tests=4)
        self.assertLess(t0["human_hours"]["expected"], t1["human_hours"]["expected"])
        self.assertLess(t1["human_hours"]["expected"], t2["human_hours"]["expected"])

    def test_rejects_unknown_tier_and_negative_inputs(self):
        with self.assertRaises(ValueError):
            estimate("T9")
        with self.assertRaises(ValueError):
            estimate("T1", files=-1)

    def test_confidence_is_low_with_single_sample(self):
        self.assertEqual(estimate("T1")["confidence"], "low")


if __name__ == "__main__":
    unittest.main()

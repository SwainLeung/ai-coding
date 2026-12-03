# -*- coding: utf-8 -*-
"""估算系数校准测试。"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.calibrate import apply_factor, calibrate  # noqa: E402
from vibe_delivery.constants import load_json  # noqa: E402


class CalibrateTests(unittest.TestCase):
    def setUp(self):
        self.cfg = load_json("config/estimates.json")

    def test_rows_match_baselines(self):
        result = calibrate(self.cfg)
        self.assertEqual(len(result["rows"]), 3)
        ids = [r["id"] for r in result["rows"]]
        self.assertEqual(ids, ["SSOT-T1", "AINOVEL-T2", "ADS-T1"])
        self.assertEqual(result["rows"][0]["residual_pct"], 14.4)
        self.assertEqual(result["rows"][2]["residual_pct"], -41.3)
        self.assertGreater(result["rows"][1]["factor"], 1.0)

    def test_suggested_factor_is_near_current(self):
        result = calibrate(self.cfg)
        self.assertAlmostEqual(result["suggested_factor"], 0.977, places=3)
        self.assertLess(result["suggested_factor"], result["current_factor"])
        self.assertLess(result["mean_abs_residual_pct"], 25)

    def test_apply_factor_sets_value(self):
        updated = apply_factor(self.cfg, 1.123)
        self.assertEqual(updated["model"]["calibration_factor"], 1.123)
        self.assertEqual(self.cfg["model"]["calibration_factor"], 1.05)


if __name__ == "__main__":
    unittest.main()

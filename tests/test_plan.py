# -*- coding: utf-8 -*-
"""Backlog 规划器测试。"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from vibe_delivery.plan import plan  # noqa: E402
from plan_changes import _markdown  # noqa: E402


class PlanTests(unittest.TestCase):
    def setUp(self):
        self.backlog = json.loads((ROOT / "config" / "backlog.example.json").read_text(encoding="utf-8"))

    def test_totals_are_sum_of_items(self):
        result = plan(self.backlog)
        expected = round(sum(i["human_hours"]["expected"] for i in result["items"]), 2)
        self.assertEqual(result["totals"]["expected"], expected)
        self.assertEqual(result["count"], 3)
        self.assertEqual(result["by_tier"], {"T0": 1, "T1": 1, "T2": 1})

    def test_items_sorted_by_expected_hours(self):
        result = plan(self.backlog)
        values = [i["human_hours"]["expected"] for i in result["items"]]
        self.assertEqual(values, sorted(values))
        self.assertEqual(result["items"][0]["id"], "NEXT-001")
        self.assertEqual(result["items"][-1]["id"], "NEXT-003")

    def test_markdown_contains_totals(self):
        result = plan(self.backlog)
        text = _markdown(result)
        self.assertIn("**合计**", text)
        self.assertIn(str(result["totals"]["expected"]), text)
        self.assertIn("NEXT-002", text)

    def test_invalid_tier_is_rejected(self):
        bad = {"items": [{"id": "X", "tier": "T9"}]}
        with self.assertRaises(ValueError):
            plan(bad)


if __name__ == "__main__":
    unittest.main()

# -*- coding: utf-8 -*-
"""CEM 上下文索引测试。"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.context_index import build, search  # noqa: E402


class ContextIndexTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = build(ROOT)

    def test_index_contains_spec_and_evidence(self):
        paths = {e["path"] for e in self.index["entries"]}
        self.assertGreater(len(paths), 20)
        self.assertIn("examples/CHG-2026-001-coupon/spec.json", paths)
        self.assertTrue(any(p.endswith("evidence/tdd.json") for p in paths))

    def test_query_finds_coupon_spec(self):
        hits = search(self.index, "coupon")
        self.assertTrue(hits)
        self.assertIn("examples/CHG-2026-001-coupon/spec.json", [h["path"] for h in hits])

    def test_query_without_match_returns_empty(self):
        self.assertEqual(search(self.index, "zzzz-not-found-keyword"), [])


if __name__ == "__main__":
    unittest.main()

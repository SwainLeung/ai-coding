# -*- coding: utf-8 -*-
"""跨仓 SDD 联合检查（仅测本仓库部分，不依赖 Ads 路径）。"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from sdd_joint_check import check_ai_coding  # noqa: E402


class JointCheckTests(unittest.TestCase):
    def test_ai_coding_examples_are_valid(self):
        result = check_ai_coding()
        self.assertEqual(result["errors"], [])
        self.assertGreaterEqual(result["examples"], 4)


if __name__ == "__main__":
    unittest.main()

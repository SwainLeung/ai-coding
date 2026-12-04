# -*- coding: utf-8 -*-
"""BDD 场景绑定执行测试。"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "templates" / "method-stack"))

from bdd_run import run  # noqa: E402

FEATURE = """# language: zh-CN
功能: 示例

  @req:REQ-001 @test:test_pass
  场景: 通过
    假如 条件
    当 动作
    那么 结果

  @req:REQ-002 @test:test_missing
  场景: 缺失
    假如 条件
    当 动作
    那么 结果
"""


class BddRunTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "tests").mkdir()
        (self.root / "tests" / "test_demo.py").write_text(
            "import unittest\n\nclass T(unittest.TestCase):\n    def test_pass(self):\n        pass\n",
            encoding="utf-8",
        )
        (self.root / "features").mkdir()
        (self.root / "features" / "demo.feature").write_text(FEATURE, encoding="utf-8")

    def tearDown(self):
        self._tmp.cleanup()

    def test_parses_scenarios_and_runs_bound_tests(self):
        report = run(self.root)
        self.assertEqual(report["summary"]["total"], 2)
        self.assertEqual(report["summary"]["passed"], 1)
        self.assertEqual(report["summary"]["missing"], 1)

    def test_failing_bound_test_is_reported(self):
        (self.root / "tests" / "test_demo.py").write_text(
            "import unittest\n\nclass T(unittest.TestCase):\n    def test_pass(self):\n        self.fail('boom')\n",
            encoding="utf-8",
        )
        report = run(self.root)
        self.assertEqual(report["summary"]["failed"], 1)


if __name__ == "__main__":
    unittest.main()

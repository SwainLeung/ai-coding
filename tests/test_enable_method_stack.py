# -*- coding: utf-8 -*-
"""一键方法栈注入测试。"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from enable_method_stack import enable  # noqa: E402


class EnableMethodStackTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "tests").mkdir()
        (self.root / "tests" / "test_sample.py").write_text("def test_sample():\n    assert True\n", encoding="utf-8")

    def tearDown(self):
        self._tmp.cleanup()

    def test_dry_run_writes_nothing(self):
        result = enable(self.root, "demo", write=False)
        self.assertTrue(result["created"])
        self.assertFalse((self.root / ".specify").exists())
        self.assertEqual(result["tests_found"], 1)

    def test_write_creates_method_stack(self):
        enable(self.root, "demo", write=True)
        for rel in (
            ".specify/memory/constitution.md",
            "governance/METHOD-STACK.md",
            "governance/ddd/context-map.json",
            "governance/templates/tdd.json",
            "scripts/sdd_check.py",
            "scripts/governance_selfcheck.py",
            "scripts/bdd_run.py",
            ".github/workflows/method-stack.yml",
            ".gitattributes",
        ):
            self.assertTrue((self.root / rel).is_file(), rel)

    def test_checkers_pass_on_fresh_project_with_warnings(self):
        enable(self.root, "demo", write=True)
        sdd = subprocess.run(
            [sys.executable, "scripts/sdd_check.py"], cwd=self.root, capture_output=True, text=True, encoding="utf-8"
        )
        self.assertEqual(sdd.returncode, 0, sdd.stderr)
        gov = subprocess.run(
            [sys.executable, "scripts/governance_selfcheck.py"],
            cwd=self.root,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(gov.returncode, 0, gov.stderr)

    def test_second_run_skips_and_warns_without_git(self):
        enable(self.root, "demo", write=True)
        result = enable(self.root, "demo", write=True)
        self.assertEqual(set(item["action"] for item in result["plan"]), {"skip"})
        self.assertTrue(any("not a git repo" in w for w in result["warnings"]))


if __name__ == "__main__":
    unittest.main()

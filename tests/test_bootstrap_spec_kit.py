# -*- coding: utf-8 -*-
"""Spec Kit 启动包测试。"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from bootstrap_spec_kit import bootstrap  # noqa: E402


class BootstrapTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_dry_run_writes_nothing(self):
        result = bootstrap(self.root, manual=True, write=False)
        self.assertEqual(result["errors"], [])
        self.assertTrue(result["created"])
        self.assertFalse((self.root / ".specify").exists())
        self.assertFalse((self.root / "specs").exists())

    def test_manual_write_creates_minimum_files(self):
        bootstrap(self.root, manual=True, write=True)
        constitution = self.root / ".specify" / "memory" / "constitution.md"
        self.assertTrue(constitution.is_file())
        self.assertNotIn("TODO-DATE", constitution.read_text(encoding="utf-8"))
        self.assertTrue((self.root / "specs" / "README.md").is_file())
        self.assertTrue((self.root / "scripts" / "sdd_check.py").is_file())
        self.assertTrue((self.root / "governance" / "SPEC-KIT.md").is_file())

    def test_second_run_skips_existing(self):
        bootstrap(self.root, manual=True, write=True)
        result = bootstrap(self.root, manual=True, write=True)
        actions = {item["path"]: item["action"] for item in result["plan"]}
        self.assertEqual(set(actions.values()), {"skip"})

    def test_requires_constitution_without_manual(self):
        result = bootstrap(self.root, manual=False, write=False)
        self.assertTrue(result["errors"])


if __name__ == "__main__":
    unittest.main()

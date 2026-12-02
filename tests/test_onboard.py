# -*- coding: utf-8 -*-
"""第二项目上架脚手架测试。"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from onboard_project import scaffold  # noqa: E402


class OnboardTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "src").mkdir()

    def tearDown(self):
        self._tmp.cleanup()

    def test_dry_run_writes_nothing(self):
        result = scaffold(self.root, "PILOT-TEST-001", "T2", write=False)
        self.assertFalse(result["written"])
        self.assertFalse((self.root / "governance").exists())
        self.assertEqual(len(result["files"]), 7)
        self.assertEqual(result["estimate"]["tier"], "T2")
        self.assertGreater(result["estimate"]["human_hours"]["expected"], 0)

    def test_write_creates_governance_package(self):
        scaffold(self.root, "PILOT-TEST-001", "T2", write=True)
        target = self.root / "governance" / "changes" / "PILOT-TEST-001"
        manifest = json.loads((target / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["id"], "PILOT-TEST-001")
        self.assertEqual(manifest["declared_tier"], "T2")
        self.assertEqual(len(list((target / "features").glob("*.feature"))), 1)
        self.assertTrue((target / "trace.json").is_file())

    def test_refuses_to_overwrite_existing_package(self):
        scaffold(self.root, "PILOT-TEST-001", "T1", write=True)
        with self.assertRaises(FileExistsError):
            scaffold(self.root, "PILOT-TEST-001", "T1", write=True)

    def test_does_not_touch_business_files(self):
        before = sorted(p.relative_to(self.root).as_posix() for p in self.root.rglob("*") if p.is_file())
        scaffold(self.root, "PILOT-TEST-002", "T1", write=True)
        after = sorted(p.relative_to(self.root).as_posix() for p in self.root.rglob("*") if p.is_file())
        added = [p for p in after if p not in before]
        self.assertTrue(all(p.startswith("governance/changes/PILOT-TEST-002/") for p in added), added)


if __name__ == "__main__":
    unittest.main()

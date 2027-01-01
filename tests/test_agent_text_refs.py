# -*- coding: utf-8 -*-
"""Tests for the root Agent instruction script-reference check."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from check_agent_text_refs import check  # noqa: E402


class AgentTextRefsTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(); self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        (self.root / "scripts").mkdir()
        (self.root / "scripts" / "ok.py").write_text("print('ok')", encoding="utf-8")

    def test_existing_script_reference_passes(self):
        (self.root / "AGENTS.md").write_text("Run `python scripts/ok.py` before commit.\n", encoding="utf-8")
        report = check(self.root)
        self.assertEqual(report["status"], "pass")
        self.assertEqual(len(report["references"]), 1)
        self.assertEqual(report["missing"], [])

    def test_missing_script_reference_fails(self):
        (self.root / "AGENTS.md").write_text("Run `python scripts/missing.py` before commit.\n", encoding="utf-8")
        report = check(self.root)
        self.assertEqual(report["status"], "fail")
        self.assertEqual(report["missing"][0]["path"], "scripts/missing.py")


if __name__ == "__main__":
    unittest.main()

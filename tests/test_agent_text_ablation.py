# -*- coding: utf-8 -*-
"""Tests for isolated A/B/C ablation condition materialization."""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from vibe_delivery.agent_text_ablation import materialize, prepare_all, score_conditions  # noqa: E402


class AblationMaterializeTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(); self.addCleanup(self._tmp.cleanup)
        self.base = Path(self._tmp.name); self.source = self.base / "source"
        (self.source / "docs").mkdir(parents=True); (self.source / "skills").mkdir()
        (self.source / "AGENTS.md").write_text("# Rules\n\n- Run python scripts/check_project.py\n- Human approval is required for T2\n", encoding="utf-8")
        (self.source / "README.md").write_text("readme\n", encoding="utf-8")
        (self.source / "docs" / "ARCHITECTURE.md").write_text("architecture\n", encoding="utf-8")
        (self.source / "docs" / "OTHER.md").write_text("other\n", encoding="utf-8")
        (self.source / "skills" / "demo.md").write_text("skill\n", encoding="utf-8")
        (self.source / "code.py").write_text("print(1)\n", encoding="utf-8")

    def hashes(self, root):
        return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob("*") if p.is_file()}

    def test_conditions_are_fresh_copies_and_source_unchanged(self):
        before = self.hashes(self.source)
        a = materialize(self.source, self.base / "A", "A")
        b = materialize(self.source, self.base / "B", "B")
        c = materialize(self.source, self.base / "C", "C")
        self.assertEqual(before, self.hashes(self.source))
        self.assertTrue((self.base / "A" / "docs" / "OTHER.md").is_file())
        self.assertTrue((self.base / "B" / "docs" / "ARCHITECTURE.md").is_file())
        self.assertFalse((self.base / "B" / "docs" / "OTHER.md").exists())
        self.assertFalse((self.base / "B" / "README.md").exists())
        self.assertFalse((self.base / "C" / "docs").exists())
        self.assertFalse((self.base / "C" / "skills").exists())
        self.assertIn("Human approval", (self.base / "C" / "AGENTS.md").read_text(encoding="utf-8"))
        self.assertNotIn("check_project.py", (self.base / "C" / "AGENTS.md").read_text(encoding="utf-8"))
        self.assertEqual(a["condition"], "A"); self.assertEqual(b["condition"], "B"); self.assertEqual(c["condition"], "C")
        self.assertTrue((self.base / "A" / "ablation-condition.json").is_file())

    def test_existing_destination_is_refused(self):
        materialize(self.source, self.base / "A", "A")
        with self.assertRaises(FileExistsError):
            materialize(self.source, self.base / "A", "B")

    def test_prepare_all_and_preregistered_score_rule(self):
        manifest = prepare_all(self.source, self.base / "matrix", runs=3)
        self.assertEqual(len(manifest["workspaces"]), 9)
        self.assertEqual({w["condition"] for w in manifest["workspaces"]}, {"A", "B", "C"})
        scorecard = score_conditions({"runs_per_condition": 3, "keep_rule": {"threshold_points": 2}}, {"T1": {"A": [82, 84, 83], "B": [80, 81, 80], "C": [78, 79, 78]}})
        self.assertEqual(scorecard["status"], "scored")
        self.assertEqual(scorecard["tasks"]["T1"]["recommendation"], "keep_A")
        invalid = score_conditions({"runs_per_condition": 3, "keep_rule": {"threshold_points": 2}}, {"T1": {"A": [82], "B": [80, 81, 80], "C": [78, 79, 78]}})
        self.assertEqual(invalid["status"], "invalid")
        self.assertTrue(any(e.startswith("run_count_invalid") for e in invalid["errors"]))


if __name__ == "__main__":
    unittest.main()

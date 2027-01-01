# -*- coding: utf-8 -*-
"""Tests for A3 generic verification adapter."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from vibe_delivery.verification import run_adapter  # noqa: E402


class VerificationAdapterTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(); self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

    def test_command_adapter_passes_and_writes_evidence(self):
        (self.root / "check.py").write_text("import json; from pathlib import Path; Path('result.json').write_text(json.dumps({'checks': {'ok': True}})); print('healthy')\n", encoding="utf-8")
        adapter = {"id": "unit-tests", "kind": "command", "command": ["python", "check.py"], "checks": [{"type": "exit_code", "expected": 0}, {"type": "stdout_contains", "text": "healthy"}, {"type": "file_exists", "path": "result.json"}, {"type": "json_all_true", "path": "result.json", "key": "checks"}]}
        report = run_adapter(adapter, root=self.root, out_dir=self.root / "out")
        self.assertEqual(report["status"], "pass")
        self.assertTrue(all(report["checks"].values()))
        self.assertEqual(report["runtime_errors"], 0)
        self.assertTrue((self.root / "out" / "VERIFICATION.json").is_file())
        self.assertTrue((self.root / "out" / "verify.stdout.txt").is_file())

    def test_failing_command_blocks_and_records_runtime_error(self):
        adapter = {"id": "broken", "command": ["python", "-c", "import sys; print('bad'); sys.exit(3)"], "checks": [{"type": "stdout_contains", "text": "bad"}]}
        report = run_adapter(adapter, root=self.root, out_dir=self.root / "out")
        self.assertEqual(report["status"], "fail")
        self.assertEqual(report["runtime_errors"], 1)
        self.assertFalse(report["checks"]["exit_code"])

    def test_compare_regression_blocks(self):
        compare = self.root / "compare.json"; compare.write_text('{"status":"regressed"}', encoding="utf-8")
        adapter = {"id": "compare", "command": ["python", "-c", "print('ok')"], "compare_report": "compare.json"}
        report = run_adapter(adapter, root=self.root, out_dir=self.root / "out")
        self.assertEqual(report["status"], "fail")
        self.assertEqual(report["compare_status"], "regressed")
        self.assertFalse(report["checks"]["before_after_compare"])


if __name__ == "__main__":
    unittest.main()

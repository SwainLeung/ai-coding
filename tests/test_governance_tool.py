# -*- coding: utf-8 -*-
"""gate_checkpoint 工具与 5 秒输入哈希去重测试。"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.plugin_host import PluginHost  # noqa: E402

DEDUPE = ROOT / "reports" / "checkpoint-dedupe.json"


class GovernanceToolTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.state = Path(self._tmp.name) / "plugins.json"
        DEDUPE.unlink(missing_ok=True)

    def tearDown(self):
        DEDUPE.unlink(missing_ok=True)
        self._tmp.cleanup()

    def test_tool_lists_checkpoint_phase_and_dedupes(self):
        host = PluginHost(ROOT, state_path=self.state).load()
        tools = {t["name"] for t in host.list_tools()}
        self.assertIn("gate_checkpoint", tools)
        first = host.call_tool("gate_checkpoint", {"phase": "spec"})
        self.assertEqual(first["phase"], "spec")
        self.assertEqual(first["status"], "pass")
        self.assertEqual(len(first["gates"]), 6)
        self.assertFalse(first.get("deduplicated", False))
        second = host.call_tool("gate_checkpoint", {"phase": "spec"})
        self.assertTrue(second.get("deduplicated"))
        self.assertEqual(second["gates"], first["gates"])

    def test_phase_validation(self):
        host = PluginHost(ROOT, state_path=self.state).load()
        with self.assertRaises(Exception):
            host.call_tool("gate_checkpoint", {"phase": "nope"})


if __name__ == "__main__":
    unittest.main()

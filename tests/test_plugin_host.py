# -*- coding: utf-8 -*-
"""插件宿主、服务注入与工具表面测试。"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.plugin_host import PluginError, PluginHost, ToolError  # noqa: E402


class PluginHostTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.state = Path(self._tmp.name) / "plugins.json"

    def tearDown(self):
        self._tmp.cleanup()

    def test_loads_builtin_plugins_services_and_tools(self):
        host = PluginHost(ROOT, state_path=self.state).load()
        self.assertEqual(set(host.records), {"estimator", "context-index", "planner", "maintenance", "governance"})
        self.assertIn("estimate", host.services)
        self.assertIn("context", host.services)
        names = {t["name"] for t in host.list_tools()}
        self.assertEqual(
            names,
            {"estimate_change", "plan_changes", "context_search", "context_index_stats", "contextual_estimate", "refresh_context_index", "gate_checkpoint"},
        )

    def test_estimate_tool(self):
        host = PluginHost(ROOT, state_path=self.state).load()
        result = host.call_tool("estimate_change", {"tier": "T1", "files": 2, "diff_lines": 24, "scenarios": 1, "tests": 10})
        self.assertAlmostEqual(result["human_hours"]["expected"], 0.92, places=2)

    def test_context_search_tool(self):
        host = PluginHost(ROOT, state_path=self.state).load()
        hits = host.call_tool("context_search", {"query": "coupon", "limit": 10})
        self.assertTrue(any(h["path"].startswith("examples/CHG-2026-001-coupon/") for h in hits))

    def test_contextual_estimate_uses_both_services(self):
        host = PluginHost(ROOT, state_path=self.state).load()
        result = host.call_tool("contextual_estimate", {"query": "coupon", "tier": "T1"})
        self.assertIn("human_hours", result["estimate"])
        self.assertTrue(result["context"])
        self.assertTrue(any(c["path"].startswith("examples/CHG-2026-001-coupon/") for c in result["context"]))

    def test_tool_argument_validation(self):
        host = PluginHost(ROOT, state_path=self.state).load()
        with self.assertRaises(ToolError):
            host.call_tool("estimate_change", {})
        with self.assertRaises(ToolError):
            host.call_tool("estimate_change", {"tier": "T9"})
        with self.assertRaises(ToolError):
            host.call_tool("no_such_tool", {})

    def test_disable_respects_dependencies(self):
        host = PluginHost(ROOT, state_path=self.state).load()
        with self.assertRaises(PluginError):
            host.disable("estimator")
        host.disable("planner")
        host.disable("estimator")
        self.assertNotIn("estimate", host.services)
        self.assertNotIn("estimate_change", {t["name"] for t in host.list_tools()})
        host.enable("estimator")
        host.enable("planner")
        self.assertIn("estimate_change", {t["name"] for t in host.list_tools()})

    def test_plugin_enter_and_exit_lifecycle(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            plugin_dir = root / "plugins" / "demo"
            plugin_dir.mkdir(parents=True)
            (plugin_dir / "plugin.json").write_text(
                json.dumps({"id": "demo", "version": "1.0.0", "api_version": 1, "entry": "plugin.py"}),
                encoding="utf-8",
            )
            (plugin_dir / "plugin.py").write_text(
                "from pathlib import Path\n"
                "def apply(ctx):\n"
                "    Path(ctx.root / 'applied.txt').write_text('1', encoding='utf-8')\n"
                "    ctx.register_tool({'name':'demo_tool','description':'demo','parameters':{'type':'object','properties':{},'additionalProperties':False},'handler':lambda a:{'ok':True}})\n"
                "def dispose(ctx):\n"
                "    Path(ctx.root / 'disposed.txt').write_text('1', encoding='utf-8')\n",
                encoding="utf-8",
            )
            host = PluginHost(root).load()
            self.assertTrue((root / "applied.txt").is_file())
            self.assertEqual(host.call_tool("demo_tool", {}), {"ok": True})
            host.disable("demo")
            self.assertTrue((root / "disposed.txt").is_file())
            self.assertEqual(host.list_tools(), [])


if __name__ == "__main__":
    unittest.main()

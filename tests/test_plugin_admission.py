# -*- coding: utf-8 -*-
"""插件准入 lint 测试。"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from plugin_admission import lint  # noqa: E402


def _write_plugin(root: Path, plugin_id: str, tool_count: int = 1, *, source: str = "plugins", declared: int | None = None) -> None:
    directory = root / "plugins" / plugin_id
    directory.mkdir(parents=True, exist_ok=True)
    tools = [f"{plugin_id.replace('-', '_')}_tool_{i}" for i in range(tool_count)]
    manifest = {
        "id": plugin_id,
        "version": "1.0.0",
        "api_version": 1,
        "entry": "plugin.py",
        "description": "test plugin",
        "source": source,
        "provides": [],
        "requires": [],
        "tools": tools if declared is None else tools[:declared],
    }
    (directory / "plugin.json").write_text(json.dumps(manifest), encoding="utf-8")
    lines = ["def apply(ctx):"]
    for name in tools:
        lines.append(
            f"    ctx.register_tool({{'name':'{name}','description':'t','parameters':{{'type':'object','properties':{{}}}},'handler':lambda a:{{'ok':True}}}})"
        )
    (directory / "plugin.py").write_text("\n".join(lines) + "\n", encoding="utf-8")


class PluginAdmissionTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "plugins").mkdir(parents=True)
        shutil.copy(ROOT / "plugins" / "plugin-policy.json", self.root / "plugins" / "plugin-policy.json")

    def tearDown(self):
        self._tmp.cleanup()

    def test_repo_passes(self):
        report = lint(ROOT)
        self.assertTrue(report["ok"], report["errors"])
        self.assertEqual(len(report["plugins"]), 5)
        self.assertTrue(all(p["status"] == "pass" for p in report["plugins"]))

    def test_red_line_core_id_rejected(self):
        _write_plugin(self.root, "gates")
        report = lint(self.root)
        self.assertFalse(report["ok"])
        self.assertTrue(any("red-line core capability" in e for e in report["errors"]))

    def test_too_many_tools_rejected(self):
        _write_plugin(self.root, "many", tool_count=4)
        report = lint(self.root)
        self.assertFalse(report["ok"])
        self.assertTrue(any("tools > max 3" in e for e in report["errors"]))

    def test_external_unsigned_rejected(self):
        _write_plugin(self.root, "external", source="marketplace")
        report = lint(self.root)
        self.assertFalse(report["ok"])
        self.assertTrue(any("requires plugin.sig" in e for e in report["errors"]))

    def test_declared_tools_must_match_registered(self):
        _write_plugin(self.root, "mismatch", tool_count=2, declared=1)
        report = lint(self.root)
        self.assertFalse(report["ok"])
        self.assertTrue(any("declared tools" in e for e in report["errors"]))


if __name__ == "__main__":
    unittest.main()

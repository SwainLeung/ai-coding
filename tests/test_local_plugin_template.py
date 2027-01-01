# -*- coding: utf-8 -*-
"""Local CLI plugin scaffold, checker and host-boundary tests."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from local_plugin_check import check_plugin  # noqa: E402
from new_plugin import generate  # noqa: E402
from vibe_delivery.plugin_host import PluginHost  # noqa: E402


class LocalPluginTemplateTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_generate_and_check_passes(self):
        result = generate(self.root, "demo-local", "Demo Local", write=True)
        self.assertTrue(result["written"])
        plugin = self.root / "plugins" / "demo-local"
        self.assertTrue((plugin / "plugin.json").is_file())
        self.assertTrue((plugin / "spec" / "spec.md").is_file())
        self.assertTrue((plugin / "features" / "smoke.feature").is_file())
        report = check_plugin(plugin, workspace=self.root, run=True)
        self.assertTrue(report["ok"], report)
        self.assertEqual(report["kind"], "local-cli")
        self.assertEqual(report["quality_gates"]["bdd"]["run"]["returncode"], 0)
        self.assertEqual(report["quality_gates"]["tdd"]["run"]["returncode"], 0)

    def test_duplicate_and_invalid_id_rejected(self):
        generate(self.root, "demo-local", write=True)
        with self.assertRaises(FileExistsError):
            generate(self.root, "demo-local", write=True)
        with self.assertRaises(ValueError):
            generate(self.root, "Bad_ID", write=False)

    def test_missing_quality_gate_fails(self):
        generate(self.root, "demo-local", write=True)
        plugin = self.root / "plugins" / "demo-local"
        manifest_path = plugin / "plugin.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        del manifest["quality_gates"]["bdd"]
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        report = check_plugin(plugin, workspace=self.root)
        self.assertFalse(report["ok"])
        self.assertTrue(any("quality_gates missing bdd" in e for e in report["errors"]))

    def test_host_skips_local_cli_plugin(self):
        generate(self.root, "demo-local", write=True)
        host = PluginHost(self.root)
        self.assertEqual(host.discover(), {})


if __name__ == "__main__":
    unittest.main()

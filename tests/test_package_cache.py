# -*- coding: utf-8 -*-
"""窄版 A：进程内 load_context 缓存（文件哈希失效 + 深拷贝）。"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.package import load_context_cached  # noqa: E402


class PackageCacheTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        shutil.copytree(ROOT / "config", self.root / "config")
        package = self.root / "pkg"
        package.mkdir()
        manifest = {
            "schema_version": "vibe-delivery-change@1.0.0",
            "id": "PKG-001",
            "title": "cache test v1",
            "owner": "tester",
            "declared_tier": "T1",
            "files": ["src/a.py"],
            "diff_lines": 1,
            "signals": [],
        }
        (package / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        self.manifest_path = package / "manifest.json"

    def tearDown(self):
        self._tmp.cleanup()

    def test_cache_hit_is_deep_copied(self):
        first = load_context_cached(self.root, "pkg")
        first["manifest"]["title"] = "mutated"
        second = load_context_cached(self.root, "pkg")
        self.assertEqual(second["manifest"]["title"], "cache test v1")

    def test_cache_invalidates_on_file_change(self):
        first = load_context_cached(self.root, "pkg")
        self.assertEqual(first["manifest"]["title"], "cache test v1")
        manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        manifest["title"] = "cache test v2"
        self.manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        second = load_context_cached(self.root, "pkg")
        self.assertEqual(second["manifest"]["title"], "cache test v2")


if __name__ == "__main__":
    unittest.main()

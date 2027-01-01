# -*- coding: utf-8 -*-
"""Tests for the vibe-delivery host-level pipeline orchestrator."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from vibe_delivery.pipeline import PipelineError, run_pipeline, validate_pipeline  # noqa: E402

SCRIPT = '''import argparse, json, time
from pathlib import Path
p = argparse.ArgumentParser()
p.add_argument("--input")
p.add_argument("--out", required=True)
p.add_argument("--sleep", type=float, default=0)
p.add_argument("--status", default="pass")
p.add_argument("--severity", default="")
p.add_argument("--big", action="store_true")
a = p.parse_args()
time.sleep(a.sleep)
payload = {"ok": True, "status": a.status, "decision": a.status, "findings": ([{"id": "x", "severity": a.severity}] if a.severity else []), "summary": {"count": 1}, "extra": ("X" * 4000 if a.big else "")}
out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True); out.write_text(json.dumps(payload), encoding="utf-8")
print(json.dumps({"ok": True, "status": a.status, "findings": payload["findings"], "summary": payload["summary"], "extra": payload["extra"]}))
'''


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(); self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        (self.root / "input.txt").write_text("stable", encoding="utf-8")
        (self.root / "task.py").write_text(SCRIPT, encoding="utf-8")

    def pipeline(self, nodes):
        path = self.root / "pipeline.json"
        path.write_text(json.dumps({"schema_version": "vibe-delivery-pipeline@1.0.0", "id": "test", "nodes": nodes}), encoding="utf-8")
        return path

    def command_node(self, nid, *extra, outputs=None, **kw):
        node = {"id": nid, "command": [sys.executable, "task.py", "--out", f"out/{nid}.json", *extra], "outputs": outputs or [f"out/{nid}.json"]}
        node.update(kw)
        return node

    def test_sync_and_async_with_dependencies(self):
        path = self.pipeline([
            self.command_node("sync_node", "--input", "input.txt"),
            self.command_node("async_node", "--input", "input.txt", "--sleep", "0.02", mode="async"),
            self.command_node("dependent", "--input", "input.txt", depends_on=["sync_node", "async_node"]),
        ])
        report = run_pipeline(path, root=self.root, run_dir=self.root / "run", run_id="pipeline-test")
        self.assertEqual(report["status"], "passed")
        by_id = {node["id"]: node for node in report["nodes"]}
        self.assertEqual(by_id["sync_node"]["mode"], "sync")
        self.assertEqual(by_id["async_node"]["mode"], "async")
        self.assertEqual(by_id["dependent"]["status"], "passed")
        self.assertTrue((self.root / "run/run.json").is_file())
        self.assertEqual(len(by_id["sync_node"]["artifacts"]), 1)

    def test_cache_hits_for_unchanged_input(self):
        path = self.pipeline([self.command_node("cached", "--input", "input.txt", cache=True, execution={"cacheable": True})])
        first = run_pipeline(path, root=self.root, run_dir=self.root / "run1", run_id="cache1")
        second = run_pipeline(path, root=self.root, run_dir=self.root / "run2", run_id="cache2")
        self.assertFalse(first["nodes"][0]["cache_hit"])
        self.assertTrue(second["nodes"][0]["cache_hit"])
        self.assertEqual(second["nodes"][0]["status"], "cached")

    def test_write_node_requires_approval(self):
        path = self.pipeline([self.command_node("write", requires_approval=True)])
        blocked = run_pipeline(path, root=self.root, run_dir=self.root / "blocked", run_id="approval1")
        self.assertEqual(blocked["status"], "blocked")
        self.assertIn("approval_required", blocked["nodes"][0]["error"])
        approved = run_pipeline(path, root=self.root, run_dir=self.root / "approved", run_id="approval2", approve=True)
        self.assertEqual(approved["status"], "passed")

    def test_gate_blocks_and_skips_dependents(self):
        path = self.pipeline([
            self.command_node("gate", "--status", "blocked", "--severity", "high", gate={"block_on_status": ["blocked"], "block_on_severity": ["high"]}),
            self.command_node("after", depends_on=["gate"]),
        ])
        report = run_pipeline(path, root=self.root, run_dir=self.root / "gate", run_id="gate1")
        self.assertEqual(report["status"], "blocked")
        self.assertEqual(report["nodes"][0]["status"], "blocked")
        self.assertEqual(report["nodes"][1]["status"], "skipped")

    def test_summary_budget_preserves_full_log(self):
        path = self.pipeline([self.command_node("big", "--big")])
        report = run_pipeline(path, root=self.root, run_dir=self.root / "big", run_id="big1", summary_chars=100)
        node = report["nodes"][0]
        self.assertLessEqual(len(node["stdout_excerpt"]), 100)
        self.assertGreater(len((self.root / node["stdout_ref"]).read_text(encoding="utf-8")), 1000)

    def test_invalid_pipeline_rejected(self):
        pipeline = {"nodes": [{"id": "a", "plugin": "missing", "argv": []}, {"id": "a", "command": ["x"]}]}
        errors = validate_pipeline(pipeline, self.root)
        self.assertTrue(any(error.startswith("plugin_missing") for error in errors))
        self.assertIn("node_id_duplicate", errors)
        bad = self.root / "bad.json"; bad.write_text(json.dumps(pipeline), encoding="utf-8")
        with self.assertRaises(PipelineError):
            run_pipeline(bad, root=self.root)


if __name__ == "__main__":
    unittest.main()

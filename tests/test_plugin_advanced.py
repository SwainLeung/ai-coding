# -*- coding: utf-8 -*-
"""插件安全与生命周期增强测试：审批记录、签名/来源、热重载。"""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.plugin_host import ApprovalRequired, PluginError, PluginHost  # noqa: E402
from vibe_delivery.plugin_signing import public_hex, sign  # noqa: E402


def _write_plugin(root: Path, plugin_id: str, handler_body: str = "return {'ok': True}", danger: str = "read") -> Path:
    directory = root / "plugins" / plugin_id
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "plugin.json").write_text(
        json.dumps(
            {
                "id": plugin_id,
                "version": "1.0.0",
                "api_version": 1,
                "entry": "plugin.py",
                "source": "plugins",
            }
        ),
        encoding="utf-8",
    )
    (directory / "plugin.py").write_text(
        "def apply(ctx):\n"
        "    def _handler(args):\n"
        f"        {handler_body}\n"
        f"    ctx.register_tool({{'name':'{plugin_id}_tool','description':'demo','danger':'{danger}',"
        "'parameters':{'type':'object','properties':{},'additionalProperties':False},'handler':_handler})\n",
        encoding="utf-8",
    )
    return directory


class PluginSecurityTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_write_tool_records_denied_and_approved(self):
        _write_plugin(self.root, "writer", handler_body="return {'wrote': True}", danger="write")
        approvals = self.root / "approvals.jsonl"
        host = PluginHost(self.root, approvals_path=approvals).load()
        with self.assertRaises(ApprovalRequired):
            host.call_tool("writer_tool", {})
        lines = [json.loads(x) for x in approvals.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(lines[-1]["decision"], "denied")
        result = host.call_tool("writer_tool", {}, approval={"approved": True, "approver": "tester", "reason": "unit test"})
        self.assertEqual(result, {"wrote": True})
        lines = [json.loads(x) for x in approvals.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(lines[-1]["decision"], "approved")
        self.assertEqual(lines[-1]["approver"], "tester")
        self.assertEqual(len(lines[-1]["args_sha256"]), 64)

    def test_signature_and_tamper_detection(self):
        directory = _write_plugin(self.root, "signed")
        private = Ed25519PrivateKey.generate()
        trust = {"require_signature": True, "public_keys": {"signed": public_hex(private)}, "allowed_sources": ["plugins"]}
        state = self.root / "state.json"
        state.write_text(json.dumps({"enabled": ["signed"]}), encoding="utf-8")
        with self.assertRaises(PluginError):
            PluginHost(self.root, trust=trust, state_path=state).load()
        sign(directory, private)
        host = PluginHost(self.root, trust=trust, state_path=state).load()
        self.assertEqual(host.call_tool("signed_tool", {}), {"ok": True})
        (directory / "plugin.py").write_text((directory / "plugin.py").read_text(encoding="utf-8") + "\n# tamper\n", encoding="utf-8")
        with self.assertRaises(PluginError):
            PluginHost(self.root, trust=trust, state_path=state).load()

    def test_source_allowlist(self):
        _write_plugin(self.root, "external")
        manifest = json.loads((self.root / "plugins" / "external" / "plugin.json").read_text(encoding="utf-8"))
        manifest["source"] = "marketplace"
        (self.root / "plugins" / "external" / "plugin.json").write_text(json.dumps(manifest), encoding="utf-8")
        state = self.root / "state.json"
        state.write_text(json.dumps({"enabled": ["external"]}), encoding="utf-8")
        with self.assertRaises(PluginError):
            PluginHost(self.root, trust={"allowed_sources": ["plugins"]}, state_path=state).load()

    def test_hot_reload_on_change(self):
        directory = _write_plugin(self.root, "hot", handler_body="return {'v': 1}")
        host = PluginHost(self.root).load()
        self.assertEqual(host.call_tool("hot_tool", {}), {"v": 1})
        self.assertFalse(host.reload_if_changed())
        (directory / "plugin.py").write_text(
            (directory / "plugin.py").read_text(encoding="utf-8").replace("{'v': 1}", "{'v': 2}"), encoding="utf-8"
        )
        self.assertTrue(host.reload_if_changed())
        self.assertEqual(host.call_tool("hot_tool", {}), {"v": 2})
        self.assertEqual(host.watch(interval=0.01, duration=0.05), [])

    def test_write_approval_can_bind_args_hash(self):
        _write_plugin(self.root, "writer", handler_body="return {'wrote': True}", danger="write")
        approvals = self.root / "approvals.jsonl"
        host = PluginHost(self.root, approvals_path=approvals).load()
        with self.assertRaises(ApprovalRequired):
            host.call_tool("writer_tool", {}, approval={"approved": True, "approver": "tester", "reason": "unit test", "args_sha256": "wrong"})
        lines = [json.loads(x) for x in approvals.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(lines[-1]["reason"], "approval_args_hash_mismatch")
        args_hash = hashlib.sha256(json.dumps({}, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
        self.assertEqual(host.call_tool("writer_tool", {}, approval={"approved": True, "approver": "tester", "reason": "unit test", "args_sha256": args_hash}), {"wrote": True})


if __name__ == "__main__":
    unittest.main()

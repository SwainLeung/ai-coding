# -*- coding: utf-8 -*-
"""分级与门禁的确定性测试。"""

from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery import gates  # noqa: E402
from vibe_delivery.constants import load_json  # noqa: E402
from vibe_delivery.package import load_context  # noqa: E402
from vibe_delivery.tiers import compute_tier, is_downgrade  # noqa: E402


class TierTests(unittest.TestCase):
    def setUp(self):
        self.tiers = load_json("config/tiers.json")

    def test_docs_only_is_t0(self):
        manifest = {"files": ["README.md"], "diff_lines": 12, "signals": []}
        self.assertEqual(compute_tier(manifest, self.tiers)[0], "T0")

    def test_money_signal_forces_t2(self):
        manifest = {"files": ["src/a.py"], "diff_lines": 5, "signals": ["money"]}
        self.assertEqual(compute_tier(manifest, self.tiers)[0], "T2")

    def test_many_files_forces_t2(self):
        manifest = {"files": [f"src/f{i}.py" for i in range(12)], "diff_lines": 40, "signals": []}
        self.assertEqual(compute_tier(manifest, self.tiers)[0], "T2")

    def test_downgrade_detected(self):
        self.assertTrue(is_downgrade("T0", "T2"))
        self.assertFalse(is_downgrade("T2", "T1"))


class GateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ctx = load_context(ROOT)

    def ctx_copy(self):
        return copy.deepcopy(self.ctx)

    def test_spec_l1_requires_intent(self):
        ctx = self.ctx_copy()
        ctx["spec"]["intent"] = ""
        result = gates.gate_spec(ctx)
        self.assertEqual(result.status, "fail")
        self.assertIn("G-SPEC-L1", {f.gate for f in result.findings})

    def test_bdd_reports_missing_scenarios(self):
        ctx = self.ctx_copy()
        ctx["scenarios"] = []
        result = gates.gate_bdd(ctx)
        self.assertEqual(result.status, "warn")
        self.assertEqual(len(result.findings), 4)

    def test_tdd_rejects_red_after_green(self):
        ctx = self.ctx_copy()
        entry = ctx["tdd"]["entries"][0]
        entry["red"]["at"], entry["green"]["at"] = entry["green"]["at"], entry["red"]["at"]
        result = gates.gate_tdd(ctx)
        self.assertEqual(result.status, "fail")

    def test_tdd_rejects_changed_test_hash(self):
        ctx = self.ctx_copy()
        ctx["tdd"]["entries"][0]["green"]["test_sha256"] = "deadbeef"
        result = gates.gate_tdd(ctx)
        self.assertTrue(any("测试在两阶段间被修改" in f.title for f in result.findings))

    def test_oracle_detects_hash_drift(self):
        ctx = self.ctx_copy()
        ctx["truth_cfg"]["files"][0]["sha256"] = "0" * 64
        result = gates.gate_oracle(ctx)
        self.assertEqual(result.status, "fail")
        self.assertTrue(any("真值漂移" in f.title for f in result.findings))

    def test_trace_has_no_orphan_source(self):
        ctx = self.ctx_copy()
        result = gates.gate_trace(ctx)
        self.assertEqual(result.status, "pass")
        self.assertFalse(any("coupon_clock" in f.title for f in result.findings))

    def test_cost_rejects_duplicate_prevents(self):
        ctx = self.ctx_copy()
        for g in ctx["gates_cfg"]["gates"]:
            g["prevents"] = "同一句复制的通用理由"
        result = gates.gate_cost_value(ctx)
        self.assertEqual(result.status, "fail")

    def test_review_binds_manifest_hash(self):
        ctx = self.ctx_copy()
        ctx["manifest_sha256"] = "0" * 64
        result = gates.gate_review(ctx)
        self.assertEqual(result.status, "fail")


if __name__ == "__main__":
    unittest.main()

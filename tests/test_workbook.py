# -*- coding: utf-8 -*-
"""工作簿与账本的集成测试。"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery import inventory, ledger as ledger_mod, status, workbook  # noqa: E402
from vibe_delivery.constants import load_json  # noqa: E402


class WorkbookTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inv = inventory.build(ROOT)
        cls.path = workbook.build(ROOT)
        cls.wb = openpyxl.load_workbook(cls.path)

    def test_all_sheets_present(self):
        specs = load_json("config/sheets.json")["sheets"]
        self.assertEqual(len(specs), 13)
        self.assertEqual(self.wb.sheetnames, [s["id"] for s in specs])

    def test_headers_match_specs(self):
        for spec in load_json("config/sheets.json")["sheets"]:
            if not spec["columns"]:
                continue
            ws = self.wb[spec["id"]]
            actual = [ws.cell(row=3, column=i + 1).value for i in range(len(spec["columns"]))]
            self.assertEqual(actual, spec["columns"], spec["id"])

    def test_change_sheet_lists_both_pilots(self):
        ws = self.wb["04_变更包盘点"]
        ids = [ws.cell(row=r, column=1).value for r in range(4, ws.max_row + 1)]
        self.assertIn("CHG-2026-001", ids)
        self.assertIn("PILOT-AINOVEL-001", ids)
        self.assertIn("PILOT-SSOT-001", ids)
        self.assertIn("PILOT-ADS-001", ids)
        self.assertIn("PILOT-HTMLPPT-001", ids)
        self.assertIn("PILOT-ADS-002", ids)
        self.assertEqual(len(ids), 6)

    def test_gridlines_off_and_frozen(self):
        for ws in self.wb.worksheets:
            self.assertFalse(ws.sheet_view.showGridLines, ws.title)
            self.assertEqual(ws.freeze_panes, "A4", ws.title)

    def test_dropdowns_and_defined_names(self):
        self.assertIn("结果", self.wb.defined_names)
        self.assertIn("风险等级", self.wb.defined_names)
        ws = self.wb["09_问题台账"]
        self.assertGreaterEqual(len(ws.data_validations.dataValidation), 2)

    def test_issue_rows_match_ledger(self):
        ws = self.wb["09_问题台账"]
        rows = [r for r in ws.iter_rows(min_row=4, values_only=True) if r[0]]
        self.assertEqual(len(rows), len(self.inv["issues"]))

    def test_audit_ledger_is_consistent(self):
        led = ledger_mod.run_audit(ROOT)
        self.assertEqual(led["verdict"]["toolkit"], "pass")
        self.assertEqual(led["verdict"]["package"], "pass")
        self.assertEqual(led["status"], "pass")
        self.assertGreater(led["metrics"]["checks"], 500)
        self.assertEqual(led["metrics"]["issues"], led["metrics"]["adoption_gaps"])
        self.assertEqual(led["reconciliation"]["status"], "matched")
        self.assertEqual(led["workbook"]["sha256"], ledger_mod.sha256_file(self.path))

    def test_status_projection_allows_release(self):
        led = ledger_mod.run_audit(ROOT)
        doc = status.status_document(led)
        self.assertEqual(doc["status"], "pass")
        self.assertEqual(doc["stage"], "verify")
        self.assertIsNone(doc["failure"])
        self.assertIn("Ruleset", doc["next_action"])

    def test_dictionary_covers_validation_names(self):
        rows = self.inv["sheets"]["12_字典与规则"]
        groups = {r[0] for r in rows}
        for name in ("分级", "结果", "风险等级", "状态", "追踪状态", "代行"):
            self.assertIn(name, groups)
        pairs = [(r[0], r[1]) for r in rows]
        self.assertEqual(len(pairs), len(set(pairs)))


if __name__ == "__main__":
    unittest.main()

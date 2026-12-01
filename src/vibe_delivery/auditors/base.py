# -*- coding: utf-8 -*-
"""工作表审计的公共结构检查。"""

from __future__ import annotations

from dataclasses import dataclass, field

from ..models import Finding


@dataclass
class SheetView:
    ws: object
    spec: dict
    inv: dict

    @property
    def sid(self) -> str:
        return self.spec["id"]

    def rows(self) -> list[tuple]:
        values = []
        for row in self.ws.iter_rows(min_row=4, max_row=self.ws.max_row, values_only=True):
            if any(v is not None and str(v).strip() != "" for v in row):
                values.append(tuple(row))
        return values

    def cell(self, row: int, col: int):
        return self.ws.cell(row=row, column=col).value


@dataclass
class Checker:
    view: SheetView
    checks: int = 0
    findings: list[Finding] = field(default_factory=list)

    def check(
        self,
        condition: bool,
        title: str,
        detail: str = "",
        severity: str = "fail",
        risk: str = "中",
        fix: str = "",
        evidence: str = "",
    ) -> bool:
        self.checks += 1
        if not condition:
            self.findings.append(
                Finding(
                    gate="SHEET",
                    severity=severity,
                    risk=risk,
                    title=title,
                    detail=detail,
                    fix=fix or "修正工作表内容后重新生成",
                    owner=self.view.spec.get("owner", "delivery-lead"),
                    evidence=evidence or f"artifacts/*.xlsx#{self.view.sid}",
                    source="workbook",
                    sheet=self.view.sid,
                )
            )
        return condition

    def result(self) -> tuple[list[Finding], int]:
        return self.findings, self.checks


def structure(view: SheetView) -> tuple[list[Finding], int]:
    c = Checker(view)
    spec = view.spec
    expected_rows = view.inv["sheets"].get(spec["id"], [])

    c.check(
        str(view.cell(1, 1) or "").startswith(spec["id"]),
        f"{spec['id']} 标题行不符",
        f"A1={view.cell(1, 1)!r}，应以 {spec['id']} 开头",
        fix="用 build_workbook.py 重新生成，不要手工改标题",
    )
    c.check(bool(str(view.cell(2, 1) or "").strip()), f"{spec['id']} 缺少说明行", "A2 为空")
    for idx, column in enumerate(spec.get("columns", []), start=1):
        c.check(view.cell(3, idx) == column, f"{spec['id']} 表头不符：{column}", f"第 3 行第 {idx} 列为 {view.cell(3, idx)!r}")

    c.check(view.ws.freeze_panes == "A4", f"{spec['id']} 冻结窗格不是 A4", str(view.ws.freeze_panes), severity="warn", risk="低")
    c.check(view.ws.sheet_view.showGridLines is False, f"{spec['id']} 未关闭网格线", severity="warn", risk="低")
    for idx, width in enumerate(spec.get("widths", []), start=1):
        actual = view.ws.column_dimensions[chr(64 + idx)].width if idx <= 26 else None
        c.check(bool(actual), f"{spec['id']} 第 {idx} 列未设列宽", severity="warn", risk="低")

    rows = view.rows()
    c.check(len(rows) == len(expected_rows), f"{spec['id']} 数据行数不符", f"工作簿 {len(rows)} 行，应为 {len(expected_rows)} 行")
    ids = [str(r[0]) for r in rows if r and r[0] not in (None, "")]
    if spec.get("kind") == "table":
        c.check(len(ids) == len(set(ids)), f"{spec['id']} 主键重复", str([i for i in set(ids) if ids.count(i) > 1]))
    for idx, expected in enumerate(expected_rows):
        actual = rows[idx] if idx < len(rows) else ()
        same = all(
            (i < len(actual) and _same(actual[i], expected[i]))
            for i in range(len(expected))
        )
        c.check(same, f"{spec['id']} 第 {idx + 4} 行与账本不一致", f"期望 {expected}，实际 {actual}")
        c.check(bool(str(actual[0] or "").strip()) if actual else False, f"{spec['id']} 第 {idx + 4} 行主键为空")
    return c.result()


def _same(left, right) -> bool:
    if left is None or right is None:
        return left == right
    try:
        return float(left) == float(right)
    except (TypeError, ValueError):
        return str(left) == str(right)

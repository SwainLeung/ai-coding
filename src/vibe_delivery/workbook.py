# -*- coding: utf-8 -*-
"""生成 13 张工作表的交付盘点工作簿（样式对齐 AI SEO 工作簿规范）。"""

from __future__ import annotations

import math
from pathlib import Path

import openpyxl
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table, TableStyleInfo

from . import inventory
from .constants import ROOT

TITLE_FONT = Font(name="微软雅黑", size=15, bold=True, color="FFFFFF")
SUB_FONT = Font(name="微软雅黑", size=9, color="595959")
HEADER_FONT = Font(name="微软雅黑", size=9, bold=True, color="FFFFFF")
BODY_FONT = Font(name="微软雅黑", size=9, color="262626")
BOLD_FONT = Font(name="微软雅黑", size=9, bold=True, color="262626")
THIN = Side(style="thin", color="D9D9D9")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
HEADER_FILL = PatternFill("solid", fgColor="2F5597")
SUB_FILL = PatternFill("solid", fgColor="D9E2F3")
TITLE_ALIGN = Alignment(horizontal="left", vertical="center", indent=1)
WRAP_TOP = Alignment(horizontal="left", vertical="top", wrap_text=True)
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)

STATUS_STYLES = {
    "失败": ("FFC7CE", "9C0006"),
    "警告": ("FFEB9C", "9C6500"),
    "通过": ("C6EFCE", "006100"),
    "跳过": ("E7E6E6", "595959"),
    "阻断": ("FFC7CE", "9C0006"),
    "有条件": ("FFEB9C", "9C6500"),
    "可发布": ("C6EFCE", "006100"),
    "存活": ("FFC7CE", "9C0006"),
    "杀死": ("C6EFCE", "006100"),
    "错误": ("FFC7CE", "9C0006"),
    "高": ("FFC7CE", "9C0006"),
    "中": ("FFEB9C", "9C6500"),
    "低": ("C6EFCE", "006100"),
    "待整改": ("FFC7CE", "9C0006"),
    "整改中": ("FFEB9C", "9C6500"),
    "计划中": ("DDEBF7", "1F3864"),
    "已关闭": ("C6EFCE", "006100"),
    "未追踪": ("FFEB9C", "9C6500"),
    "已追踪": ("C6EFCE", "006100"),
}

DV_MAP = {
    ("02_门禁矩阵", "J"): "结果",
    ("03_分级规则", "A"): "分级",
    ("05_追踪链", "F"): "追踪状态",
    ("09_问题台账", "E"): "风险等级",
    ("09_问题台账", "I"): "状态",
    ("10_角色与权限", "F"): "代行",
}

CF_COLS = {
    "02_门禁矩阵": ["J"],
    "04_变更包盘点": ["E"],
    "05_追踪链": ["F"],
    "06_真值Oracle与变异": ["F"],
    "07_成本与风险": ["F"],
    "09_问题台账": ["E", "I"],
}


def _add_defined_names(wb, inv: dict) -> None:
    rows = inv["sheets"].get("12_字典与规则", [])
    sheet = "12_字典与规则"
    groups: dict[str, list[int]] = {}
    for offset, row in enumerate(rows):
        groups.setdefault(row[0], []).append(offset + 4)
    for group, row_numbers in groups.items():
        ref = f"'{sheet}'!$B${min(row_numbers)}:$B${max(row_numbers)}"
        name = group if group != "风险等级" else "风险等级"
        try:
            wb.defined_names[name] = DefinedName(name, attr_text=ref)
        except (AttributeError, TypeError, ValueError):
            pass


def _style_title(ws, spec: dict, subtitle: str) -> None:
    color = spec.get("tab", "1F3864")
    last_col = max(1, len(spec.get("columns", [])) or 5)
    last = get_column_letter(last_col)
    ws.merge_cells(f"A1:{last}1")
    cell = ws["A1"]
    cell.value = spec["id"]
    cell.font = Font(name="微软雅黑", size=15, bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor=color)
    cell.alignment = TITLE_ALIGN
    ws.row_dimensions[1].height = 38

    ws.merge_cells(f"A2:{last}2")
    sub = ws["A2"]
    sub.value = subtitle
    sub.font = SUB_FONT
    sub.fill = SUB_FILL
    sub.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
    ws.row_dimensions[2].height = 34


def _style_header(ws, spec: dict) -> None:
    columns = spec.get("columns", [])
    for idx, name in enumerate(columns, start=1):
        cell = ws.cell(row=3, column=idx, value=name)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = CENTER
        cell.border = BORDER
    ws.row_dimensions[3].height = 34


def _display_width(text: str) -> int:
    return sum(2 if ord(ch) > 127 else 1 for ch in str(text))


CENTER_COLS = {"风险", "风险等级", "状态", "阻断", "成本(s)", "人工批准", "场景数", "任务数", "变异分数", "截止", "本次结果", "结果"}


def _style_rows(ws, spec: dict, rows: list[list], start_row: int = 4) -> int:
    columns = spec.get("columns", [])
    widths = spec.get("widths", [])
    for idx, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = width
    for r, values in enumerate(rows, start=start_row):
        for c, value in enumerate(values, start=1):
            cell = ws.cell(row=r, column=c, value=value)
            cell.font = BODY_FONT
            header = columns[c - 1] if c - 1 < len(columns) else ""
            label = str(value)
            if header in CENTER_COLS and label in STATUS_STYLES:
                cell.fill = PatternFill("solid", fgColor=STATUS_STYLES[label][0])
                cell.font = Font(name="微软雅黑", size=9, bold=True, color=STATUS_STYLES[label][1])
            if header in CENTER_COLS:
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            else:
                cell.alignment = WRAP_TOP
            cell.border = BORDER
        lines = 1
        for c, value in enumerate(values):
            width = widths[c] if c < len(widths) else 20
            lines = max(lines, math.ceil(_display_width(value) / max(8, width * 1.05)))
        ws.row_dimensions[r].height = min(110, max(26, 14.5 * lines + 6))
    return start_row + len(rows) - 1


def _add_table(ws, spec: dict, last_row: int) -> None:
    if last_row < 4 or not spec.get("columns"):
        return
    last_col = get_column_letter(len(spec["columns"]))
    table = Table(displayName=f"T_{spec['id'].replace('-', '_')}", ref=f"A3:{last_col}{last_row}")
    table.tableStyleInfo = TableStyleInfo(
        name="TableStyleLight9", showRowStripes=False, showColumnStripes=False
    )
    try:
        ws.add_table(table)
    except ValueError:
        pass


def _add_validation(ws, spec: dict, last_row: int) -> None:
    for (sheet_id, col), name in DV_MAP.items():
        if sheet_id != spec["id"] or last_row < 4:
            continue
        dv = DataValidation(type="list", formula1=f"={name}", allow_blank=True, showDropDown=False)
        dv.error = f"请从「{name}」字典页选择取值"
        dv.errorTitle = "取值不在字典中"
        ws.add_data_validation(dv)
        dv.add(f"{col}4:{col}{max(4, last_row)}")


def _add_conditional_formatting(ws, spec: dict, last_row: int) -> None:
    cols = CF_COLS.get(spec["id"], [])
    if not cols or last_row < 4:
        return
    for col in cols:
        rng = f"{col}4:{col}{max(4, last_row)}"
        for label, (fill, font) in STATUS_STYLES.items():
            ws.conditional_formatting.add(
                rng,
                CellIsRule(
                    operator="equal",
                    formula=[f'"{label}"'],
                    fill=PatternFill(
                        start_color=fill, end_color=fill, bgColor=fill, fill_type="solid"
                    ),
                    font=Font(color=font, name="微软雅黑", size=9),
                ),
            )


def _build_overview(wb, spec: dict, inv: dict) -> None:
    ws = wb.create_sheet(spec["id"])
    ws.sheet_properties.tabColor = spec["tab"]
    ws.sheet_view.showGridLines = False
    ws.sheet_view.zoomScale = 90
    widths = spec.get("widths", [16, 26, 16, 16, 16, 16])
    for idx, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = width

    overview = inv["overview"]
    ws.merge_cells("A1:F1")
    ws["A1"] = overview["title"]
    ws["A1"].font = Font(name="微软雅黑", size=16, bold=True, color="FFFFFF")
    ws["A1"].fill = PatternFill("solid", fgColor=spec["tab"])
    ws["A1"].alignment = TITLE_ALIGN
    ws.row_dimensions[1].height = 42

    ws.merge_cells("A2:F2")
    ws["A2"] = overview["subtitle"]
    ws["A2"].font = SUB_FONT
    ws["A2"].fill = SUB_FILL
    ws["A2"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
    ws.row_dimensions[2].height = 34

    ws.merge_cells("A4:F4")
    ws["A4"] = overview["verdict"]
    ws["A4"].font = Font(name="微软雅黑", size=11, bold=True, color="9C0006")
    ws["A4"].fill = PatternFill("solid", fgColor="FCE4D6")
    ws["A4"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
    ws.row_dimensions[4].height = 46

    for idx, (value, label, sub) in enumerate(overview["kpis"]):
        block = idx // 3
        pos = idx % 3
        col = 1 + pos * 2
        value_row = 6 + block * 4
        label_row = value_row + 1
        sub_row = value_row + 2
        left, right = get_column_letter(col), get_column_letter(col + 1)
        ws.merge_cells(f"{left}{value_row}:{right}{value_row}")
        ws.merge_cells(f"{left}{label_row}:{right}{label_row}")
        ws.merge_cells(f"{left}{sub_row}:{right}{sub_row}")
        cell = ws.cell(row=value_row, column=col, value=value)
        cell.font = Font(name="微软雅黑", size=24, bold=True, color="1F3864")
        cell.alignment = Alignment(horizontal="center", vertical="center")
        lab = ws.cell(row=label_row, column=col, value=label)
        lab.font = BOLD_FONT
        lab.alignment = Alignment(horizontal="center", vertical="center")
        s = ws.cell(row=sub_row, column=col, value=sub)
        s.font = Font(name="微软雅黑", size=8.5, color="595959")
        s.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws.row_dimensions[value_row].height = 34
        ws.row_dimensions[label_row].height = 18
        ws.row_dimensions[sub_row].height = 26

    ws.merge_cells("A14:F14")
    ws["A14"] = "一页结论"
    ws["A14"].font = Font(name="微软雅黑", size=10, bold=True, color="FFFFFF")
    ws["A14"].fill = PatternFill("solid", fgColor="1F3864")
    ws["A14"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[14].height = 26

    row = 15
    for label, text in overview["conclusions"]:
        a = ws.cell(row=row, column=1, value=label)
        a.font = BOLD_FONT
        a.alignment = Alignment(horizontal="center", vertical="center")
        ws.merge_cells(start_row=row, start_column=2, end_row=row, end_column=6)
        b = ws.cell(row=row, column=2, value=text)
        b.font = BODY_FONT
        b.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
        ws.row_dimensions[row].height = 38
        row += 1

    ws.merge_cells(f"A{row + 1}:F{row + 1}")
    head = ws.cell(row=row + 1, column=1, value="下一步")
    head.font = Font(name="微软雅黑", size=10, bold=True, color="FFFFFF")
    head.fill = PatternFill("solid", fgColor="1F3864")
    head.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[row + 1].height = 26

    ws.merge_cells(start_row=row + 2, start_column=1, end_row=row + 2, end_column=6)
    nxt = ws.cell(row=row + 2, column=1, value=overview["next"])
    nxt.font = BODY_FONT
    nxt.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
    ws.row_dimensions[row + 2].height = 40

    ws.merge_cells(start_row=row + 4, start_column=1, end_row=row + 4, end_column=6)
    proof = ws.cell(
        row=row + 4,
        column=1,
        value="证据入口：reports/audit/latest.json ｜ reports/audit/<run-id>/ledger.md ｜ reports/reconciliation.json ｜ STATUS.json",
    )
    proof.font = Font(name="微软雅黑", size=8.5, color="595959", italic=True)
    proof.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
    ws.row_dimensions[row + 4].height = 26

    ws.print_area = f"A1:F{row + 4}"
    ws.freeze_panes = "A4"
    ws.page_setup.fitToHeight = 1
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1
    ws.page_margins.left = 0.3
    ws.page_margins.right = 0.3
    ws.page_margins.top = 0.35
    ws.page_margins.bottom = 0.35
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = "1:2"


def build(root: Path = ROOT, out: str | Path | None = None) -> Path:
    inv = inventory.build(root)
    specs = inv["sheet_specs"]
    path = Path(out) if out else root / "artifacts" / "VIBE_DELIVERY_方法栈门禁盘点.xlsx"
    path.parent.mkdir(parents=True, exist_ok=True)

    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    for spec in specs:
        if spec["id"] == "00_总览":
            _build_overview(wb, spec, inv)
            continue
        ws = wb.create_sheet(spec["id"])
        ws.sheet_properties.tabColor = spec["tab"]
        ws.sheet_view.showGridLines = False
        ws.sheet_view.zoomScale = 90
        rows = inv["sheets"].get(spec["id"], [])
        subtitle = spec.get("purpose", "")
        if spec["id"] == "09_问题台账":
            subtitle = f"{len(rows)} 条未关闭项（门禁 + 采纳）；关闭必须有可解析证据"
        _style_title(ws, spec, subtitle)
        _style_header(ws, spec)
        last_row = _style_rows(ws, spec, rows)
        if spec["kind"] == "table":
            _add_table(ws, spec, last_row)
            _add_validation(ws, spec, last_row)
            _add_conditional_formatting(ws, spec, last_row)
            ws.freeze_panes = "A4"
            ws.auto_filter.ref = f"A3:{get_column_letter(len(spec['columns']))}{last_row}"
            ws.print_title_rows = "1:3"
            ws.page_setup.orientation = "landscape"
            ws.page_setup.fitToWidth = 1
            ws.page_setup.fitToHeight = 0
            ws.sheet_properties.pageSetUpPr.fitToPage = True
            ws.print_area = f"A1:{get_column_letter(len(spec['columns']))}{last_row}"
        else:
            ws.freeze_panes = "A4"
            ws.print_title_rows = "1:2"
            ws.page_setup.orientation = "landscape"
            ws.page_setup.fitToWidth = 1
            ws.sheet_properties.pageSetUpPr.fitToPage = True

    _add_defined_names(wb, inv)
    wb.properties.title = "VibeDelivery 分层方法论门禁与交付盘点"
    wb.properties.creator = "vibe-delivery-maintainer"
    wb.properties.subject = "SDD/DDD/BDD/TDD 分层门禁与真值隔离"
    wb.save(path)
    return path

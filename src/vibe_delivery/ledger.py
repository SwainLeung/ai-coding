# -*- coding: utf-8 -*-
"""汇总账目：包门禁 + 工作表审计 + 跨表对账。"""

from __future__ import annotations

import json
import shutil
import uuid
from datetime import datetime, timezone
from pathlib import Path

import openpyxl

from . import inventory
from .auditors import MODULES
from .auditors import base as sheet_base
from .constants import ROOT, load_json, sha256_file
from .models import worst_status


def _iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _finding_dict(item) -> dict:
    if isinstance(item, dict):
        data = dict(item)
    else:
        data = item.as_dict()
    data.setdefault("source", "gate")
    data.setdefault("sheet", "")
    return data


def run_audit(root: Path = ROOT) -> dict:
    inv = inventory.build(root)
    project = load_json(root / "config" / "project.json")
    workbook_path = root / project["workbook"]
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:6]
    findings: list[dict] = []
    sheet_results: list[dict] = []
    checks = 0

    if not workbook_path.is_file():
        findings.append(
            {
                "gate": "SHEET",
                "severity": "fail",
                "risk": "高",
                "title": "工作簿缺失",
                "detail": f"未找到 {project['workbook']}",
                "fix": "先运行 python -m vibe_delivery build",
                "owner": "delivery-lead",
                "evidence": project["workbook"],
                "source": "workbook",
                "sheet": "00_总览",
            }
        )
        wb = None
    else:
        wb = openpyxl.load_workbook(workbook_path)

    for spec in inv["sheet_specs"]:
        sid = spec["id"]
        if wb is None or sid not in wb.sheetnames:
            findings.append(
                {
                    "gate": "SHEET",
                    "severity": "fail",
                    "risk": "高",
                    "title": f"缺少工作表 {sid}",
                    "detail": "工作簿结构与 sheets.json 不一致",
                    "fix": "重新生成工作簿",
                    "owner": spec.get("owner", "delivery-lead"),
                    "evidence": project["workbook"],
                    "source": "workbook",
                    "sheet": sid,
                }
            )
            continue
        view = sheet_base.SheetView(wb[sid], spec, inv)
        if spec["kind"] in ("table", "dictionary"):
            base_findings, base_checks = sheet_base.structure(view)
        else:
            c = sheet_base.Checker(view)
            c.check("总览" in str(view.cell(1, 1) or ""), f"{sid} 标题行不符")
            c.check(bool(str(view.cell(2, 1) or "").strip()), f"{sid} 缺少说明行")
            base_findings, base_checks = c.result()
        module = MODULES[spec["auditor"]]
        dom_findings, dom_checks = module.audit(view, inv)
        all_findings = [_finding_dict(f) for f in base_findings + dom_findings]
        findings.extend(all_findings)
        checks += base_checks + dom_checks
        sheet_results.append(
            {
                "sheet": sid,
                "owner": spec.get("owner"),
                "checks": base_checks + dom_checks,
                "fail": sum(1 for f in all_findings if f["severity"] == "fail"),
                "warn": sum(1 for f in all_findings if f["severity"] == "warn"),
                "findings": [f["title"] for f in all_findings],
            }
        )

    package_findings = [_finding_dict(f) for f in inv["findings"]]
    findings = package_findings + findings
    workbook_fail = sum(1 for f in findings if f["source"] == "workbook" and f["severity"] == "fail")
    workbook_warn = sum(1 for f in findings if f["source"] == "workbook" and f["severity"] == "warn")
    toolkit_status = "fail" if workbook_fail else ("warn" if workbook_warn else "pass")
    package_status = inv["package"]["status"]
    overall = worst_status([toolkit_status, package_status])

    metrics = dict(inv["metrics"])
    metrics.update(
        {
            "checks": checks,
            "check_fail": workbook_fail,
            "check_warn": workbook_warn,
            "workbook_findings": workbook_fail + workbook_warn,
            "package_status": package_status,
            "toolkit_status": toolkit_status,
            "pass_rate": round(sum(1 for g in inv["gates"] if g["status"] == "pass") / max(1, len(inv["gates"])), 3),
            "structure_pass_rate": round((checks - workbook_fail) / checks, 3) if checks else 0.0,
            "gate_pass_rate": round(sum(1 for g in inv["gates"] if g["status"] == "pass") / max(1, len(inv["gates"])), 3),
        }
    )

    ledger = {
        "schema_version": "vibe-delivery-ledger@1.0.0",
        "project_id": "vibe-delivery",
        "run_id": run_id,
        "generated_at": _iso(),
        "status": overall,
        "verdict": {"overall": overall, "toolkit": toolkit_status, "package": package_status, "change_id": inv["package"]["change_id"]},
        "metrics": metrics,
        "gates": inv["gates"],
        "findings": findings,
        "sheet_results": sheet_results,
        "package": inv["package"],
        "workbook": {
            "path": project["workbook"],
            "sha256": sha256_file(workbook_path) if workbook_path.is_file() else None,
            "sheets": len(inv["sheet_specs"]),
        },
        "reconciliation": {
            "status": "matched" if workbook_fail == 0 else "drift",
            "workbook_sha256": sha256_file(workbook_path) if workbook_path.is_file() else None,
            "checked_at": _iso(),
            "evidence_ref": "reports/reconciliation.json",
        },
    }
    return ledger


def _md(ledger: dict) -> str:
    m = ledger["metrics"]
    lines = [
        "# VibeDelivery 审计账本",
        "",
        f"- run_id：`{ledger['run_id']}`",
        f"- 生成时间：{ledger['generated_at']}",
        f"- 总状态：**{ledger['status'].upper()}**（工具链 {ledger['verdict']['toolkit']} / 变更包 {ledger['verdict']['package']}）",
        f"- 工作表：{m['sheets']}；检查：{m['checks']}；结构失败：{m['check_fail']}；结构警告：{m['check_warn']}",
        f"- 门禁：通过 {m['gate_pass']} / 警告 {m['gate_warn']} / 失败 {m['gate_fail']}",
        f"- 变异分数：{m['mutation_score']}（{m['mutation_killed']}/{m['mutation_total']}）",
        f"- 未关闭问题：{m['issues']}（门禁 {m['gate_issues']} + 采纳 {m['adoption_gaps']}）",
        "",
        "## 门禁结果",
        "",
        "| 门禁 | 层 | 状态 | 成本(s) | 说明 |",
        "|---|---|---|---|---|",
    ]
    for g in ledger["gates"]:
        lines.append(f"| {g['gate_id']} | {g['layer']} | {g['status']} | {g['cost_seconds']} | {g['detail'][:80]} |")
    lines += ["", "## 发现", "", "| ID | 来源 | 门禁 | 严重度 | 风险 | 标题 | 负责人 |", "|---|---|---|---|---|---|---|"]
    for idx, f in enumerate(ledger["findings"], start=1):
        lines.append(
            f"| F-{idx:03d} | {f['source']} | {f['gate']} | {f['severity']} | {f['risk']} | {f['title']} | {f['owner']} |"
        )
    lines += [
        "",
        "## 工作表",
        "",
        "| Sheet | 检查 | 失败 | 警告 |",
        "|---|---|---|---|",
    ]
    for s in ledger["sheet_results"]:
        lines.append(f"| {s['sheet']} | {s['checks']} | {s['fail']} | {s['warn']} |")
    lines += ["", f"工作簿 sha256：`{ledger['workbook']['sha256']}`", ""]
    return "\n".join(lines)


def write_ledger(root: Path, ledger: dict) -> Path:
    run_dir = root / "reports" / "audit" / ledger["run_id"]
    run_dir.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(ledger, ensure_ascii=False, indent=2, default=str) + "\n"
    (run_dir / "ledger.json").write_text(payload, encoding="utf-8")
    (run_dir / "ledger.md").write_text(_md(ledger), encoding="utf-8")
    latest = root / "reports" / "audit" / "latest.json"
    latest.write_text(payload, encoding="utf-8")
    shutil.copy2(run_dir / "ledger.md", root / "reports" / "audit" / "latest.md")
    recon = {
        "schema_version": "vibe-delivery-reconciliation@1.0.0",
        "generated_at": ledger["generated_at"],
        "run_id": ledger["run_id"],
        "status": ledger["reconciliation"]["status"],
        "workbook_sha256": ledger["workbook"]["sha256"],
        "ledger_ref": f"reports/audit/{ledger['run_id']}/ledger.json",
        "checked_at": ledger["reconciliation"]["checked_at"],
    }
    (root / "reports" / "reconciliation.json").write_text(
        json.dumps(recon, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return run_dir / "ledger.json"

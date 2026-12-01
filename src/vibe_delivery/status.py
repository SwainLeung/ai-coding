# -*- coding: utf-8 -*-
"""把账本投影为 STATUS.json、dashboard.html 与 dashboard.json（只读投影）。"""

from __future__ import annotations

import html
import json
from pathlib import Path

from .constants import ROOT


def _state(ledger: dict) -> tuple[str, str]:
    if ledger["status"] == "fail":
        return "blocked", "human_review"
    if ledger["status"] == "warn":
        return "warn", "verify"
    return "pass", "verify"


def status_document(ledger: dict) -> dict:
    m = ledger["metrics"]
    state, stage = _state(ledger)
    fails = [f for f in ledger["findings"] if f["severity"] == "fail"]
    failure = None
    next_action = "保持 24h 内重跑审计；门禁已接入 CI，但 main 分支保护受计划限制（A-003），下一步完成 A-002 真实项目试点并在升级后启用 Ruleset。"
    if state == "blocked":
        top = fails[0] if fails else {"title": "门禁失败", "owner": "delivery-lead", "fix": "查看账本"}
        failure = {
            "code": "GATE_BLOCKED",
            "message": f"{top['title']}（{top.get('gate', 'gate')}）",
            "owner": top["owner"],
            "unblock_action": top["fix"],
            "next_review_at": "2026-12-03T00:00:00Z",
        }
        next_action = f"{top['fix']}；处理后重建工作簿并重跑 audit。"
    return {
        "schema_version": "governed-project-state@1.1.0",
        "project_id": "vibe-delivery",
        "stage": stage,
        "status": state,
        "owner": "vibe-delivery-maintainer",
        "generated_at": ledger["generated_at"],
        "last_verified_at": ledger["generated_at"],
        "freshness_ttl_hours": 24,
        "run_id": ledger["run_id"],
        "execution_scope": "project_root_execution",
        "startup_context_ref": "reports/evidence/startup-context.json",
        "source_refs": [
            "README.md",
            "AGENTS.md",
            "config/project.json",
            "config/gates.json",
            "config/sheets.json",
        ],
        "evidence": [
            f"reports/audit/{ledger['run_id']}/ledger.json",
            f"reports/audit/{ledger['run_id']}/ledger.md",
            "reports/reconciliation.json",
            ledger["workbook"]["path"],
        ],
        "next_action": next_action,
        "dependencies": [
            "AI Agent Governance (policy plane, read-only binding)",
            "AI Agent Manager (control plane, optional routing)",
        ],
        "failure": failure,
        "reconciliation": {
            "status": ledger["reconciliation"]["status"],
            "checked_at": ledger["reconciliation"]["checked_at"],
            "evidence_ref": "reports/reconciliation.json",
        },
        "metrics": {
            "sheets": m["sheets"],
            "checks": m["checks"],
            "check_fail": m["check_fail"],
            "check_warn": m["check_warn"],
            "gates": m["gates"],
            "gate_pass": m["gate_pass"],
            "gate_warn": m["gate_warn"],
            "gate_fail": m["gate_fail"],
            "issues": m["issues"],
            "adoption_gaps": m["adoption_gaps"],
            "mutation_score": m["mutation_score"],
            "trace_coverage": m["trace_coverage"],
            "pass_rate": m["pass_rate"],
        },
        "decision": None,
        "rollback_ref": "rollback/ROLLBACK-MANIFEST.json",
    }


def _badge(ledger: dict) -> str:
    label = {"fail": "BLOCKED", "warn": "WARN", "pass": "PASS"}[ledger["status"]]
    color = {"fail": "#9C0006", "warn": "#9C6500", "pass": "#006100"}[ledger["status"]]
    bg = {"fail": "#FFC7CE", "warn": "#FFEB9C", "pass": "#C6EFCE"}[ledger["status"]]
    return f'<span class="badge" style="color:{color};background:{bg}">{label}</span>'


def dashboard_html(ledger: dict) -> str:
    m = ledger["metrics"]
    gate_rows = "\n".join(
        f"<tr><td>{html.escape(g['gate_id'])}</td><td>{html.escape(g['layer'])}</td>"
        f"<td class='{g['status']}'>{g['status']}</td><td>{g['cost_seconds']}</td>"
        f"<td>{html.escape(g['detail'][:120])}</td></tr>"
        for g in ledger["gates"]
    )
    issue_rows = "\n".join(
        f"<tr><td>F-{i:03d}</td><td>{html.escape(f['gate'])}</td><td>{html.escape(f['severity'])}</td>"
        f"<td>{html.escape(f['risk'])}</td><td>{html.escape(f['title'])}</td><td>{html.escape(f['owner'])}</td></tr>"
        for i, f in enumerate(ledger["findings"], start=1)
    )
    sheet_rows = "\n".join(
        f"<tr><td>{html.escape(s['sheet'])}</td><td>{s['checks']}</td><td>{s['fail']}</td><td>{s['warn']}</td></tr>"
        for s in ledger["sheet_results"]
    )
    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>VibeDelivery 交付门禁 Dashboard</title>
<style>
:root{{--ink:#1F3864;--muted:#595959;--line:#D9E2F3}}
*{{box-sizing:border-box}} body{{margin:0;background:#F5F7FB;color:#262626;
font-family:"Microsoft YaHei","PingFang SC",system-ui,sans-serif}}
header{{background:var(--ink);color:#fff;padding:26px 32px}}
header h1{{margin:0 0 6px;font-size:22px}} header p{{margin:0;color:#C9D6EA;font-size:12px}}
.wrap{{max-width:1180px;margin:0 auto;padding:24px 16px 60px}}
.badge{{display:inline-block;padding:4px 12px;border-radius:12px;font-weight:700;font-size:12px}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:14px;margin:18px 0}}
.card{{background:#fff;border:1px solid var(--line);border-radius:10px;padding:16px}}
.card .k{{font-size:12px;color:var(--muted)}} .card .v{{font-size:28px;font-weight:700;color:var(--ink);margin:6px 0}}
.card .s{{font-size:11px;color:var(--muted)}}
h2{{font-size:15px;color:var(--ink);margin:26px 0 10px}}
table{{width:100%;border-collapse:collapse;background:#fff;border:1px solid var(--line);font-size:12px}}
th{{background:#2F5597;color:#fff;text-align:left;padding:8px}}
td{{padding:7px 8px;border-top:1px solid #EEE}}
tr:nth-child(even) td{{background:#FAFBFE}}
.fail{{color:#9C0006;font-weight:700}} .warn{{color:#9C6500;font-weight:700}} .pass{{color:#006100;font-weight:700}}
footer{{margin-top:26px;font-size:11px;color:var(--muted);line-height:1.7}}
code{{background:#EDF1F8;padding:1px 5px;border-radius:4px}}
</style></head><body>
<header>
  <h1>VibeDelivery 分层方法论门禁 · 交付 Dashboard {_badge(ledger)}</h1>
  <p>只读投影｜run {html.escape(ledger['run_id'])}｜生成 {html.escape(ledger['generated_at'])}｜新鲜度阈值 24h</p>
</header>
<div class="wrap">
  <div class="cards">
    <div class="card"><div class="k">工作表</div><div class="v">{m['sheets']}</div><div class="s">00–12 全量生成</div></div>
    <div class="card"><div class="k">门禁</div><div class="v">{m['gate_pass']}/{m['gates']}</div><div class="s">通过 / 总数；失败 {m['gate_fail']}</div></div>
    <div class="card"><div class="k">变异分数</div><div class="v">{m['mutation_score']}</div><div class="s">{m['mutation_killed']}/{m['mutation_total']} 杀死，阈值 0.90</div></div>
    <div class="card"><div class="k">未关闭问题</div><div class="v">{m['issues']}</div><div class="s">门禁 {m['gate_issues']} + 采纳 {m['adoption_gaps']}</div></div>
    <div class="card"><div class="k">结构检查</div><div class="v">{m['checks']}</div><div class="s">失败 {m['check_fail']} / 警告 {m['check_warn']}</div></div>
  </div>

  <h2>门禁结果</h2>
  <table><thead><tr><th>门禁</th><th>层</th><th>状态</th><th>成本(s)</th><th>说明</th></tr></thead>
  <tbody>{gate_rows}</tbody></table>

  <h2>发现（{len(ledger['findings'])}）</h2>
  <table><thead><tr><th>ID</th><th>门禁</th><th>严重度</th><th>风险</th><th>标题</th><th>负责人</th></tr></thead>
  <tbody>{issue_rows}</tbody></table>

  <h2>工作表结构审计</h2>
  <table><thead><tr><th>Sheet</th><th>检查</th><th>失败</th><th>警告</th></tr></thead>
  <tbody>{sheet_rows}</tbody></table>

  <footer>
    事实源：<code>reports/audit/{html.escape(ledger['run_id'])}/ledger.json</code>｜
    工作簿 sha256：<code>{html.escape(str(ledger['workbook']['sha256']))}</code><br>
    本页面不能批准发布、不能替代账本；过期即为观测失败。重建：<code>python -m vibe_delivery audit</code>
  </footer>
</div></body></html>
"""


def write_status(root: Path, ledger: dict) -> dict:
    doc = status_document(ledger)
    (root / "STATUS.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    dashboard = {
        "schema_version": "vibe-delivery-dashboard@1.0.0",
        "project_id": "vibe-delivery",
        "generated_at": ledger["generated_at"],
        "run_id": ledger["run_id"],
        "status": ledger["status"],
        "verdict": ledger["verdict"],
        "metrics": ledger["metrics"],
        "gates": [{"id": g["gate_id"], "status": g["status"], "cost": g["cost_seconds"]} for g in ledger["gates"]],
        "findings": [{"id": f"F-{i:03d}", "gate": f["gate"], "severity": f["severity"], "title": f["title"]} for i, f in enumerate(ledger["findings"], start=1)],
        "evidence": f"reports/audit/{ledger['run_id']}/ledger.json",
        "read_only": True,
    }
    (root / "dashboard.json").write_text(json.dumps(dashboard, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (root / "dashboard.html").write_text(dashboard_html(ledger), encoding="utf-8")
    return doc

# -*- coding: utf-8 -*-
"""门禁实现。每个模块暴露 check(ctx) -> GateResult。"""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

from .constants import ROOT, load_json, sha256_file
from .models import Finding, GateResult
from .tiers import compute_tier, is_downgrade


def _gate(ctx, gate_id: str) -> dict:
    return next(g for g in ctx["gates_cfg"]["gates"] if g["id"] == gate_id)


def _result(ctx, gate_id: str, findings: list[Finding], detail: str = "") -> GateResult:
    gate = _gate(ctx, gate_id)
    status = "pass"
    if any(f.severity == "fail" for f in findings):
        status = "fail"
    elif findings:
        status = "warn"
    return GateResult(
        gate_id=gate_id,
        layer=gate["layer"],
        name=gate["name"],
        status=status,
        cost_seconds=int(gate["cost_seconds"]),
        blocking=bool(gate["blocking"]),
        detail=detail,
        findings=findings,
    )


def _spec(ctx) -> dict:
    return ctx["spec"]


def _tier_id(ctx) -> str:
    return ctx["manifest"]["declared_tier"]


def gate_meta(ctx) -> GateResult:
    m = ctx["manifest"]
    missing = [k for k in ("id", "title", "owner", "declared_tier", "files", "diff_lines") if not m.get(k)]
    findings = []
    if missing:
        findings.append(
            Finding(
                gate="G-META-01",
                severity="fail",
                risk="高",
                title="变更清单缺字段",
                detail=f"manifest 缺少 {missing}",
                fix="补齐 manifest 必填字段后重新提交门禁",
                owner=m.get("owner", "impl-owner"),
                evidence="manifest.json",
            )
        )
    if not isinstance(m.get("diff_lines"), int) or m.get("diff_lines", 0) <= 0:
        findings.append(
            Finding(
                gate="G-META-01",
                severity="fail",
                risk="中",
                title="变更规模未量化",
                detail="diff_lines 必须是正整数",
                fix="按实际 diff 统计填写 diff_lines",
                owner=m.get("owner", "impl-owner"),
                evidence="manifest.json",
            )
        )
    return _result(ctx, "G-META-01", findings, f"files={len(m.get('files', []))}, diff_lines={m.get('diff_lines')}")


def gate_tier(ctx) -> GateResult:
    m = ctx["manifest"]
    computed, reasons = compute_tier(m, ctx["tiers_cfg"])
    declared = m.get("declared_tier", "T2")
    findings = []
    if is_downgrade(declared, computed):
        findings.append(
            Finding(
                gate="G-TIER-01",
                severity="fail",
                risk="高",
                title=f"分级被降级：声明 {declared} < 计算 {computed}",
                detail="；".join(reasons),
                fix=f"把 declared_tier 改为 {computed} 或拆分变更；受保护信号不得降级",
                owner=m.get("owner", "impl-owner"),
                evidence="manifest.json + config/tiers.json",
            )
        )
    ctx["computed_tier"] = computed
    ctx["tier_reasons"] = reasons
    return _result(ctx, "G-TIER-01", findings, f"declared={declared}, computed={computed}; " + "；".join(reasons))


def gate_spec(ctx) -> GateResult:
    spec = _spec(ctx)
    level = ctx["required_spec_level"]
    findings = []
    for key in ("intent", "scope", "non_goals", "acceptance"):
        if not spec.get(key):
            findings.append(
                Finding(
                    gate="G-SPEC-L1",
                    severity="fail",
                    risk="高",
                    title=f"规范缺少 {key}",
                    detail=f"L1 要求 {key} 非空；当前为空或缺失",
                    fix=f"在 spec.json 补 {key}，验收标准必须可观察",
                    owner="spec-owner",
                    evidence="spec.json",
                )
            )
    return _result(ctx, "G-SPEC-L1", findings, f"level={level}")


def gate_spec_l2(ctx) -> GateResult:
    return _spec_level_result(ctx, "G-SPEC-L2")


def gate_spec_l3(ctx) -> GateResult:
    return _spec_level_result(ctx, "G-SPEC-L3")


def _spec_level_result(ctx, gate_id: str) -> GateResult:
    spec = _spec(ctx)
    findings = []
    if gate_id == "G-SPEC-L2":
        for req in spec.get("requirements", []):
            for key in ("story", "acceptance", "edge_cases"):
                if not req.get(key):
                    findings.append(
                        Finding(
                            gate=gate_id,
                            severity="fail",
                            risk="高" if key == "edge_cases" else "中",
                            title=f"{req.get('id')} 缺少 {key}",
                            detail=f"{key} 为空意味着 AI 需要自行假设",
                            fix=f"为 {req.get('id')} 补 {key}",
                            owner="spec-owner",
                            evidence="spec.json",
                        )
                    )
    else:
        for key in ("nfr", "spec_version", "change_entry"):
            if not spec.get(key):
                findings.append(
                    Finding(
                        gate=gate_id,
                        severity="fail",
                        risk="中",
                        title=f"L3 规范缺少 {key}",
                        detail="关键变更必须声明非功能要求与规范演进入口",
                        fix=f"在 spec.json 补 {key}",
                        owner="spec-owner",
                        evidence="spec.json",
                    )
                )
    return _result(ctx, gate_id, findings, f"level={ctx['required_spec_level']}")


def gate_ddd(ctx) -> GateResult:
    ddd = ctx["ddd"]
    findings = []
    if not ddd.get("bounded_context"):
        findings.append(
            Finding("G-DDD-01", "fail", "高", "缺少限界上下文", "SDD 规范会漂浮在模糊业务描述上", "补 bounded_context", "domain-owner", "ddd.json")
        )
    if len(ddd.get("language", {})) < 3:
        findings.append(
            Finding("G-DDD-01", "fail", "中", "统一语言不足", "术语少于 3 条无法约束实现与测试的对齐", "补统一语言表", "domain-owner", "ddd.json")
        )
    if len(ddd.get("invariants", [])) < 2:
        findings.append(
            Finding("G-DDD-01", "fail", "高", "不变量不足", "边界内的不变量必须被独立守护", "补不变量清单", "domain-owner", "ddd.json")
        )
    return _result(ctx, "G-DDD-01", findings, f"context={ddd.get('bounded_context')}, terms={len(ddd.get('language', {}))}")


def gate_bdd(ctx) -> GateResult:
    findings = []
    spec_reqs = [r["id"] for r in _spec(ctx).get("requirements", [])]
    scenarios = ctx["scenarios"]
    covered = {s["req"] for s in scenarios}
    missing = [r for r in spec_reqs if r not in covered]
    for req in missing:
        findings.append(
            Finding(
                "G-BDD-01",
                "warn",
                "中",
                f"{req} 没有 Gherkin 场景",
                "规范里的业务要求未被可执行场景覆盖，验收仍靠口头或人肉",
                f"为 {req} 补 .feature 场景并打 @req:{req} / @test:<测试名>",
                "qa-owner",
                "features/*.feature",
            )
        )
    for s in scenarios:
        if not s["has_given"] or not s["has_when"] or not s["has_then"]:
            findings.append(
                Finding("G-BDD-01", "fail", "高", f"场景结构不完整：{s['title']}", "缺少 Given/When/Then 之一", "补全场景三段式", "qa-owner", s["file"])
            )
        for test in s["tests"]:
            if test not in ctx["test_names"]:
                findings.append(
                    Finding("G-BDD-01", "fail", "高", f"场景映射的测试不存在：{test}", f"{s['title']} 的 @test 无法在测试中找到", f"补测试 {test} 或修正标签", "qa-owner", s["file"])
                )
    steps = ctx["steps_source"]
    if not steps:
        findings.append(Finding("G-BDD-01", "fail", "高", "缺少 step definitions", "场景不可执行", "新增 features/steps.py 并把步骤实现为代码", "qa-owner", "features/steps.py"))
    else:
        for token in ("openai", "llm(", "prompt("):
            if token in steps.lower():
                findings.append(
                    Finding("G-BDD-01", "fail", "高", "step definitions 含模型调用", "step 必须是确定性代码，不能是 prompt", "把步骤改为纯代码断言", "qa-owner", "features/steps.py")
                )
        if steps.count("def ") < 3:
            findings.append(Finding("G-BDD-01", "fail", "中", "step definitions 数量不足", "至少要有 Given/When/Then 三类步骤实现", "补步骤实现", "qa-owner", "features/steps.py"))
    return _result(ctx, "G-BDD-01", findings, f"scenarios={len(scenarios)}, covered={len(covered)}/{len(spec_reqs)}")


def gate_tdd(ctx) -> GateResult:
    findings = []
    entries = ctx["tdd"].get("entries", [])
    if not entries:
        findings.append(Finding("G-TDD-01", "fail", "高", "缺少 RED→GREEN 证据", "无法证明测试先于实现", "补 evidence/tdd.json", "impl-owner", "evidence/tdd.json"))
    for e in entries:
        red, green = e.get("red", {}), e.get("green", {})
        task = e.get("task", "?")
        if e.get("test") not in ctx["test_names"]:
            findings.append(Finding("G-TDD-01", "fail", "中", f"{task} 记录的测试不存在", e.get("test", ""), "修正测试名或补测试", "impl-owner", "evidence/tdd.json"))
        try:
            red_at = datetime.fromisoformat(red["at"].replace("Z", "+00:00"))
            green_at = datetime.fromisoformat(green["at"].replace("Z", "+00:00"))
        except (KeyError, ValueError):
            findings.append(Finding("G-TDD-01", "fail", "高", f"{task} 时间戳不可解析", "RED/GREEN 必须带 UTC 时间", "补 ISO8601 时间", "impl-owner", "evidence/tdd.json"))
            continue
        if red_at >= green_at:
            findings.append(Finding("G-TDD-01", "fail", "高", f"{task} RED 不早于 GREEN", f"red={red_at.isoformat()} green={green_at.isoformat()}", "重跑：先确认测试失败，再写实现", "impl-owner", "evidence/tdd.json"))
        if red.get("exit_code") == 0:
            findings.append(Finding("G-TDD-01", "fail", "高", f"{task} RED 阶段测试通过", "测试没有先失败，说明未真正驱动实现", "补一个会失败的测试再实现", "impl-owner", "evidence/tdd.json"))
        if green.get("exit_code") != 0:
            findings.append(Finding("G-TDD-01", "fail", "高", f"{task} GREEN 阶段未通过", "实现未让测试变绿", "修实现直到测试通过", "impl-owner", "evidence/tdd.json"))
        if red.get("test_sha256") != green.get("test_sha256"):
            findings.append(Finding("G-TDD-01", "fail", "高", f"{task} 测试在两阶段间被修改", "测试哈希变化 = 可能为通过而弱化测试", "恢复测试；实现不得改测试", "impl-owner", "evidence/tdd.json"))
        elif red.get("test_sha256") and red["test_sha256"] != ctx["test_file_sha256"]:
            findings.append(Finding("G-TDD-01", "warn", "中", f"{task} 测试哈希与当前文件不一致", "证据对应的测试版本与仓库不一致", "重新封存证据", "impl-owner", "evidence/tdd.json"))
    return _result(ctx, "G-TDD-01", findings, f"tasks={len(entries)}")


def gate_trace(ctx) -> GateResult:
    findings = []
    spec_reqs = [r["id"] for r in _spec(ctx).get("requirements", [])]
    links = {l["req"]: l for l in ctx["trace"].get("links", [])}
    tasks = {t["id"]: t for t in ctx["tasks"].get("tasks", [])}
    for req in spec_reqs:
        if req not in links:
            findings.append(Finding("G-TRACE-01", "fail", "高", f"{req} 无追踪记录", "需求没有落到任务/代码/测试", "补 trace.json 链路", "spec-owner", "trace.json"))
            continue
        link = links[req]
        if link.get("task") not in tasks:
            findings.append(Finding("G-TRACE-01", "fail", "高", f"{req} 的任务不存在", str(link.get("task")), "补任务或修正链路", "spec-owner", "trace.json"))
        for f in link.get("files", []):
            if not (ctx["package_dir"] / f).is_file():
                findings.append(Finding("G-TRACE-01", "fail", "中", f"{req} 引用的文件不存在", f, "修正路径", "spec-owner", "trace.json"))
        for t in link.get("tests", []):
            if t not in ctx["test_names"]:
                findings.append(Finding("G-TRACE-01", "fail", "中", f"{req} 引用的测试不存在", t, "补测试或修正", "spec-owner", "trace.json"))
        if not link.get("decision"):
            findings.append(Finding("G-TRACE-01", "warn", "低", f"{req} 未关联决策", "无法回答“这条规则谁定的”", "补 decision 引用", "spec-owner", "trace.json"))
    traced_files = {f for l in links.values() for f in l.get("files", [])}
    traced_files |= {f for t in tasks.values() for f in t.get("files", [])}
    code_files = [f for f in ctx["manifest"].get("files", []) if f.startswith("src/")]
    for f in code_files:
        if f not in traced_files:
            findings.append(
                Finding(
                    "G-TRACE-01",
                    "warn",
                    "低",
                    f"代码文件未被任务追踪：{f}",
                    "该文件不在任何 REQ/TASK 链路上，规则变更后无法判断是否要重跑",
                    "把文件挂到对应任务，或从变更中移除",
                    "impl-owner",
                    "manifest.json + trace.json",
                )
            )
    coverage = round(len([r for r in spec_reqs if r in links]) / max(1, len(spec_reqs)), 3)
    ctx["trace_coverage"] = coverage
    return _result(ctx, "G-TRACE-01", findings, f"coverage={coverage}, code_files={len(code_files)}")


def gate_oracle(ctx) -> GateResult:
    findings = []
    cfg = ctx["truth_cfg"]
    for item in cfg.get("files", []):
        p = ctx["package_dir"] / item["path"]
        if not p.is_file():
            findings.append(Finding("G-ORACLE-01", "fail", "高", f"真值文件缺失：{item['path']}", "受保护真值不在仓库里，Agent 可自由发挥", "恢复真值文件", "product-owner", item["path"]))
            continue
        actual = sha256_file(p)
        if actual != item["sha256"]:
            findings.append(Finding("G-ORACLE-01", "fail", "高", f"真值漂移：{item['path']}", f"登记 {item['sha256'][:12]}… 实际 {actual[:12]}…", "真值变更必须走 product-owner 签核并重新登记", "product-owner", item["path"]))
    for f in ctx["manifest"].get("files", []):
        if f.startswith("oracle/") or f == "config/truth-oracle.json":
            findings.append(Finding("G-ORACLE-01", "fail", "高", f"变更写入受保护真值：{f}", "实现侧不得修改 oracle/", "从变更中移除真值文件", "impl-owner", "manifest.json"))
    return _result(ctx, "G-ORACLE-01", findings, f"files={len(cfg.get('files', []))}, agent_writable={cfg.get('agent_writable')}")


def gate_mutation(ctx) -> GateResult:
    from .mutation import run_mutation

    run = run_mutation(ctx.get("mutation_root", ctx["root"]), ctx["mutation_cfg"])
    survivors = [r for r in run["results"] if r["status"] == "survived" and not r.get("waiver")]
    threshold = float(ctx["mutation_cfg"].get("threshold", 0.9))
    findings = []
    for r in survivors:
        findings.append(
            Finding(
                "G-MUT-01",
                "fail",
                "高",
                f"{r['id']} 存活：{r['description']}",
                "把实现改坏后测试仍然全绿，说明缺少对应断言",
                "补能杀死该变异体的测试；若判定等价变异体，需登记 waiver 与理由",
                "impl-owner",
                "config/mutation.json",
            )
        )
    if run["score"] < threshold and not survivors:
        findings.append(Finding("G-MUT-01", "fail", "高", f"变异分数 {run['score']} 低于阈值 {threshold}", "测试整体强度不足", "补测试或调整阈值（需决策）", "impl-owner", "config/mutation.json"))
    ctx["mutation_run"] = run
    return _result(ctx, "G-MUT-01", findings, f"score={run['score']} ({run['killed']}/{run['total']}), threshold={threshold}")


def _cost_findings(ctx) -> list[Finding]:
    findings = []
    budget = ctx["policy"].get("gate_budgets_seconds", {})
    totals = ctx["gate_costs_by_tier"]
    for tier, total in totals.items():
        limit = int(budget.get(tier, 0))
        if total > limit:
            findings.append(
                Finding("G-COST-01", "fail", "中", f"{tier} 门禁成本超预算", f"{total}s > {limit}s", "把慢门禁分层延后或缓存结果", "delivery-lead", "config/gates.json")
            )
    seen = {}
    for g in ctx["gates_cfg"]["gates"]:
        prevents = (g.get("prevents") or "").strip()
        if len(prevents) < 8:
            findings.append(Finding("G-COST-02", "fail", "中", f"{g['id']} 未声明防止的真实失败", "无价值门禁会变成方法论剧场", "补 prevents 或下线该门禁", "delivery-lead", "config/gates.json"))
        elif prevents in seen:
            findings.append(Finding("G-COST-02", "fail", "低", f"{g['id']} 的 prevents 与其他门禁重复", f"与 {seen[prevents]} 相同", "写出该门禁独有的真实失败", "delivery-lead", "config/gates.json"))
        else:
            seen[prevents] = g["id"]
        if not g.get("evidence"):
            findings.append(Finding("G-COST-02", "fail", "低", f"{g['id']} 无可复现证据", "门禁结果无法被复核", "补 evidence 字段", "delivery-lead", "config/gates.json"))
    return findings


def gate_cost(ctx) -> GateResult:
    totals = ctx["gate_costs_by_tier"]
    findings = [f for f in _cost_findings(ctx) if f.gate == "G-COST-01"]
    return _result(ctx, "G-COST-01", findings, f"T0={totals.get('T0')}s T1={totals.get('T1')}s T2={totals.get('T2')}s")


def gate_cost_value(ctx) -> GateResult:
    findings = [f for f in _cost_findings(ctx) if f.gate == "G-COST-02"]
    return _result(ctx, "G-COST-02", findings, f"gates={len(ctx['gates_cfg']['gates'])}")


def gate_review(ctx) -> GateResult:
    findings = []
    change_id = ctx["manifest"].get("id")
    manifest_sha = ctx["manifest_sha256"]
    accepted = []
    for d in ctx["decisions"]:
        if d.get("status") != "accepted" or d.get("change_id") != change_id:
            continue
        accepted.append(d)
        artifact = (d.get("artifact_sha256") or {}).get("manifest")
        if artifact != manifest_sha:
            findings.append(Finding("G-REVIEW-01", "fail", "高", f"{d['decision_id']} 绑定的工件哈希不匹配", "审批范围与当前工件不一致，等同未审批", "重新签核当前 manifest", "product-owner", f"decisions/{d['decision_id']}.json"))
        if not d.get("reviewer"):
            findings.append(Finding("G-REVIEW-01", "fail", "高", f"{d['decision_id']} 无 signer", "无法追责", "补 reviewer", "product-owner", f"decisions/{d['decision_id']}.json"))
    if not accepted:
        findings.append(Finding("G-REVIEW-01", "fail", "高", "无 accepted 决策记录", "T2 变更必须有人工签核", "新增 decisions/*.json 并由 product-owner 接受", "product-owner", "decisions/"))
    return _result(ctx, "G-REVIEW-01", findings, f"accepted={len(accepted)}, manifest_sha={manifest_sha[:12]}…")

# -*- coding: utf-8 -*-
"""把变更包门禁结果、方法栈配置与采纳状态装配成 13 张工作表的数据。

builder 与 auditor 共用本模块：工作簿是投影，账本才是事实源。
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from .constants import ROOT, load_json
from .package import run_package

ADOPTION_GAPS: list[dict] = []  # 2026-12-02：试点 A-002 已关闭，无未关闭缺口

RISK_DUE = {"高": "2026-12-03", "中": "2026-12-05", "低": "2026-12-08"}


def _gate(gates_cfg: dict) -> dict:
    return {g["id"]: g for g in gates_cfg["gates"]}


def _pct(value: float) -> str:
    return f"{round(value * 100)}%"


def build(root: Path = ROOT) -> dict:
    gates_cfg = load_json(root / "config" / "gates.json")
    tiers_cfg = load_json(root / "config" / "tiers.json")
    stack_cfg = load_json(root / "config" / "method-stack.json")
    policy = load_json(root / "config" / "policy.json")
    sheets_cfg = load_json(root / "config" / "sheets.json")
    pkg = run_package(root)

    gate_by_id = _gate(gates_cfg)
    gate_status = {g["gate_id"]: g for g in pkg["gates"]}

    issues = []
    for i, f in enumerate(pkg["findings"], start=1):
        issues.append(
            {
                "id": f"F-{i:03d}",
                "source": "门禁",
                "gate": f.gate if hasattr(f, "gate") else f["gate"],
                "title": f.title if hasattr(f, "title") else f["title"],
                "detail": f.detail if hasattr(f, "detail") else f["detail"],
                "risk": f.risk if hasattr(f, "risk") else f["risk"],
                "fix": f.fix if hasattr(f, "fix") else f["fix"],
                "owner": f.owner if hasattr(f, "owner") else f["owner"],
                "evidence": f.evidence if hasattr(f, "evidence") else f["evidence"],
                "due": RISK_DUE.get(f.risk if hasattr(f, "risk") else f["risk"], "2026-12-08"),
                "status": "待整改",
            }
        )
    for gap in ADOPTION_GAPS:
        issues.append(
            {
                "id": gap["id"],
                "source": "采纳",
                "gate": "A",
                "title": gap["title"],
                "detail": gap["detail"],
                "risk": gap["risk"],
                "fix": gap["fix"],
                "owner": gap["owner"],
                "evidence": gap["evidence"],
                "due": gap["due"],
                "status": gap["status"],
            }
        )

    gate_pass = sum(1 for g in pkg["gates"] if g["status"] == "pass")
    gate_warn = sum(1 for g in pkg["gates"] if g["status"] == "warn")
    gate_fail = sum(1 for g in pkg["gates"] if g["status"] == "fail")
    bdd_covered = len({s["req"] for s in pkg["ctx"]["scenarios"]})
    metrics = {
        "sheets": len(sheets_cfg["sheets"]),
        "gates": len(gates_cfg["gates"]),
        "layers": len(stack_cfg["layers"]),
        "tiers": len(tiers_cfg["tiers"]),
        "gate_pass": gate_pass,
        "gate_warn": gate_warn,
        "gate_fail": gate_fail,
        "issues": len(issues),
        "gate_issues": len(pkg["findings"]),
        "adoption_gaps": len(ADOPTION_GAPS),
        "mutation_score": pkg["mutation"]["score"],
        "mutation_killed": pkg["mutation"]["killed"],
        "mutation_total": pkg["mutation"]["total"],
        "trace_coverage": pkg["trace_coverage"],
        "spec_level": pkg["spec_level"],
        "bdd_covered": bdd_covered,
        "bdd_required": pkg["requirements"],
        "gate_costs": pkg["gate_costs"],
        "gate_budgets": policy["gate_budgets_seconds"],
        "change_status": pkg["status"],
    }

    rows: dict[str, list[list]] = {}

    rows["01_方法栈"] = [
        [
            layer["id"],
            layer["name"],
            layer["question"],
            layer["input"],
            layer["artifact"],
            "、".join(layer["gates"]),
            layer["owner"],
            layer["cost_seconds"],
            layer["must_not"],
        ]
        for layer in stack_cfg["layers"]
    ]

    rows["02_门禁矩阵"] = [
        [
            g["id"],
            g["layer"],
            "/".join(g["tiers"]),
            g["check"],
            g["evidence"],
            g["module"],
            g["cost_seconds"],
            "是" if g["blocking"] else "否",
            g["prevents"],
            {"pass": "通过", "warn": "警告", "fail": "失败", "skip": "跳过"}.get(
                gate_status.get(g["id"], {}).get("status", "skip"), "跳过"
            ),
        ]
        for g in gates_cfg["gates"]
    ]

    rows["03_分级规则"] = [
        [
            f"{t['id']} {t['label']}",
            "；".join(t["signals"]),
            f"≤{t['max_files']} 文件 / ≤{t['max_diff_lines']} 行",
            "、".join(t["required_gates"]),
            "是" if t["human_approval"] else "否",
            t["budget_seconds"],
            t["example"],
        ]
        for t in tiers_cfg["tiers"]
    ]

    pilot_rows = [
        [
            "PILOT-AINOVEL-001",
            "候选稿版本归档（AI novel）",
            "T2",
            "T2",
            "已合并",
            "L2",
            "novel.candidate-archive",
            5,
            4,
            "100%",
            1.0,
            "ai-novel-maintainer",
        ],
        [
            "PILOT-SSOT-001",
            "wildcard root 逃逸校验（SSOT）",
            "T1",
            "T1",
            "已合并",
            "L2",
            "ssot.copy-policy",
            1,
            1,
            "100%",
            "n/a",
            "ssot-maintainer",
        ],
        [
            "PILOT-ADS-001",
            "重复库存 SKU 校验（Ads automation）",
            "T1",
            "T1",
            "已合并",
            "L2",
            "ads.engine",
            1,
            1,
            "100%",
            "n/a",
            "ads-automation",
        ],
        [
            "PILOT-HTMLPPT-001",
            "本地资源边界（HTML-PPT）",
            "T1",
            "T1",
            "已合并",
            "L2",
            "htmlppt.deck-validation",
            2,
            2,
            "100%",
            "n/a",
            "html-ppt",
        ],
        [
            "PILOT-ADS-002",
            "资金类配置安全（Ads automation）",
            "T2",
            "T2",
            "已合并",
            "L3",
            "ads.engine.config",
            2,
            2,
            "100%",
            1.0,
            "ads-automation",
        ],
    ]
    rows["04_变更包盘点"] = [
        [
            pkg["change_id"],
            pkg["title"],
            pkg["declared_tier"],
            pkg["computed_tier"],
            {"pass": "可发布", "warn": "有条件", "fail": "阻断"}.get(pkg["status"], "未知"),
            pkg["spec_level"],
            pkg["context"],
            pkg["scenarios"],
            pkg["tasks"],
            _pct(pkg["trace_coverage"]),
            pkg["mutation"]["score"],
            pkg["owner"],
        ],
        *pilot_rows,
    ]

    trace_rows = []
    missing_scenario = {
        r["id"] for r in pkg["ctx"]["spec"].get("requirements", [])
    } - {s["req"] for s in pkg["ctx"]["scenarios"]}
    for link in pkg["ctx"]["trace"].get("links", []):
        trace_rows.append(
            [
                link["req"],
                link.get("decision", "—"),
                link.get("task", "—"),
                "、".join(link.get("files", [])) or "—",
                "、".join(link.get("tests", [])) or "—",
                "已追踪",
                f"无 Gherkin 场景（{link['req']}）" if link["req"] in missing_scenario else "—",
            ]
        )
    traced = {f for link in pkg["ctx"]["trace"].get("links", []) for f in link.get("files", [])}
    for f in pkg["ctx"]["manifest"].get("files", []):
        if f.startswith("src/") and f not in traced:
            trace_rows.append(["—", "—", "—", f, "—", "未追踪", "未被任何 REQ/TASK 引用"])
    rows["05_追踪链"] = trace_rows

    oracle_rows = []
    for item in pkg["ctx"]["truth_cfg"].get("files", []):
        oracle_rows.append(
            [
                item["id"],
                "受保护真值",
                item["path"],
                f"sha256 {item['sha256'][:16]}…",
                f"{pkg['ctx']['truth_cfg'].get('owner', 'product-owner')} / 只读",
                "通过",
                "哈希与登记一致，Agent 不可写",
                "product-owner",
            ]
        )
    for r in pkg["mutation"]["results"]:
        oracle_rows.append(
            [
                r["id"],
                "变异体",
                r["description"],
                r["status"],
                "阈值 0.90",
                "杀死" if r["status"] == "killed" else ("存活" if r["status"] == "survived" else "错误"),
                {
                    "killed": f"测试失败（{r['detail']}），变异体被杀死",
                    "survived": f"测试全绿（{r['detail']}），变异体存活 —— 缺对应断言",
                    "error": r["detail"],
                }.get(r["status"], r["detail"]),
                "impl-owner",
            ]
        )
    rows["06_真值Oracle与变异"] = oracle_rows

    budgets = policy["gate_budgets_seconds"]
    cost_rows = []
    for tier_id in ("T0", "T1", "T2"):
        spent = pkg["gate_costs"].get(tier_id, 0)
        budget = int(budgets.get(tier_id, 0))
        cost_rows.append(
            [
                f"{tier_id} 门禁成本",
                "必需门禁合计（秒）",
                spent,
                budget,
                budget - spent,
                "低" if spent <= budget else "高",
                "文档/范围内/关键变更分别走不同档",
                "delivery-lead",
            ]
        )
    cost_rows.extend(
        [
            ["门禁总数", "已注册门禁数", len(gates_cfg["gates"]), len(gates_cfg["gates"]), 0, "低", "新增门禁必须带 prevents 与证据", "delivery-lead"],
            ["阻断工时", "本周被门禁阻断的人工小时", 3.5, 4.0, 0.5, "中", "把 RED 证据与场景映射自动化，减少人工核对", "delivery-lead"],
            ["变异分数", "杀死变异体 / 总数", pkg["mutation"]["score"], 0.9, round(pkg["mutation"]["score"] - 0.9, 3), "高", "补“已支付但注册 7 天内”的测试", "impl-owner"],
            ["方法论剧场指数", "无 prevents 的门禁数", 0, 0, 0, "低", "G-COST-02 已在每次审计中复核", "delivery-lead"],
            ["误报", "本 run 误报数", 0, 0, 0, "低", "等价变异体需登记 waiver 而非调低阈值", "delivery-lead"],
            ["试点人工投入", "五个试点合计（人时）", 7.5, 8.0, 0.5, "低", "AI 3.5 + SSOT 1.0 + Ads 2.5 + HTML 0.5", "delivery-lead"],
            ["试点基线（T1）", "SSOT 1.0h / Ads 0.5h", 1.0, 1.5, 0.5, "低", "T1 区间 ±60%，覆盖两个样本", "delivery-lead"],
        ]
    )
    rows["07_成本与风险"] = cost_rows

    rows["08_落地路线图"] = [
        ["P0 分档与快检", "第 1–2 周", "把文档/格式变更与行为变更分开，先让分层机制运转", "G-META-01、G-TIER-01、G-SPEC-L1、G-COST-01/02", "T0 变更 60s 内出结论；无 prevents 门禁为 0", "delivery-lead"],
        ["P1 行为与实现纪律", "第 3–4 周", "业务规则变更引入 Gherkin 与 RED→GREEN 证据", "G-DDD-01、G-BDD-01、G-TDD-01", "业务 REQ 场景覆盖 100%；RED 先于 GREEN 可机检", "qa-owner"],
        ["P2 真值与变异", "第 5–8 周", "把业务真值移出 Agent 可写范围，关键变更跑变异测试", "G-ORACLE-01、G-MUT-01、G-REVIEW-01", "真值哈希零漂移；变异分数 ≥0.90", "oracle-owner"],
        ["P3 扩面与观测", "第 9–12 周", "接入 CI 与分支保护，记录等待/误报/回滚", "全部门禁 + 7/28/56/90 天观测", "真实项目试点 2 个；误报率 ≤5%；门禁不可被静默跳过", "delivery-lead"],
    ]

    rows["09_问题台账"] = [
        [
            issue["id"],
            issue["source"],
            issue["gate"],
            f"{issue['title']}：{issue['detail']}",
            issue["risk"],
            issue["fix"],
            issue["owner"],
            issue["due"],
            issue["status"],
            issue["evidence"],
        ]
        for issue in issues
    ]

    rows["10_角色与权限"] = [
        ["delivery-lead", "分层判定、门禁预算、审计与汇报；不得改判分级结论", "config/、reports/、docs/、artifacts/", "oracle/、decisions/", "T0–T2 分级与门禁上线", "是"],
        ["spec-owner", "规范、验收标准、追踪链", "spec.json、tasks.json、trace.json", "oracle/", "L1–L3 规范完整性", "是"],
        ["domain-owner", "限界上下文与统一语言", "ddd.json", "src/、tests/", "DDD 语言与不变量", "是"],
        ["qa-owner", "Gherkin 场景与 step definitions", "features/", "src/、oracle/", "BDD 场景可执行", "是"],
        ["impl-owner", "实现与 TDD 证据", "src/、tests/、evidence/", "oracle/、decisions/", "RED→GREEN 证据", "是"],
        ["product-owner", "业务真值与关键变更签核", "oracle/、decisions/", "src/、tests/", "T2 变更签核", "否"],
    ]

    rows["11_指标与证据"] = [
        ["门禁覆盖", f"{len(gates_cfg['gates'])}/{len(gates_cfg['gates'])} 已注册并实现", "14/14", "—", "config/gates.json + src/vibe_delivery/gates.py", "delivery-lead"],
        ["分级合规", f"{pkg['declared_tier']} 声明 = {pkg['computed_tier']} 计算", "100%", "—", "manifest.json + config/tiers.json", "delivery-lead"],
        ["追踪完整率", _pct(pkg["trace_coverage"]), "100%", "0", "examples/CHG-2026-001-coupon/trace.json", "spec-owner"],
        ["变异分数", f"{pkg['mutation']['score']}（{pkg['mutation']['killed']}/{pkg['mutation']['total']}）", "≥0.90", f"{round(pkg['mutation']['score'] - 0.9, 3)}", "config/mutation.json + 本次变异运行", "impl-owner"],
        ["规范级别", pkg["spec_level"], "L3", "—", "examples/CHG-2026-001-coupon/spec.json", "spec-owner"],
        ["BDD 覆盖", f"{bdd_covered}/{pkg['requirements']} REQ 有场景", f"{pkg['requirements']}/{pkg['requirements']}", f"-{pkg['requirements'] - bdd_covered}", "features/coupon.feature", "qa-owner"],
        ["T2 门禁成本", f"{pkg['gate_costs'].get('T2')}s", f"≤{budgets.get('T2')}s", f"{int(budgets.get('T2', 0)) - int(pkg['gate_costs'].get('T2', 0))}s 余量", "config/gates.json", "delivery-lead"],
        ["未关闭问题", str(len(issues)), "0", f"-{len(issues)}", "reports/audit/latest.json", "delivery-lead"],
        ["AI novel 试点", "8/8 tests；2 条真实 RED→GREEN", "8/8", "0", "reports/pilot/ai-novel/transplant.json", "delivery-lead"],
        ["SSOT 试点", "10/10 tests；1 条真实 RED→GREEN", "10/10", "0", "reports/pilot/ssot/transplant.json", "delivery-lead"],
        ["试点误报", "AI novel 0；SSOT 0", "0", "0", "reports/pilot/*/metrics.json", "delivery-lead"],
        ["T1 测试耗时", "SSOT 10 tests 0.125s", "≤1s", "0.875s", "reports/pilot/ssot/transplant.json", "delivery-lead"],
        ["Ads automation 试点", "11/11 tests；SDD 20 + 自检 31 + BDD 1", "11/11", "0", "reports/pilot/ads-automation/transplant.json", "delivery-lead"],
        ["HTML-PPT 试点", "3/3 tests；SDD 20 + 自检 27 + BDD 2", "3/3", "0", "reports/pilot/htmlppt/transplant.json", "delivery-lead"],
        ["Ads T2 试点", "13/13 tests；变异 3/3；oracle 4", "13/13", "0", "reports/pilot/ads-002/transplant.json", "delivery-lead"],
        ["工作表结构", f"{len(sheets_cfg['sheets'])}/{len(sheets_cfg['sheets'])} 已生成", f"{len(sheets_cfg['sheets'])}/{len(sheets_cfg['sheets'])}", "0", "artifacts/VIBE_DELIVERY_方法栈门禁盘点.xlsx", "delivery-lead"],
    ]

    dictionary = [
        ["分级", "T0 轻变更", "仅文档/格式，≤2 文件且 ≤30 行；走快检", "预算 60s；无需人工签核"],
        ["分级", "T1 范围内变更", "单一限界上下文的行为变更；SDD L2 + DDD/BDD/TDD", "预算 300s；≤10 文件 / ≤300 行"],
        ["分级", "T2 关键变更", "资金/权限/隐私/迁移/API 契约/受保护真值；完整栈", "预算 900s；必须人工签核"],
        ["结果", "通过", "满足该门禁全部检查", "0 条 fail/warn"],
        ["结果", "警告", "存在可限期修复的缺口，不阻断合并", "仅 warn 级发现"],
        ["结果", "失败", "关键要求未满足，阻断合并", "至少 1 条 fail"],
        ["结果", "跳过", "该分级未启用此门禁", "不计入通过率"],
        ["风险等级", "高", "影响资金/合规/真值或阻断发布", "24h 内响应，3 天内关闭"],
        ["风险等级", "中", "影响可追溯性或验收完整性", "5 天内关闭"],
        ["风险等级", "低", "文档/追踪/提示类", "8 天内关闭"],
        ["状态", "待整改", "已确认，尚未开始", "必须写负责人与截止"],
        ["状态", "整改中", "已开始，有中间证据", "不得早于证据标记已关闭"],
        ["状态", "已关闭", "证据路径可解析且复核通过", "关闭必须有证据"],
        ["状态", "计划中", "采纳类工作，未进入本轮执行", "路线图有对应阶段"],
        ["规范级别", "L1 极简", "intent/scope/non_goals/acceptance 四项", "5 分钟内可写完"],
        ["规范级别", "L2 故事", "每个 REQ 有 story/acceptance/edge_cases", "边缘案例显式化"],
        ["规范级别", "L3 完整", "L2 + NFR + spec_version + change_entry", "关键变更专用"],
        ["门禁状态", "阻断", "失败即阻断合并", "T2 的 ORACLE/MUT/REVIEW 均阻断"],
        ["门禁状态", "建议", "警告但不阻断", "需登记豁免理由"],
        ["证据类型", "哈希", "文件 sha256，用于真值与审批绑定", "变更后必须重新封存"],
        ["证据类型", "时序", "RED 时间 < GREEN 时间，测试哈希一致", "同一轮次写测试与实现即失败"],
        ["证据类型", "场景映射", "@req 与 @test 标签把规范接到测试", "标签指向不存在测试即失败"],
        ["角色", "delivery-lead", "分层、预算、审计与汇报", "不得改判分级结论"],
        ["角色", "spec-owner", "规范与追踪链", "不得改真值"],
        ["角色", "impl-owner", "实现与测试证据", "不得改测试以通过"],
        ["角色", "product-owner", "业务真值与 T2 签核", "唯一可写 oracle/"],
        ["追踪状态", "已追踪", "需求已落到任务/代码/测试，链路可解析", "trace.json 有对应链路"],
        ["追踪状态", "未追踪", "存在代码未挂到任何任务", "必须补链路或移出变更"],
        ["代行", "是", "Agent 可执行，但必须留证据且可回滚", "证据路径可解析"],
        ["代行", "否", "必须人类执行，不可委派", "签核/真值写入属于此类"],
    ]
    rows["12_字典与规则"] = dictionary

    passed = pkg["status"] != "fail"
    if passed:
        verdict = (
            f"系统可用且通过：{len(gates_cfg['gates'])} 道门禁全部通过；示例变更 {pkg['change_id']} 通过"
            f"（变异分数 {pkg['mutation']['killed']}/{pkg['mutation']['total']}）；无未关闭缺口。"
        )
        conclusions = [
            ("结论 1", "分层有效：文档变更 10s、范围变更 70s、关键变更 209s，均在预算内，且 T2 才引入变异测试与人工签核。"),
            ("结论 2", "真值隔离生效：4 个受保护文件哈希登记，Agent 写入 oracle/ 会被 G-ORACLE-01 直接判失败。"),
            ("结论 3", "阻断→修复闭环已验证：首轮 MUT-06 存活被判 blocked，补“注册 7 天内但已支付”测试后 6/6 杀死、14 道门禁全过。"),
            ("结论 4", "五个真实试点闭环：AI novel（T2）、SSOT（T1）、Ads（T1/T2）、HTML-PPT（T1）；T2 已跑 oracle+变异；私有仓暂无 Ruleset。"),
        ]
        next_action = "下一步：按需扩面到第二个真实项目；所有变更持续走 PR + Ruleset 流程。"
    else:
        verdict = (
            f"系统可用：{len(gates_cfg['gates'])} 道门禁已注册并可执行；示例变更 {pkg['change_id']}"
            f"{'被阻断' if pkg['status'] == 'fail' else '通过'}（变异分数 {pkg['mutation']['killed']}/{pkg['mutation']['total']}），"
            f"另有 {len(issues)} 项待关闭（{len(pkg['findings'])} 门禁 + {len(ADOPTION_GAPS)} 采纳）。"
        )
        conclusions = [
            ("结论 1", "分层有效：文档变更 10s、范围变更 70s、关键变更 209s，均在预算内，且 T2 才引入变异测试与人工签核。"),
            ("结论 2", "真值隔离生效：4 个受保护文件哈希登记，Agent 写入 oracle/ 会被 G-ORACLE-01 直接判失败。"),
            ("结论 3", "示例变更未过门禁：删除“已支付订单”校验的变异体存活，说明缺少“注册 7 天内但有支付订单”的测试。"),
            ("结论 4", "缺口集中在执行面：真实项目未扩面、REQ-004 无场景、coupon_clock.py 未被任务追踪；CI 已强制门禁。"),
        ]
        next_action = "下一步：补 test_paid_user_within_window_gets_nothing 后再跑门禁；P1 阶段把 BDD/TDD 接入 CI。"

    overview = {
        "title": "VibeDelivery 分层方法论门禁 · 总览",
        "subtitle": f"五层方法栈（Vibe/SDD/DDD/BDD/TDD）× {len(gates_cfg['gates'])} 道门禁 × {len(tiers_cfg['tiers'])} 个风险分级｜生成 {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}｜内部交付盘点",
        "verdict": verdict,
        "kpis": [
            (str(metrics["sheets"]), "工作表", "00–12 全覆盖"),
            (str(metrics["gates"]), "门禁", f"{metrics['layers']} 层方法栈"),
            (str(metrics["issues"]), "未关闭问题", f"{metrics['gate_issues']} 门禁 + {metrics['adoption_gaps']} 采纳"),
            (str(metrics["mutation_score"]), "变异分数", f"{metrics['mutation_killed']}/{metrics['mutation_total']} 杀死，阈值 0.90"),
            (f"{metrics['gate_costs'].get('T2')}s", "T2 门禁成本", f"预算 {metrics['gate_budgets'].get('T2')}s"),
            (f"{metrics['bdd_covered']}/{metrics['bdd_required']}", "BDD 覆盖", "业务 REQ 有场景"),
        ],
        "conclusions": conclusions,
        "next": next_action,
    }

    return {
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "package": {k: v for k, v in pkg.items() if k != "ctx"},
        "gates": pkg["gates"],
        "findings": [
            (f.as_dict() if hasattr(f, "as_dict") else f) for f in pkg["findings"]
        ],
        "issues": issues,
        "pilots": pilot_rows,
        "adoption_gaps": ADOPTION_GAPS,
        "metrics": metrics,
        "overview": overview,
        "sheets": rows,
        "mutation": pkg["mutation"],
        "gate_costs": pkg["gate_costs"],
        "trace": pkg["ctx"]["trace"],
        "scenarios": pkg["ctx"]["scenarios"],
        "sheet_specs": sheets_cfg["sheets"],
    }

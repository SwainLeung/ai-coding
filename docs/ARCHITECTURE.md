# Architecture

## 四个平面（对齐 Governance `SYSTEM-MODEL.md`）

| 平面 | 本项目中的角色 | 边界 |
|---|---|---|
| 策略面 | `D:\AI Agent Governance`（只读） | 风险等级、状态 schema、私有 registry；本项目不改其源码 |
| 控制面 | `D:\AI Agent Manager`（可选） | 路由/检查点/反馈；本项目只取 `adapter prepare` 证据 |
| 项目面 | 本仓库 | 门禁引擎、变更包、工作簿、账本、决策、回滚 |
| 外部面 | 真实 CI / 真实业务仓库 | CI 已接入（GitHub Actions）；真实项目试点未开始（A-002）。门禁不假装能证明外部正确 |

不允许平面互相冒充：本地门禁通过 ≠ 外部发布正确；工作簿好看 ≠ 账本一致；Agent 写完测试 ≠ 测试可信。

## 组件

```text
config/*.json
   │
   ├── tiers.json ──► tiers.compute_tier ──► package.run_package
   ├── gates.json ──► gates.*  ────────────┘        │
   ├── mutation.json ► mutation.run_mutation ───────┤
   └── truth-oracle.json ► gates.gate_oracle ───────┘
                                                     │
                            ┌────────────────────────┴─────────────────────┐
                            ▼                                              ▼
                    inventory.build                               auditors/* (13)
                     （13 Sheet 数据 + 指标 + 问题）                 （结构 + 领域检查）
                            │                                              │
                            ▼                                              ▼
                    workbook.build  ──► artifacts/*.xlsx ──► ledger.run_audit
                                                                           │
                                                    ┌──────────────────────┴──────────┐
                                                    ▼                                 ▼
                                            reports/audit/<run>/ledger.json    status.write_status
                                                    │                          STATUS.json / dashboard
                                                    ▼
                                            reports/reconciliation.json
```

关键：`inventory.build()` 是唯一数据源。builder 与 auditor 都调它，避免“工作簿写的”和“审计查的”是两套数。工作簿是投影，账本是事实源；手工改 xlsx 会被 auditor 判为漂移（`source=workbook` 的 fail）。

## 一次审计的时序

1. `inventory.build()`：加载配置，跑 `package.run_package()`（14 道门禁，含变异测试），装配 13 Sheet 行、KPI、问题台账。
2. `openpyxl.load_workbook()` 打开已生成的工作簿；逐 Sheet 跑 `base.structure`（标题/表头/列宽/冻结/行数/逐行等于账本/主键）+ 对应 auditor 的领域检查。
3. 合并包级 findings 与工作簿 findings；`verdict = {toolkit, package, overall}`。
4. 写 `reports/audit/<run-id>/ledger.json|md`、`latest.json|md`、`reconciliation.json`。
5. `status.write_status()` 写 `STATUS.json`（governed-project-state@1.1.0）、`dashboard.json`、`dashboard.html`。

## 不变量

- 门禁 ID 稳定；新增只追加，不改旧语义。
- 声明分级不得低于计算分级；受保护路径/信号强制 T2。
- 真值包哈希与登记一致；实现侧不得写 `oracle/`。
- `fail` 不得被静默降级；状态映射：fail → `blocked` + `human_review`。
- 每份状态都有 owner、时间戳、来源与下一动作。
- 每个门禁都有 `prevents` 与 `evidence`；否则 `G-COST-02` 失败。

## 扩展点

| 想加什么 | 改哪里 | 必须同时补 |
|---|---|---|
| 新门禁 | `config/gates.json` + `src/vibe_delivery/gates.py` + `package.GATE_FUNCS` | `prevents`/`evidence`/成本、分级绑定、测试 |
| 新工作表 | `config/sheets.json` + `inventory.py` + `auditors/<name>.py` + `auditors/__init__.py` | 列定义、宽度、auditor 映射、测试期望 Sheet 数 |
| 新真值文件 | `examples/*/oracle/` + `scripts/seal_evidence.py` 重封 | `config/truth-oracle.json` 哈希、`G-ORACLE-01` |
| 新变异体 | `config/mutation.json` | 对应测试；若等价变异体必须登记 `waiver` 与理由 |

## 为什么没有做成“只写文档的仓库”

PDF 的核心不是“知道 SDD”，而是“让约束落在 Agent 无法自己松绑的位置”。因此本项目的最小闭环是：**可执行门禁 → 可复核证据 → 可阻断状态 → 可汇报盘点**。任何一环缺失，方法论就退回成建议。

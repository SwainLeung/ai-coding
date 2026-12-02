# VibeDelivery 审计账本

- run_id：`20261202T130702Z-facbfb`
- 生成时间：2026-12-02T13:07:02Z
- 总状态：**FAIL**（工具链 fail / 变更包 pass）
- 工作表：13；检查：839；结构失败：2；结构警告：0
- 门禁：通过 14 / 警告 0 / 失败 0
- 变异分数：1.0（6/6）
- 未关闭问题：0（门禁 0 + 采纳 0）

## 门禁结果

| 门禁 | 层 | 状态 | 成本(s) | 说明 |
|---|---|---|---|---|
| G-META-01 | VIBE | pass | 1 | files=4, diff_lines=186 |
| G-TIER-01 | VIBE | pass | 2 | declared=T2, computed=T2; 命中受保护信号 ['api_contract', 'money'] |
| G-SPEC-L1 | SDD | pass | 2 | level=L3 |
| G-SPEC-L2 | SDD | pass | 5 | level=L3 |
| G-SPEC-L3 | SDD | pass | 4 | level=L3 |
| G-DDD-01 | DDD | pass | 8 | context=pricing.coupon, terms=4 |
| G-BDD-01 | BDD | pass | 12 | scenarios=4, covered=4/4 |
| G-TDD-01 | TDD | pass | 15 | tasks=5 |
| G-TRACE-01 | SDD | pass | 20 | coverage=1.0, code_files=2 |
| G-ORACLE-01 | Oracle | pass | 5 | files=4, agent_writable=False |
| G-MUT-01 | Oracle | pass | 120 | score=1.0 (6/6), threshold=0.9 |
| G-COST-01 | Cost | pass | 3 | T0=10s T1=70s T2=209s |
| G-COST-02 | Cost | pass | 2 | gates=14 |
| G-REVIEW-01 | Human | pass | 10 | accepted=3, manifest_sha=d3c45f824e68… |

## 发现

| ID | 来源 | 门禁 | 严重度 | 风险 | 标题 | 负责人 |
|---|---|---|---|---|---|---|
| F-001 | workbook | SHEET | fail | 中 | T1 成本与账本不符 | delivery-lead |
| F-002 | workbook | SHEET | fail | 中 | T1 预算与策略不符 | delivery-lead |

## 工作表

| Sheet | 检查 | 失败 | 警告 |
|---|---|---|---|
| 00_总览 | 15 | 0 | 0 |
| 01_方法栈 | 56 | 0 | 0 |
| 02_门禁矩阵 | 154 | 0 | 0 |
| 03_分级规则 | 43 | 0 | 0 |
| 04_变更包盘点 | 53 | 0 | 0 |
| 05_追踪链 | 43 | 0 | 0 |
| 06_真值Oracle与变异 | 63 | 0 | 0 |
| 07_成本与风险 | 60 | 2 | 0 |
| 08_落地路线图 | 36 | 0 | 0 |
| 09_问题台账 | 30 | 0 | 0 |
| 10_角色与权限 | 52 | 0 | 0 |
| 11_指标与证据 | 88 | 0 | 0 |
| 12_字典与规则 | 146 | 0 | 0 |

工作簿 sha256：`13e4ef755c6842151120f9957f990cd2aab1c6884ba73d691326d707ef6e8942`

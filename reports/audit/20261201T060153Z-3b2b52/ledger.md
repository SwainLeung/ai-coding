# VibeDelivery 审计账本

- run_id：`20261201T060153Z-3b2b52`
- 生成时间：2026-12-01T06:01:53Z
- 总状态：**FAIL**（工具链 fail / 变更包 warn）
- 工作表：13；检查：763；结构失败：7；结构警告：0
- 门禁：通过 12 / 警告 2 / 失败 0
- 变异分数：1.0（6/6）
- 未关闭问题：6（门禁 4 + 采纳 2）

## 门禁结果

| 门禁 | 层 | 状态 | 成本(s) | 说明 |
|---|---|---|---|---|
| G-META-01 | VIBE | pass | 1 | files=4, diff_lines=186 |
| G-TIER-01 | VIBE | pass | 2 | declared=T2, computed=T2; 命中受保护信号 ['api_contract', 'money'] |
| G-SPEC-L1 | SDD | pass | 2 | level=L3 |
| G-SPEC-L2 | SDD | pass | 5 | level=L3 |
| G-SPEC-L3 | SDD | pass | 4 | level=L3 |
| G-DDD-01 | DDD | pass | 8 | context=pricing.coupon, terms=4 |
| G-BDD-01 | BDD | warn | 12 | scenarios=3, covered=3/4 |
| G-TDD-01 | TDD | pass | 15 | tasks=4 |
| G-TRACE-01 | SDD | warn | 20 | coverage=1.0, code_files=4 |
| G-ORACLE-01 | Oracle | pass | 5 | files=4, agent_writable=False |
| G-MUT-01 | Oracle | pass | 120 | score=1.0 (6/6), threshold=0.9 |
| G-COST-01 | Cost | pass | 3 | T0=10s T1=70s T2=209s |
| G-COST-02 | Cost | pass | 2 | T0=10s T1=70s T2=209s |
| G-REVIEW-01 | Human | pass | 10 | accepted=3, manifest_sha=d3c45f824e68… |

## 发现

| ID | 来源 | 门禁 | 严重度 | 风险 | 标题 | 负责人 |
|---|---|---|---|---|---|---|
| F-001 | gate | G-BDD-01 | warn | 中 | REQ-004 没有 Gherkin 场景 | qa-owner |
| F-002 | gate | G-TRACE-01 | warn | 低 | 代码文件未被任务追踪：src/coupon_clock.py | impl-owner |
| F-003 | gate | G-TRACE-01 | warn | 低 | 代码文件未被任务追踪：tests/test_coupon.py | impl-owner |
| F-004 | gate | G-TRACE-01 | warn | 低 | 代码文件未被任务追踪：features/steps.py | impl-owner |
| F-005 | workbook | SHEET | fail | 中 | 00_总览 标题行不符 | delivery-lead |
| F-006 | workbook | SHEET | fail | 中 | 04_变更包盘点 第 4 行与账本不一致 | spec-owner |
| F-007 | workbook | SHEET | fail | 中 | 07_成本与风险 第 8 行与账本不一致 | delivery-lead |
| F-008 | workbook | SHEET | fail | 中 | 07_成本与风险 第 9 行与账本不一致 | delivery-lead |
| F-009 | workbook | SHEET | fail | 中 | delivery-lead 代行标记不在字典内 | delivery-lead |
| F-010 | workbook | SHEET | fail | 中 | 追踪完整率 当前值等于目标值，可能把目标写成已达成 | delivery-lead |
| F-011 | workbook | SHEET | fail | 中 | 规范级别 当前值等于目标值，可能把目标写成已达成 | delivery-lead |

## 工作表

| Sheet | 检查 | 失败 | 警告 |
|---|---|---|---|
| 00_总览 | 15 | 1 | 0 |
| 01_方法栈 | 56 | 0 | 0 |
| 02_门禁矩阵 | 154 | 0 | 0 |
| 03_分级规则 | 43 | 0 | 0 |
| 04_变更包盘点 | 42 | 1 | 0 |
| 05_追踪链 | 46 | 0 | 0 |
| 06_真值Oracle与变异 | 63 | 0 | 0 |
| 07_成本与风险 | 56 | 2 | 0 |
| 08_落地路线图 | 36 | 0 | 0 |
| 09_问题台账 | 66 | 0 | 0 |
| 10_角色与权限 | 52 | 1 | 0 |
| 11_指标与证据 | 59 | 2 | 0 |
| 12_字典与规则 | 75 | 0 | 0 |

工作簿 sha256：`4c628baff970acabe14f2eef102145e2963d4f0209e5c63e68c77ff4f445e68e`

# Gate Policy

## 分级（blast radius）

| 分级 | 触发 | 必需门禁 | 预算 | 人工签核 |
|---|---|---|---|---|
| T0 trivial | 纯文档/格式，≤2 文件且 ≤30 行 | META、TIER、SPEC-L1、COST-01/02 | 60s | 否 |
| T1 scoped | 单上下文行为变更，≤10 文件且 ≤300 行 | T0 + SPEC-L2、DDD、BDD、TDD、TRACE | 300s | 否 |
| T2 critical | 资金/权限/隐私/迁移/API 契约/受保护真值，或超出 T1 上限 | T1 + SPEC-L3、ORACLE、MUT、REVIEW | 900s | 是 |

规则：

- `compute_tier()` 从 `files/diff_lines/signals` 计算最小可接受分级；`declared_tier` 低于它即 `G-TIER-01` 失败。
- 命中 `protected_paths`（`oracle/`、`config/truth-oracle.json`、`decisions/`）或 `protected_signals`（money/auth/pii/migration/api_contract/schema/oracle）一律 T2，不可降级。
- 分级越高不是越“正确”，而是成本更高；能用一句话说清的 diff 不应走 T2。

## 14 道门禁

| ID | 层 | 分级 | 成本 | 阻断 | 检查 | 防止的真实失败 |
|---|---|---|---|---|---|---|
| G-META-01 | VIBE | 全部 | 1s | 是 | manifest 必填字段 | 范围/负责人不明，回滚找不到边界 |
| G-TIER-01 | VIBE | 全部 | 2s | 是 | 声明 ≥ 计算；受保护信号强制 T2 | 高风险变更被降级跳过门禁 |
| G-SPEC-L1 | SDD | 全部 | 2s | 是 | intent/scope/non_goals/acceptance | 一句 prompt 开工，需求漂移 |
| G-SPEC-L2 | SDD | T1/T2 | 5s | 是 | 每 REQ 有 story/acceptance/edge_cases | AI 隐性假设未显式化 |
| G-SPEC-L3 | SDD | T2 | 4s | 是 | NFR + 规范版本 + 变更入口 | 只验功能不验非功能；规范锁死 |
| G-DDD-01 | DDD | T1/T2 | 8s | 是 | 上下文/统一语言/不变量 | 跨上下文同名异义 |
| G-BDD-01 | BDD | T1/T2 | 12s | 是 | 场景↔测试映射；step 是代码 | 验收场景被对话总结掉 |
| G-TDD-01 | TDD | T1/T2 | 15s | 是 | RED 早于 GREEN；测试哈希一致 | 删弱测试 / 同轮拟合 |
| G-TRACE-01 | SDD | T1/T2 | 20s | 是 | REQ→决策→任务→代码→测试 | 代码来历不明，无法定位重跑范围 |
| G-ORACLE-01 | Oracle | T2 | 5s | 是 | 真值哈希未漂移；未写 oracle/ | 同源共错 |
| G-MUT-01 | Oracle | T2 | 120s | 是 | 变异分数 ≥0.90（存活需 waiver） | 测试陪实现演戏 |
| G-COST-01 | Cost | 全部 | 3s | 是 | 分级总成本 ≤ 预算 | 门禁拖垮流水线，团队绕过 |
| G-COST-02 | Cost | 全部 | 2s | 是 | 每条门禁有非空且不重复的 prevents | 方法论剧场 |
| G-REVIEW-01 | Human | T2 | 10s | 是 | accepted 决策 + manifest 哈希绑定 | 高风险变更无人签核 |

## 判定与退出码

- 单道门禁：有 `fail` → fail；仅有 `warn` → warn；否则 pass。
- 变更包：所有必需门禁中最差状态。T2 的 fail 意味着 `blocked`。
- 审计：`overall = worst(toolkit, package)`；CLI 退出码 `0=PASS`、`1=WARN`、`2=FAIL`。
- CI 直接使用该退出码（`.github/workflows/ci.yml`）：非 0 即构建失败，且禁止 `continue-on-error`。
- `main` 的 Ruleset 由 `scripts/branch_protection.py` 管理（PR + 必需检查 + 禁强推/删除）。私有免费账户暂不支持，见 `reports/branch-protection.json` 与 A-003。
- `skip` 只出现在“该分级未启用”的门禁，不计入通过率，也不隐藏。

## 成本与价值

- 预算：T0 60s / T1 300s / T2 900s；当前实际 10s / 70s / 209s。
- `G-COST-02` 拒绝两类门禁：无 `prevents`、`prevents` 与其他门禁重复。复制粘贴的“通用理由”会被判失败。
- 判断标准（PDF p6）：**一道门禁只有在能防止一次真实失败、或提供值得其延迟的证据时才保留**。新增门禁请在 PR 描述里写出它防止的具体失败与一次真实案例。

## 新增门禁 checklist

1. `config/gates.json` 增加条目：`id/layer/tiers/check/evidence/module/cost_seconds/blocking/prevents`。
2. `config/tiers.json` 把它加入对应分级的 `required_gates`。
3. `src/vibe_delivery/gates.py` 实现 `gate_xxx(ctx)`，返回 `GateResult`；`package.GATE_FUNCS` 注册。
4. `GATE_ORDER` 加到合适位置（快反馈在前、慢检查在后）。
5. 至少一个测试覆盖“通过”和“失败”两种路径。
6. 重跑 `build_workbook` + `audit`，确认 `02_门禁矩阵` 与账本一致。

## 误报与豁免

- 等价变异体：在 `config/mutation.json` 给该变异体登记 `waiver` 与理由，门禁不把带 waiver 的存活算作 fail；**不得**通过调低阈值来通过。
- 门禁 bug 导致误报：修门禁并补测试，不允许手工改账本或把 fail 改成 warn。
- 豁免必须有 owner 与到期时间（写入 `09_问题台账` 或决策记录）。

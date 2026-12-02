# 试点报告 · AI novel（A-002）

日期：2026-12-01　｜　对象：`D:\AI novel`　｜　方式：**只读评估**（未修改目标仓库）

## 结论

`AI novel` 目前**不具备直接接入 T2 门禁的条件**：最近一次提交被计算为 T2，但 9 类结构化产物 0 存在，治理状态已过期 2000+ 小时，且无 CI。这属于预期——项目此前没有按 SDD/BDD/TDD 记账，不等于项目质量差。

建议不要“全仓改造”，而是选一个**小变更**（例如 `candidate_version_archive` 的下一次迭代）按 T2 走一遍完整流程，用一次真实变更测量成本，再决定是否扩面。

本报告已用影子包完成该流程的门禁侧验证（14/14、6/6、0.06s），剩下的成本在“把规范与证据落进目标仓库”，不在门禁本身。

## 目标画像

| 项 | 事实 |
|---|---|
| HEAD | `811b887` feat(nd260830): candidate draft version archive, compare and restore |
| 最近提交规模 | 211 文件 / +9602 / −12 → **T2**（文件数与行数均超 T1 上限） |
| 仓库规模 | 5,787 文件（不含 .git/node_modules），TS/JS 为主，含 617 个 docx、391 个 py |
| 测试 | Python 测试文件 120 个、JS/TS 测试 244 个 |
| CI | 无 `.github/workflows` |
| 治理文档 | README / AGENTS / CHECKLIST / STATUS 齐全 |
| 治理状态 | `warn`，生成于 2026-09-07，距今 **2059.7h**，TTL 24h → **过期** |
| 结构化产物 | **0/9**（spec/ddd/tasks/trace/tdd/oracle/truth_registry/features/decisions 全缺） |

## 实测验证（只读运行目标测试）

| 命令（cwd=`build/scripts`） | 结果 | 耗时 |
|---|---|---|
| `python test_agent_governance.py` | `agent_governance=PASS` | 257 ms |
| `python test_candidate_version_archive.py` | `candidate_version_archive=PASS` | 365 ms |

说明：两者均使用临时目录，未写入正式稿件或 canon；可作为“测试可执行”的证据，但不等于全链路验收。

## 门禁就绪度

| 维度 | 现状 | 接入所需 |
|---|---|---|
| 变更清单 | 无 manifest | 按 `examples/CHG-2026-001-coupon/manifest.json` 建档 |
| SDD 规范 | 只有 README/设计文档 | `spec.json`（L3：intent/scope/non_goals/acceptance/NFR/change_entry） |
| DDD | 有 `docs/system/architecture.md` | `ddd.json`：限界上下文、统一语言、不变量 |
| BDD | 无 `.feature` | 关键验收 3–5 个 Gherkin 场景 + 代码 step |
| TDD | 有测试，但无红绿证据 | RED→GREEN 记录与测试哈希 |
| 追踪 | 无 | REQ→决策→任务→代码→测试的 `trace.json` |
| 真值 | 无 | 业务决策表/契约/黄金样本 + 哈希登记 |
| 变异 | 无 | 至少覆盖资金/状态类规则 |
| 签核 | 无 decisions | T2 变更的 accepted 决策记录 |

## 采纳补丁（AI novel 仓库，仅新增文件）

分支 `pilot/gate-adoption`（基于 `811b887`），三个提交 `6d0c367`、`f0f3668`、`6f4ef12`，**共 17 个新增文件 / 714 行，0 删除，未修改业务实现**。

已通过 [PR #1](https://github.com/SwainLeung/ai-novel/pull/1) 合入 `main`（`47b139f`）；随后 [PR #2](https://github.com/SwainLeung/ai-novel/pull/2)（`b4b17f7`）以真实 RED→GREEN 关闭 GAP-001，并新增 CI。

| 新增 | 内容 |
|---|---|
| `build/scripts/test_candidate_archive_contract.py` | 黑盒契约测试（8 项） |
| `governance/changes/PILOT-AINOVEL-001/spec.json` | L2 规范：4 条 REQ（含 REQ-004 章节一致性） |
| `.../ddd.json` | `novel.candidate-archive` 上下文与不变量 |
| `.../features/candidate-archive.feature` + `steps.py` | 5 个 Gherkin 场景（无 xfail） |
| `.../tasks.json` + `trace.json` | 4 个任务 / 4 条链路，全部 covered |
| `.../README.md` | 补丁范围、缺口与关闭方式 |

实测：

```text
Ran 8 tests in 0.28s
OK                           # 8 pass（GAP-001 + REQ-004 已修复）
```

GAP-001 已按真实 TDD 修复：先移除 `expectedFailure` 得到 RED（baseline 恢复成功），再在 `restore_candidate_draft` 拒绝 `baseline` 并抛 `PermissionError`，测试转 GREEN；`evidence/tdd.json` 记录 09:44:02Z→09:44:03Z 的红绿，另 REQ-004（跨章节混入）也走真实红绿（11:54:56→11:54:58）；其余 6 项仍为 retrofit。

就绪度：采纳包 **9/9**，变异测试 **7/7 = 1.0**（阈值 0.90，临时副本）；CI 已新增，PR/主分支共四次运行均成功。

证据：`reports/pilot/ai-novel/transplant.json`。

## 仓库状态与分支保护

- `ai-novel` 已转为 **public**（经所有者确认；公开前检查：无密钥/.env，2,580 文件约 70 MB）。
- `main` Ruleset `main-protection`（id `28563594`）生效：必须 PR、必需检查 `candidate-archive / governance`、禁强推/删除，无绕过角色。
- 直推验证：`git push origin HEAD:main` 被拒（GH013）；[PR #4](https://github.com/SwainLeung/ai-novel/pull/4) 检查通过后合入（`4fc8e18`）。

## 回滚演练与 GAP-002 例外

- 演练：临时恢复修复前实现，契约测试立即 **FAILED (failures=1, errors=1)**；恢复当前实现后 **8 tests OK**，约 1 秒，工作区无改动。说明回滚不会绕过测试。
- GAP-002（6 项历史 retrofit）经 `DECISION-2026-12-02-RETROFIT-EXCEPTION` 接受为历史例外，2027-01-31 复核；新变更必须真实 RED→GREEN。证据：[ROLLBACK-DRILL.md](https://github.com/SwainLeung/ai-novel/blob/main/governance/changes/PILOT-AINOVEL-001/ROLLBACK-DRILL.md)。

## 影子 T2 包实测（PILOT-AINOVEL-001）

为验证“这套门禁能否承载该模块”，在不修改 AI novel 目标仓库的前提下，针对 `candidate_version_archive` 的“版本号 / 恢复权限 / 版本对比”三个边界建立影子包 `examples/PILOT-AINOVEL-001-candidate-archive/`（最小参考实现，非目标仓库代码副本）。

| 项 | 结果 |
|---|---|
| 分级 | 声明 T2 / 计算 T2（命中 `schema`） |
| 门禁 | **14/14 通过**（含 ORACLE、MUT、REVIEW） |
| 变异 | **6/6 杀死，分数 1.0**（阈值 0.90） |
| 实际耗时 | 门禁 **0.06s**；人工设计 spec/DDD/Gherkin/证据约 1.5h |
| 产物 | spec L3、3 REQ、3 场景、3 任务、3 链路、4 份真值、签核记录 |
| 误报/人工接管 | 0 / 0（首次即通过） |
| 回滚 | 影子包不触达目标仓库，不适用 |

证据：`reports/pilot/ai-novel/gate-run.json`、`metrics.json`、`examples/PILOT-AINOVEL-001-candidate-archive/`。

**注意**：影子包通过不等于 AI novel 已接入。目标仓库仍是 0/9 结构化产物；真实采纳时需把 spec/场景/证据移植进去，并用真实实现替换影子 `src/archive_rules.py`。

## 建议的首个变更（范围要小）

- 候选：`build/scripts/candidate_version_archive.py` 的下一次小迭代（版本对比的边界/错误处理）。
- 不要选：卷章生成、canon 写入、发布链路——影响面大且难回滚。
- 预计投入：首次 1–2 人日（补规范/场景/证据），第二次起 2–4 小时。

## 成本与风险

- 已知成本：本评估脚本 25.6s（扫描 5,787 文件）；目标两项测试 <1s。
- 主要风险：治理状态过期、无 CI、产物缺失；这些会让 `G-SPEC-*`、`G-BDD-01`、`G-TDD-01`、`G-TRACE-01` 全部失败。
- 不建议：为了“一次通过”而批量生成空 spec/空场景——那会直接触发 `G-COST-02` 的方法论剧场判定。

## 下一步

1. 在 `AI novel` 选一个真实小变更，建 `manifest.json` 并跑 `python scripts\classify.py` 确认分级。
2. 按 `docs/PILOT-PLAN.md` D2–D10 补齐 spec/ddd/feature/trace/tdd。
3. 用 `python scripts\pilot_audit.py --root "D:\AI novel" --id ai-novel` 复测就绪度。
4. 记录耗时/误报/人工接管，回填 `07_成本与风险` 与 `11_指标与证据`。

## 证据

- `reports/pilot/ai-novel/readiness.json`
- `reports/pilot/ai-novel/readiness.md`
- 本文件

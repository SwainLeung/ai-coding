# Checklist

项目工作队列。`done` 必须有可解析的证据路径；`pending/in_progress` 必须写下一动作。例行 `audit` 不新增条目。

| ID | 任务 | 负责人 | 状态 | 依赖 | 退出标准 | 证据 | 下一动作 |
|---|---|---|---|---|---|---|---|
| VD-000 | 从 PDF 拆出五层方法栈与门禁清单 | delivery-lead | done | - | 5 层职责/产物/越界项 + 14 道门禁 + 3 级 blast radius | `data/source/vibecoding-method-stack.md`, `config/method-stack.json`, `config/gates.json`, `config/tiers.json` | - |
| VD-001 | 建立治理骨架（README/AGENTS/CHECKLIST/STATUS/CHANGELOG/SECURITY） | delivery-lead | done | VD-000 | 四件套职责分离，STATUS 合 schema | `README.md`, `AGENTS.md`, `STATUS.json` | - |
| VD-002 | 实现 14 道门禁引擎 | impl-owner | done | VD-000 | 每道门禁可独立运行，findings 带 owner/证据 | `src/vibe_delivery/gates.py` | - |
| VD-003 | 实现源码级变异测试运行器 | impl-owner | done | VD-002 | 6 个变异体逐个跑测试，区分 killed/survived/error | `src/vibe_delivery/mutation.py`, `config/mutation.json` | - |
| VD-004 | 装配示例 T2 变更包（含真值包与 TDD 证据） | impl-owner | done | VD-002 | spec/ddd/feature/tasks/trace/tdd/oracle 齐全，哈希封存 | `examples/CHG-2026-001-coupon/`, `config/truth-oracle.json` | - |
| VD-005 | 13 Sheet Excel 盘点 + 一 Sheet 一 auditor | delivery-lead | done | VD-002, VD-004 | builder 可重建 13 Sheet；816 项结构检查 0 失败 | `artifacts/VIBE_DELIVERY_方法栈门禁盘点.xlsx`, `src/vibe_delivery/auditors/` | - |
| VD-006 | 账本/STATUS/dashboard/reconciliation 联动 | delivery-lead | done | VD-005 | ledger.json/md、STATUS、dashboard.html、reconciliation 同步生成 | `reports/audit/latest.json`, `STATUS.json`, `dashboard.html` | - |
| VD-007 | 确定性测试 38 项 | impl-owner | done | VD-006 | `python -m unittest discover -s tests` 全绿 | `tests/` | - |
| VD-008 | 登记治理私有 registry | delivery-lead | done | VD-006 | `vibe-delivery` 出现在 project-roots.local.json（44 项） | `reports/governance-registration.json` | - |
| VD-009 | 治理启动上下文 + Manager 路由证据 | delivery-lead | done | VD-008 | preflight ready；adapter prepare 记录 task/decisions | `reports/evidence/startup-context.json`, `reports/manager-route.json` | - |
| VD-010 | 回滚基线包 + manifest | delivery-lead | done | VD-007 | 基线 zip 与 manifest 哈希可验证 | `rollback/ROLLBACK-MANIFEST.json` | - |
| VD-016 | 治理契约自检 15 项 | delivery-lead | done | VD-009, VD-010 | registry/schema/证据/新鲜度/回滚/路由全部 pass | `reports/governance-conformance.json` | - |
| VD-011 | 杀死 MUT-06：补“注册 7 天内但有支付订单”测试 | impl-owner | done | VD-007 | 变异分数 6/6 = 1.0，`G-MUT-01` 通过 | `examples/CHG-2026-001-coupon/tests/test_coupon.py`, 新账本 run | - |
| VD-012 | 为 REQ-004 补 Gherkin 场景与 step 映射 | qa-owner | done | VD-011 | 4/4 REQ 有场景，`G-BDD-01` 通过 | `features/coupon.feature`, `features/steps.py` | - |
| VD-013 | 把 `coupon_clock.py` 挂到任务 | impl-owner | done | VD-011 | TASK-05 追踪时钟适配器，`G-TRACE-01` 无孤儿 | `tasks.json`, `trace.json` | - |
| VD-017 | 重封 TDD/真值证据并复跑门禁 | impl-owner | done | VD-011, VD-012, VD-013 | 14/14 门禁通过，`STATUS.status=pass` | `config/truth-oracle.json`, `examples/CHG-2026-001-coupon/evidence/tdd.json`, `reports/audit/latest.json` | - |
| VD-014 | 门禁接入 CI | delivery-lead | done | VD-011 | Actions run 46597361293 success；audit 退出码即构建结果 | `.github/workflows/ci.yml`, [run](https://github.com/SwainLeung/ai-coding/actions/runs/46597361293) | - |
| VD-015 | 真实项目试点并记录误报/等待时间 | delivery-lead | done | VD-014 | 两次真实 TDD、8 测试/7 变异、CI+Ruleset、回滚演练；误报 0 | `reports/pilot/ai-novel/PILOT-REPORT.md` | - |
| VD-019 | 评估并尝试启用 main 分支保护 | delivery-lead | done | VD-014 | 私有阶段 API 403 记录为 A-003；转 public 后由 VD-023 启用 | `scripts/branch_protection.py`, `reports/branch-protection.json` | - |
| VD-020 | 分级夹具与 CI 加固 | impl-owner | done | VD-019 | T0 夹具 5 门禁/10s 通过；降级反例被 `G-TIER-01` 阻断；Actions 升 v7；38 项测试 | `examples/CHG-2026-002-docs/`, `examples/CHG-2026-003-downgrade/`, `tests/test_fixtures.py`, `.github/workflows/ci.yml` | - |
| VD-021 | T1 夹具 + 三级矩阵纳入 CI | impl-owner | done | VD-020 | CHG-2026-004：10 门禁/70s 通过；`audit_fixtures.py` 断言行数/成本/跳过项 | `examples/CHG-2026-004-t1-readingtime/`, `scripts/audit_fixtures.py`, `reports/fixture-matrix.json` | - |
| VD-022 | AI novel 只读试点评估 | delivery-lead | done | VD-021 | T2 判定、0/9 产物、STATUS 过期、测试可执行（2 项 PASS） | `reports/pilot/ai-novel/readiness.json`, `PILOT-REPORT.md` | 选中首个真实小变更 |
| VD-023 | 转 public 后启用 main Ruleset 并 PR 验证 | delivery-lead | done | VD-022 | Ruleset 生效；直推被拒；PR #1 检查通过后合入 | `reports/branch-protection.json`, `reports/ruleset-pr-proof.md` | - |
| VD-024 | AI novel 影子 T2 包（不改目标仓库） | delivery-lead | done | VD-022 | 14/14 门禁、变异 6/6、0.06s；包级真值/变异配置 | `examples/PILOT-AINOVEL-001-candidate-archive/`, `reports/pilot/ai-novel/gate-run.json`, `metrics.json` | 移植进 AI novel 真实变更 |
| VD-025 | AI novel 采纳补丁（仅新增 spec/feature/tests） | delivery-lead | done | VD-024 | 分支 pilot/gate-adoption：17 文件/714 行、0 删除；7 测试 6 pass+1 xfail；GAP-001 记录 | `D:\AI novel\governance\changes\PILOT-AINOVEL-001/`, `reports/pilot/ai-novel/transplant.json` | 修 GAP-001 并转硬断言 |
| VD-026 | 采纳包补齐 oracle/mutants/tdd/decisions（9/9） | delivery-lead | done | VD-025 | 4 份真值+登记；变异 5/5=1.0；retrofit tdd 显式标记 | `D:\AI novel\governance\changes\PILOT-AINOVEL-001\oracle\`, `mutants.json`, `reports/pilot/ai-novel/metrics.json` | 下次真实变更补 RED→GREEN |
| VD-027 | AI novel PR #1 合并并复核 | delivery-lead | done | VD-026 | squash 47b139f；合并后 7 测试 6 pass+1 xfail；实现无 diff | `https://github.com/SwainLeung/ai-novel/pull/1`, `reports/pilot/ai-novel/transplant.json` | 修 GAP-001 |
| VD-028 | GAP-001 真实 TDD 修复 | delivery-lead | done | VD-027 | RED 09:44:02Z → GREEN 09:44:03Z；7/7；变异 6/6；PR #2 合入 b4b17f7 | `https://github.com/SwainLeung/ai-novel/pull/2`, `reports/pilot/ai-novel/transplant.json` | - |
| VD-029 | AI novel 最小 CI | delivery-lead | done | VD-028 | tests.yml 跑 4 个测试脚本；PR/main 两次运行成功 | `.github/workflows/tests.yml`, `reports/pilot/ai-novel/transplant.json` | 分支保护待计划升级 |
| VD-030 | AI novel 分支保护评估 | delivery-lead | done | VD-029 | 私有 + 免费，Ruleset API 403；CI 会失败但 main 仍可直推 | `reports/pilot/ai-novel/protection.json` | 升级 Pro 或转 public |
| VD-031 | REQ-004 跨章节守卫（第二次真实 TDD） | delivery-lead | done | VD-030 | RED 11:54:56Z → GREEN 11:54:58Z；8/8 测试；变异 7/7；PR #3 合入 2c2095b | `https://github.com/SwainLeung/ai-novel/pull/3`, `reports/pilot/ai-novel/transplant.json` | 继续补历史 retrofit |
| VD-032 | AI novel 转 public 并启用 Ruleset | delivery-lead | done | VD-031 | Ruleset 28563594 生效；直推 GH013 拒绝；PR #4 检查通过后合入 4fc8e18 | `reports/pilot/ai-novel/protection.json` | - |
| VD-033 | GAP-002 例外与回滚演练 | delivery-lead | done | VD-032 | 决策接受 6 项 retrofit；演练：旧实现 1 fail+1 error，恢复后 8 pass | `decisions/DECISION-2026-12-02-RETROFIT-EXCEPTION.json`, `ROLLBACK-DRILL.md` | 2027-01-31 复核 |
| VD-034 | 关闭试点 A-002 | delivery-lead | done | VD-033 | 指标齐全、误报 0、回滚 1s、Ruleset 生效 | `reports/pilot/ai-novel/PILOT-REPORT.md` | 按需扩面 |
| VD-035 | 第二项目上架脚手架 | delivery-lead | done | VD-034 | dry-run/写入/拒绝覆盖/不碰业务文件；4 项测试；文档 ONBOARDING.md | `scripts/onboard_project.py`, `docs/ONBOARDING.md`, `tests/test_onboard.py` | 选目标项目 |
| VD-036 | 第二试点候选评估（SSOT） | delivery-lead | done | VD-035 | T1；9 tests 0.113s；guard/report clean；0/9 产物；dry-run 未写入 | `reports/pilot/ssot/ASSESSMENT.md`, `readiness.json` | 授权后写 PILOT-SSOT-001 |
| VD-037 | SSOT 真实 TDD 与 T1 治理包 | delivery-lead | done | VD-036 | RED 12:34:31Z → GREEN 12:34:41Z；10/10 tests；PR #1 合入 a034d10 | `https://github.com/SwainLeung/SSOT/pull/1`, `reports/pilot/ssot/transplant.json` | - |
| VD-038 | SSOT 转 public 后启用 Ruleset | delivery-lead | done | VD-037 | ruleset 28565722；必需检查 test；直推 GH013 拒绝；PR #2 合入 df063ea | `reports/pilot/ssot/transplant.json` | - |
| VD-039 | 盘点纳入 AI novel / SSOT 两个试点 | delivery-lead | done | VD-038 | 04 三行、07/11 增行；832 项检查；43 tests | `artifacts/VIBE_DELIVERY_方法栈门禁盘点.xlsx`, `src/vibe_delivery/inventory.py` | - |
| VD-040 | 试点成本基线估算器 | delivery-lead | done | VD-039 | SSOT T1 1.0h/0.125s 入配置；估算器 5 项测试；脚手架附带估算 | `config/estimates.json`, `scripts/estimate_change.py`, `docs/ESTIMATION.md` | 新试点后回填基线 |
| VD-041 | 估算系数校准闭环 | delivery-lead | done | VD-040 | 残差 +14.4%/+3.1%；系数 1.05；平均绝对残差 8.8%；3 项测试 | `scripts/calibrate_estimates.py`, `tests/test_calibrate.py` | 样本 ≥3 后重跑 |
| VD-042 | Backlog 批量规划 | delivery-lead | done | VD-041 | 逐项估算+排序+合计；md 输出；4 项测试 | `scripts/plan_changes.py`, `docs/PLANNING.md` | 换真实 backlog |
| VD-043 | 第三试点候选评估（AI sites bridge） | delivery-lead | done | VD-042 | T1、44 测试、无 CI、落后 25；建议暂缓；规划 1.03h | `reports/pilot/ai-sites-bridge/ASSESSMENT.md`, `reports/planning/next-pilot.md` | 同步+加 CI 后再上架 |
| VD-044 | Ads automation 初始化 git + 私有远端 | delivery-lead | done | VD-043 | 51 文件；secrets 扫描干净；私有 repo | `reports/pilot/ads-automation/transplant.json` | - |
| VD-045 | Ads automation T1：重复库存 SKU | delivery-lead | done | VD-044 | RED 03:20:43Z → GREEN 03:20:48Z；9/9；PR #1 合入 b54137f；Ruleset 403 | `reports/pilot/ads-automation/transplant.json` | 升级 Pro/转 public 后启用保护 |
| VD-046 | 第三个估算基线 + T1 区间校准 | delivery-lead | done | VD-045 | ADS-T1 0.5h/0.011s；样本 3；T1 ±60%；建议 0.977 暂不采用 | `config/estimates.json`, `docs/ESTIMATION.md` | 样本 ≥5 后重估 |
| VD-047 | Ads 方法栈罗盘 + 自检 | delivery-lead | done | VD-046 | METHOD-STACK + 31 项自检；CI 接入；PR #2 合入 15d173b | `https://github.com/SwainLeung/ads-automation/pull/2` | BDD 可执行化 |
| VD-048 | 修复 CRLF/LF 哈希不一致 | delivery-lead | done | VD-047 | 自检归一化哈希 + 证据更新 + .gitattributes；PR #3 合入 7fc16d3 | `https://github.com/SwainLeung/ads-automation/pull/3` | - |
| VD-049 | Ads 无 CLI 的 SDD 部署评估 | delivery-lead | done | VD-048 | 官方 CLI 缺失但 uv 可用；方法可等价、工具部署不可宣称 | `docs/SDD-DEPLOYMENT.md` | 可选安装 specify |
| VD-050 | Ads SDD 产物与机检 | delivery-lead | done | VD-049 | constitution + specs/001；sdd_check 20；11 tests；PR #4 合入 d7a8679 | `https://github.com/SwainLeung/ads-automation/pull/4` | 迁移官方 CLI / 补 BDD steps |
| VD-051 | Spec Kit 联合评估与跨仓检查 | delivery-lead | done | VD-050 | CLI 1.4.7 安装；ai-coding 暂不 init；双轨方案；joint check PASS；93 tests | `docs/SPEC-KIT-ASSESSMENT.md`, `scripts/sdd_joint_check.py` | 需要时再 init |
| VD-052 | Spec Kit 复用启动包 | delivery-lead | done | VD-051 | 模板 7 件 + bootstrap（dry-run/不覆盖）+ 4 tests；文档 | `templates/spec-kit/`, `scripts/bootstrap_spec_kit.py`, `docs/SPEC-KIT-ADOPTION.md` | 选新项目试跑 |
| VD-053 | 其他项目 init + bootstrap | delivery-lead | pending | VD-052 | 新项目按 S3 流程接入；预计 0.5–1 天 | `docs/SPEC-KIT-ADOPTION.md` | 指定目标项目 |
| VD-054 | ai-coding 自身 init | delivery-lead | pending | VD-053 | 暂缓；需先建 FR↔REQ 双轨桥接 | `docs/SPEC-KIT-ASSESSMENT.md` | 产品发现需求出现 |
| VD-055 | 一键方法栈赋能 | delivery-lead | done | VD-054 | 注入 SDD/DDD/BDD/TDD + 检查器 + CI；dry-run/不覆盖；4 tests | `scripts/enable_method_stack.py`, `docs/ONE-CLICK-ENABLE.md` | 选新项目试跑 |
| VD-056 | 新项目一键赋能验证 | delivery-lead | pending | VD-055 | 按 S3b 在一个真实项目执行并回填指标 | `docs/ONE-CLICK-ENABLE.md` | 指定目标项目 |
| VD-057 | S3b：HTML-PPT 一键赋能验证 | delivery-lead | done | VD-056 | 12 类产物；3 tests；RED 06:52:58Z → GREEN 06:53:04Z；PR #1 合入 2d68296 | `reports/pilot/htmlppt/transplant.json` | - |
| VD-058 | HTML-PPT 纳入盘点 | delivery-lead | done | VD-057 | 04 五行；859 checks；Ruleset 403 已记录 | `reports/pilot/htmlppt/protection.json` | 升级 Pro/public 后启用保护 |
| VD-059 | BDD 场景可执行（bdd_run） | delivery-lead | done | VD-058 | 按 @test 绑定 unittest；模板跳过；2 项测试；CI 接入 | `templates/method-stack/bdd_run.py` | 可选 steps DSL |
| VD-060 | BDD 在 HTML/Ads 落地 | delivery-lead | done | VD-059 | HTML 2/2、Ads 1/1 scenarios；两仓 CI 通过 | `https://github.com/SwainLeung/HTML-PPT/pull/2`, `https://github.com/SwainLeung/ads-automation/pull/5` | 扩展到更多项目 |
| VD-061 | 首个真实 T2（Ads 资金配置） | delivery-lead | done | VD-060 | RED 06:49:09Z → GREEN 06:49:17Z；13 tests；变异 3/3；oracle 4 | `reports/pilot/ads-002/transplant.json` | - |
| VD-062 | T2 纳入盘点 | delivery-lead | done | VD-061 | 04 六行；870 checks；Ruleset 403 记录 | `reports/pilot/ads-002/metrics.json` | 保护待 Pro/public |
| VD-063 | Ads 转 public 并启用 Ruleset | delivery-lead | done | VD-062 | ruleset 28733621；必需 test；直推 GH013；PR #7 合入 04a035a | `reports/pilot/ads-automation/protection.json` | - |
| VD-064 | HTML-PPT 转 public 并启用 Ruleset | delivery-lead | done | VD-063 | ruleset 29781403；必需 checks；直推 GH013；PR #3 合入 ee2eb6a | `reports/pilot/htmlppt/protection.json` | - |
| VD-065 | 五模型映射文档（PDM+TDM 定位） | delivery-lead | done | VD-064 | 逐项映射/边界/决策树；不实现 UAM/ICCM 执行模式 | `docs/MODEL-MAPPING.md` | - |
| VD-066 | CEM 轻量上下文索引 | delivery-lead | done | VD-065 | 60 条索引；关键词查询；3 项测试 | `src/vibe_delivery/context_index.py`, `reports/context-index.json` | 未来可接向量检索 |
| VD-067 | UAM→PDM/TDM 迁移示例 | delivery-lead | done | VD-066 | 迁移动作表 + CHG-2026-001 前后对比（8 tests/14 gates/6/6） | `docs/MIGRATION-UAM-TO-PDM-TDM.md` | - |
| VD-068 | 插件宿主（生命周期/服务/工具） | delivery-lead | done | VD-067 | manifest+apply/dispose；enable/disable/reload；工具 Schema 校验；7 项测试 | `src/vibe_delivery/plugin_host.py`, `docs/PLUGIN-ARCHITECTURE.md` | 安装/热重载/沙箱 |
| VD-069 | 内置插件三件套 | delivery-lead | done | VD-068 | estimator/context-index/planner；服务依赖；5 个工具 | `plugins/`, `config/plugins.json` | 第三方插件来源校验 |
| VD-070 | 实操：工具协同调用 | delivery-lead | done | VD-069 | contextual_estimate 返回估算+上下文；停用 planner 工具 5→4→5 | `scripts/plugin_cli.py` | - |
| VD-071 | 插件文件监听热重载 | delivery-lead | done | VD-070 | fingerprint/reload_if_changed/watch；CLI watch；测试覆盖 | `src/vibe_delivery/plugin_host.py` | inotify/HMR |
| VD-072 | 工具级审批记录 | delivery-lead | done | VD-071 | write 工具需 approver+reason；approved/denied/error 落 jsonl；maintenance 写工具 | `reports/plugin-approvals.jsonl` | 审批 UI/策略 |
| VD-073 | 插件签名与来源校验 | delivery-lead | done | VD-072 | Ed25519 plugin.sig；trust 配置 require_signature/public_keys/allowed_sources；sign_plugin.py | `config/plugin-trust.json` | 密钥轮换/吊销 |
| VD-074 | 门禁阶段化检查点 | delivery-lead | done | VD-073 | spec 6 / test 9 / verify 14；spec/test 跳过变异/oracle；4 项测试 | `src/vibe_delivery/package.py`, `docs/GATE-PHASES.md` | 跨阶段缓存 |
| VD-075 | gate_checkpoint 模型工具 + 去重 | delivery-lead | done | VD-074 | governance 插件；精简输出；5 秒输入哈希去重；2 项测试 | `plugins/governance/`, `AGENTS.md` | DSH hook 自动触发 |
| VD-076 | 进程内上下文缓存 | delivery-lead | done | VD-075 | load_context_cached 文件哈希+深拷贝；不缓存门禁结果；2 项测试 | `src/vibe_delivery/package.py` | 大仓库再评估磁盘缓存 |
| VD-077 | 插件准入 lint + policy | delivery-lead | done | VD-076 | 红线/manifest/工具≤3/来源签名/运行时一致性；CI 接入；5 项测试 | `plugins/plugin-policy.json`, `scripts/plugin_admission.py`, `docs/PLUGIN-ADMISSION.md` | 第三方市场/沙箱 |

| VD-078 | 本地 CLI 插件模板/生成器/检查器 | delivery-lead | done | VD-077 | `kind=local-cli`；output_contract；SDD/DDD/BDD/TDD 质量门禁；+4 tests | `templates/local-plugin/`, `scripts/new_plugin.py`, `scripts/local_plugin_check.py`, `docs/LOCAL-PLUGINS.md` | 更多 AI SEO 插件按模板生成 |

## 当前阻断/风险

- **无阻断**：14/14 门禁通过，`STATUS.status=pass`，`stage=verify`；最新 CI 成功。
- **试点已关闭**：AI novel 采纳包 9/9、两次真实 TDD（GAP-001/REQ-004）、8 测试/7 变异、CI + Ruleset、回滚演练；历史 6 项 retrofit 已接受为例外。
- **分支保护已生效**：Ruleset `main-protection`（PR + `candidate-archive / governance` + 禁强推/删除，无绕过角色）。
- 历史：首轮 MUT-06 存活导致 `blocked`（0.833 < 0.90），已通过补测试关闭；完整记录见 `CHANGELOG.md` 与历史 run 账本。
- 工具链：870 项结构检查 0 失败，全部测试全绿，治理契约自检 15/15。

## 下一动作

1. 按需扩面到第二个真实项目：复制 `PILOT-PLAN.md` 流程，目标是与资金/权限相关的 T1/T2 变更。
2. 所有后续改动走分支 + PR；`main` 直推会被 Ruleset 拒绝。
3. 治理状态超过 24h 后重跑 `python scripts\check_project.py` 与 `python scripts\governance_check.py`。

| VD-079 | Host pipeline + hash-bound change policy | delivery-lead | done | VD-078 | DAG sync/async/cache/artifact refs/gate；source map→self-review→approval→apply→verify；execution contract + approval hash | `src/vibe_delivery/pipeline.py`, `src/vibe_delivery/change_policy.py`, `docs/PIPELINE-ORCHESTRATOR.md`, `docs/CHANGE-POLICY.md` | 领域 verification adapter |

| VD-080 | Failure→Rule / pattern registry / verification adapter / autonomy matrix | delivery-lead | done | VD-079 | 仅提案不改 gate；registry observed→candidate；通用 command adapter；one-way 矩阵 human_required；auto_merge=false；9 tests | `src/vibe_delivery/failure_to_rule.py`, `pattern_registry.py`, `verification.py`, `autonomy.py`, `docs/FAILURE-TO-RULE.md`, `docs/VERIFICATION-ADAPTERS.md`, `docs/AUTONOMY-POLICY.md` | A6/A7/A8 暂缓；无自动合并 |

| VD-081 | P1 root Agent text reference check | delivery-lead | done | VD-080 | `check_agent_text_refs.py` 接入 check_project + CI；移除手写测试数量；P2 未运行 | `scripts/check_agent_text_refs.py`, `.github/workflows/ci.yml` | 盲法消融尚未执行 |

| VD-082 | P2 ablation condition materializer | delivery-lead | done | VD-081 | A/B/C 新目录复制；源不变；B 领域文档、C minimal AGENTS；test 覆盖 | `src/vibe_delivery/agent_text_ablation.py`, `scripts/agent_text_ablation.py`, `docs/AGENT-TEXT-ABLATION.md` | 3×3 运行与独立 judge |

| VD-083 | P2 ablation matrix + scorecard | delivery-lead | done | VD-082 | prepare-all 9 copies + score validator/median/keep rule；不伪造分数 | `scripts/agent_text_ablation.py`, `docs/AGENT-TEXT-ABLATION.md` | 实际模型运行 + 独立 judge |

| VD-084 | T1 盲法消融 pilot | delivery-lead | done | VD-083 | 9 副本全自动探针 70/70；中位 100/99/99；prefer_smaller_C；同模型盲评/无 transcript 审计，未裁剪文档 | `reports/agent-text-audit/T1-ablation/` | T2 + 独立 judge |

| VD-085 | T2 失败修复 pilot + 独立 judge 尝试 | delivery-lead | done | VD-084 | 9/9 自动探针 70；diff 相同；同模型盲评 99/99/99；Codex 连接失败；未裁剪 | `reports/agent-text-audit/T2-ablation/`, `T1-independent-judge-attempt.json` | 独立 judge 可用后复核 |

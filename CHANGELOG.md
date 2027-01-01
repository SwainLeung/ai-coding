# Changelog

## 2026-12-19 · v2.25.0 · T2 failure-repair ablation pilot + independent-judge attempt

- 执行 T2 失败修复任务的 3×3 隔离运行：9/9 自动化探针通过 70/70；所有最终 diff 字节一致；同模型盲评 29/30，中位 A/B/C = 99/99/99，预注册建议 `prefer_smaller_C`。
- T1 独立 Codex judge 尝试失败：provider 连续重连后 `stream disconnected before completion`，未产生独立分数；记录于 `reports/agent-text-audit/T1-independent-judge-attempt.json`。
- 由于独立 judge 仍不可用，**不裁剪 AGENTS/文档**；T1/T2 仅作 pilot evidence。证据在 `reports/agent-text-audit/T1-ablation/` 与 `T2-ablation/`。
- 站点改善计划和本地优先扫描发现记录在 `D:\AI coding\idea\TODO.md`；本轮未改站点、gate、config 或测试夹具。


## 2026-12-19 · v2.24.0 · T1 ablation pilot result

- 执行 T1 的 3×3 隔离运行：9 个工作副本均通过全部自动化探针（70/70）；A/B/C 中位总分 100/99/99。
- 按预注册 2 分阈值得到 `prefer_smaller_C`，但盲评是同模型独立上下文子 Agent，非独立 judge 模型；transcript 级泄露审计不可用，且仅执行 T1。
- 因此记为 `pilot_scored`，**未据此删除 AGENTS 或文档**；证据落在 `reports/agent-text-audit/T1-ablation/`。
- 建议下一步：T2 和/或真正独立 judge 模型确认后再决定裁剪。


## 2026-12-19 · v2.23.0 · P2 ablation matrix + scorecard tooling

- `agent_text_ablation.py` 新增 `prepare_all`：一次生成 A/B/C × 3 个隔离工作副本及 `ablations-workspaces.json`。
- 新增 `score_conditions` + `score` CLI：校验每条件 run 数、计算 median/range、应用预注册 2 分保留规则；不伪造运行/分数，不自动改文本。
- 新增 `docs/AGENT-TEXT-ABLATION.md` 使用说明与测试。
- P2 实际 3×3 模型运行与独立 judge 仍未执行（status 保持 preregistered_not_run）。


## 2026-12-19 · v2.22.0 · P2 ablation condition materializer

- 新增 `agent_text_ablation.py` + `scripts/agent_text_ablation.py`：生成 A/B/C 隔离条件目录；源 repo 不改；C 使用 minimal AGENTS（仅 irreducible judgment），B 仅保留领域文档；每个条件写 `ablation-condition.json`。
- 新增 `docs/AGENT-TEXT-ABLATION.md` 与测试；不运行模型/不评分/不宣称消融完成。
- P2 3×3 运行仍待独立隔离 runner + 独立 judge 条件执行。


## 2026-12-19 · v2.21.0 · P1 agent text reference mechanism

- P1: 新增 `scripts/check_agent_text_refs.py`，校验根级 Agent 指令引用的 `scripts/*.py` 路径存在；接入 `check_project.py` 与 CI。
- P1: 移除 AGENTS/README/REPORT/CHECKLIST 中会漂移的手写测试数量，保留“全部测试必须通过”的可执行事实。
- P0/A1/A2/A3/A5 保持：inventory/preregistration 只读；failure→rule 仍 proposal-only；无自动合并。
- 新增 `test_agent_text_refs.py`；测试数量由测试发现结果决定。


## 2026-12-17 · v2.20.0 · Failure→Rule / Pattern Registry / Verification Adapter / Autonomy Matrix

- A1: 新增 `failure_to_rule.py`：重复失败生成 proposal-only 规则建议；`auto_apply=false`、`requires_human_approval=true`，不改 gate/test/lint/skill/docs。
- A2: 新增 `pattern_registry.py`：确定性的 pattern registry（observed→candidate）；只观察，不采纳规则。
- A3: 新增 `verification.py` + `scripts/verify_adapter.py`：通用 command verification adapter，checks/runtime_errors/compare；不硬编码 Playwright 或外部仓库。
- A5: 新增 `autonomy.py` + `config/autonomy-policy.json` + `scripts/autonomy_check.py`：one-way/irreversible signal 与 autonomy matrix；`auto_merge_allowed=false`，T2/受保护/单向门要求人工审批。
- 明确未实施 A6/A7/A8，也未启用 dark-factory 自动合并、抽样替代 gate、自动改 gate、自动吸收 transcript、外部 SaaS 核心依赖。
- 测试 109 → **118**；新增 3 组测试。
- 文档：`docs/FAILURE-TO-RULE.md`、`docs/VERIFICATION-ADAPTERS.md`、`docs/AUTONOMY-POLICY.md`。


## 2026-12-17 · v2.19.0 · Host-level pipeline 与 hash-bound change policy

- 新增 `src/vibe_delivery/pipeline.py` 与 `scripts/pipeline_cli.py`：DAG、sync/async、线程池、依赖失败 skip、内容哈希缓存、artifact refs/sha256、compact summary、run manifest。
- 新增 `src/vibe_delivery/change_policy.py` 与 `scripts/change_policy_check.py`：source map → self-review → hash-bound approval → apply/readback → verify 的状态机与证据校验。
- 本地 CLI 模板新增 `execution` 契约；`local_plugin_check.py` 校验 mode/timeout/approval/mutation 字段并兼容 legacy。
- `PluginHost` 写工具审批支持 `args_sha256`/`approved_args_sha256` 绑定与可选过期时间，ledger 记录 approval_id 与 review bundle hash。
- 新增 pipeline/change-policy/approval 测试；独立实现，不依赖其他仓库。
- 文档：`docs/PIPELINE-ORCHESTRATOR.md`、`docs/CHANGE-POLICY.md`。


只记录真实变更（门禁、规则、契约、结构），不记录例行 audit。

## 2026-12-17 · v2.18.0 · 本地 CLI 插件脚手架与质量门禁

- 新增 `templates/local-plugin/`：本地 CLI 插件模板，内置 `kind=local-cli`、`output_contract`、`quality_gates`、`spec/spec.md`、`DOMAIN.md`、`features/*.feature`、`bdd.py`、`tests/test_plugin.py`。
- 新增 `scripts/new_plugin.py`：dry-run 默认，`--write` 生成插件；id 校验、重复目录拒绝、占位符替换。
- 新增 `scripts/local_plugin_check.py`：校验 manifest/tools/output contract/质量门禁路径，`--run` 执行 BDD/TDD。
- `PluginHost.discover()` 识别并跳过 `kind=local-cli`；本地插件不会误入运行时 host；未知 kind 报错。
- 新增 `docs/LOCAL-PLUGINS.md`，记录 AI SEO Woo Product Modules 实践：本地源、确定性静态片段、DESIGN.md token、SDD/DDD/BDD/TDD、站点不装插件。
- 测试 93 → **97**（本地插件脚手架、检查器、host 跳过、缺质量门禁拒绝）。

## 2026-12-17 · v2.17.0 · 插件准入 lint（policy + admission）

- 新增 `plugins/plugin-policy.json`：红线（核心 ids/禁止 provides/工具前缀）、manifest 规则（semver/id/工具上限 3）、来源与签名要求、评分卡（阈值 6）、当前板块判定。
- 新增 `scripts/plugin_admission.py`：静态 + 运行时 lint（必填字段、红线、工具上限、外部来源需 plugin.sig、声明 tools 与实际注册一致、加载失败报错），`--report` 可输出 JSON；接入 CI `Plugin admission lint`。
- 新增 `docs/PLUGIN-ADMISSION.md`：准入条件、评分卡、流程、现状与局限。
- 测试 88 → **93**（准入 lint 5 项：仓库通过、红线 id、工具超限、外部未签名、声明/注册不一致）。

## 2026-12-17 · v2.16.0 · 检查点工具 + 去重 + 进程内上下文缓存

- B1：新增 `governance` 插件与工具 `gate_checkpoint(phase, change?)`，返回精简的 status/gates/findings（spec 6 / test 9 / verify 14）。
- B2：`AGENTS.md` 写入“写后即查”规则；工具按 package/config 哈希 + 5 秒 TTL 去重（`reports/checkpoint-dedupe.json`，gitignore）。
- 窄版 A：`load_context_cached()` 同进程缓存（文件哈希失效 + 深拷贝），不缓存门禁结果、不跨进程共享。
- 插件的加载器改为直接编译源码，规避 pyc 缓存导致热重载不生效。
- 测试 84 → **88**（governance tool 2 + package cache 2）；插件 5 个、工具 7 个。

## 2026-12-17 · v2.15.0 · 热重载 / 审批记录 / 插件签名 / 门禁阶段化

- 插件热重载：`fingerprint()`、`reload_if_changed()`、`watch()`（轮询）；CLI `watch`。
- 工具级审批：`danger=write` 必须 `--approve --approver --reason`；`reports/plugin-approvals.jsonl` 记录 approved/denied/error，参数只存哈希；新增 maintenance 插件写工具 `refresh_context_index`。
- 插件签名/来源：Ed25519 `plugin.sig`（覆盖 manifest + 全部文件摘要）、`config/plugin-trust.json`（require_signature/public_keys/allowed_sources）；`scripts/sign_plugin.py`。
- 门禁阶段化：`checkpoint --phase spec|test|verify`（6/9/14 道），spec/test 不触发变异与 oracle；`docs/GATE-PHASES.md` 说明嵌入 SDD/DDD/BDD/TDD 与避免重复执行。
- 测试 76 → **84**（插件安全 4 + 阶段检查点 4）；插件 4 个、工具 6 个。

## 2026-12-17 · v2.14.0 · Everything is a plugin（插件/服务/工具）

- 新增 `src/vibe_delivery/plugin_host.py`：插件清单发现、`apply(ctx)`/`dispose(ctx)` 生命周期、`enable/disable/reload`、服务注册/注入、工具注册与 JSON Schema 校验；CLI 子命令 `plugins/tools/tool`。
- 新增 3 个内置插件：`estimator`（estimate 服务 + 2 工具）、`context-index`（context 服务 + 2 工具）、`planner`（依赖前两者，`contextual_estimate` 工具）。
- 新增 `config/plugins.json`（启用清单）与 `scripts/plugin_cli.py` 包装入口。
- 新增 7 项测试（69 → 76）：加载、工具调用、参数校验、依赖拒绝、启停与 dispose。
- 实操：`contextual_estimate` 一次调用返回估算 + 上下文；`plugins --disable planner` 后工具 5→4，再启用恢复 5。

## 2026-12-17 · v2.13.0 · 五种模型的有选择补齐（PDM+TDM 定位）

- 依据 `idea/261217 vb的5大模型.txt`：定位为 PDM+TDM 参考实现，CEM 增强，UAM/ICCM 仅做边界与迁移对照。
- 新增 `docs/MODEL-MAPPING.md`：五模型逐项映射、适用范围、决策树、学术表述边界。
- 新增 CEM 上下文索引：`src/vibe_delivery/context_index.py`、`scripts/build_context_index.py`、`reports/context-index.json`（约 60 条）；新增 3 项测试。
- 新增 `docs/MIGRATION-UAM-TO-PDM-TDM.md`：UAM 原型 → 受约束 PDM/TDM 的迁移步骤与前后对比（示例包 8 tests / 14 gates / 变异 6/6）。
- README 顶部加入定位声明；不新增 UAM/ICCM 执行模式，不改既有门禁语义。

## 2026-12-04 · v2.12.2 · HTML-PPT 转 public 并启用 Ruleset

- `SwainLeung/HTML-PPT` 转 **public**（440 文件 / 651KB；密钥扫描干净；子模块 html-ppt-skill 本身已 public）。
- 创建 Ruleset `main-protection`（id `29781403`）：PR + 必需检查 `checks` + 禁删除/禁强推，无绕过角色。
- 直推 `main` 被 GH013 拒绝；[PR #3](https://github.com/SwainLeung/HTML-PPT/pull/3) 合入 `ee2eb6a`。
- 五个试点仓库现均 public；保护矩阵全部 active。

## 2026-12-04 · v2.12.1 · Ads automation 转 public 并启用 Ruleset

- `SwainLeung/ads-automation` 由 private 转 **public**（97 文件 / 2.3MB；密钥扫描干净；演示数据保留）。
- 创建 Ruleset `main-protection`（id `28733621`）：必须 PR、必需检查 `test`、禁删除/禁强推、无绕过角色。
- 直推 `main` 被 GH013 拒绝；[PR #7](https://github.com/SwainLeung/ads-automation/pull/7) 检查通过后合入 `04a035a`。
- 证据：`reports/pilot/ads-automation/protection.json` 状态 `active`。

## 2026-12-04 · v2.12.0 · 首个真实 T2（Ads 资金配置）

- Ads [PR #6](https://github.com/SwainLeung/ads-automation/pull/6) 合入（`1405bca`）：`validate_config` 拒绝 `budget_cap`/`max_daily_actions`/`default_price` 非正值，防止生成预算为 0 的动作。
- 真实 RED `06:49:09Z` → GREEN `06:49:17Z`，13 tests；BDD 3/3。
- T2 产物齐全：`oracle/` 4 文件 + 哈希登记、3 个变异体 **3/3 killed**、决策记录绑定 manifest/truth。
- 盘点 `04` 增至 6 行；结构检查 859 → **870**。

## 2026-12-04 · v2.11.0 · BDD 场景可执行

- 新增 `templates/method-stack/bdd_run.py`：按 `@test` 标签把 Gherkin 场景绑定到 unittest，跳过模板目录；场景通过 = 绑定测试通过。
- 一键赋能默认注入该脚本并在 CI 的单测前执行；`tests/test_bdd_run.py` 覆盖解析、缺失映射与失败测试（2 项）。
- HTML-PPT [PR #2](https://github.com/SwainLeung/HTML-PPT/pull/2)：2 scenarios pass、0 missing。
- Ads [PR #5](https://github.com/SwainLeung/ads-automation/pull/5)：1 scenario pass、0 missing。
- 测试 64 → **66**；盘点 859 checks；两个试点证据标记 `bdd.executable=true`。

## 2026-12-03 · v2.10.1 · 一键赋能首个验证（HTML-PPT）

- 对 `D:\1HTMLPPT` 执行 `enable_method_stack.py --write`：注入 constitution/specs/DDD/BDD/TDD 模板、两个检查器、CI、`.gitattributes`，共 12 类产物。
- 首个变更 `PILOT-HTMLPPT-001`：真实 RED `06:52:58Z` → GREEN `06:53:04Z`，拒绝 deck 本地资源逃逸目录；3 tests。
- 保留工作区已有 inline runtime 改动；`sdd_check` 20、`governance_selfcheck` 27、CI 通过。
- PR #1 合入 `2d68296`；私有免费仓库 Ruleset 仍 403。
- 盘点 `04` 增至 5 行；结构检查 849 → **859**。

## 2026-12-03 · v2.10.0 · 一键方法栈赋能

- 新增 `scripts/enable_method_stack.py`：一条命令注入 SDD（constitution/specs）、DDD（context-map/模板）、BDD（feature 模板）、TDD（证据模板）+ 两个检查器 + CI + `.gitattributes`；默认 dry-run，不覆盖已有文件。
- 新增 `docs/ONE-CLICK-ENABLE.md`：注入清单、兼容矩阵、首次接入流程、严格模式与回滚。
- 通用检查器支持“0 feature / 0 变更包”的初始状态（warning）；`SDD_STRICT`/`METHOD_STACK_STRICT` 可切换为失败。
- 新增 4 项测试（60 → 64）。

## 2026-12-03 · v2.9.5 · Spec Kit 复用启动包

- 新增 `templates/spec-kit/`：宪法、spec/plan/tasks/checklist 模板、通用 `sdd_check.py`、FR↔REQ 桥示例。
- 新增 `scripts/bootstrap_spec_kit.py`：对 `specify init` 后的项目注入模板与自检（默认 dry-run，不覆盖已有文件；`--manual` 支持无 CLI）。
- 新增 `docs/SPEC-KIT-ADOPTION.md`：安装、init、注入、首个 feature、CI、桥接、边界。
- 路线图新增 **P4 · Spec Kit 联合**，标注 S0–S4 状态与回退；CHECKLIST 增加 VD-052/053/054。
- 新增 4 项启动包测试（56 → 60）。

## 2026-12-03 · v2.9.4 · Spec Kit 联合部署评估与跨仓检查

- 安装 `specify-cli 1.4.7`（uv 用户级，可用 `uv tool uninstall specify-cli` 回退）；临时目录验证 `.specify` + `.github/skills/speckit-*` 结构。
- 评估结论：ai-coding **暂不执行 `specify init`**——现有 JSON 契约 + 14 道门禁是门禁事实源，Spec Kit 作为叙述层双轨更稳。
- 新增 `docs/SPEC-KIT-ASSESSMENT.md`：现状、双轨模型、FR↔REQ 桥接、init 时机与成本。
- 新增 `scripts/sdd_joint_check.py`：检查 ai-coding 示例 spec 与 Ads 的 `sdd_check`/`governance_selfcheck`，当前 PASS。
- 新增 1 项测试（55 → 56）。

## 2026-12-03 · v2.9.3 · Ads automation 的 CLI-free SDD 部署

- 评估：本机无 `specify`，但有 `uv`；官方 Spec Kit 部署需要 CLI（skills/presets/extensions），手工只能做到方法等价。
- Ads 新增 `.specify/memory/constitution.md`（v1.0.0）与 `specs/001-duplicate-sku/`（spec/plan/tasks/requirements checklist），阶段齐全。
- 新增 `scripts/sdd_check.py`（20 项：constitution/产物/待澄清/FR/任务映射/checklist），CI 与 `governance_selfcheck.py`（31 项）一起强制执行。
- `docs/SDD-DEPLOYMENT.md` 记录手工版与官方 CLI 的差距、安装命令与迁移注意事项。
- Ads 测试 10 → **11**；PR #4（`d7a8679`）合入；pilot 证据与盘点同步（人工约 1.5h）。

## 2026-12-03 · v2.9.2 · Ads automation 方法栈罗盘与自检

- 新增 `governance/METHOD-STACK.md`：SDD/DDD/BDD/TDD 规则、T0/T1/T2 产物、成熟度与强化路线。
- 新增 `scripts/governance_selfcheck.py`：产物完整性、spec 级别、BDD @req/@test 映射、TDD 红绿哈希、trace 覆盖，共 31 项；CI 已接入。
- CI 在 Linux 上发现 CRLF/LF 导致测试哈希不一致：自检改为归一化哈希，证据同步更新，并补 `.gitattributes`（text eol=lf，二进制资产例外）。
- Ads 测试 9 → **10**；PR #2（`15d173b`）与 #3（`7fc16d3`）合入；盘点与 pilot 证据同步（人工约 1.0h）。

## 2026-12-03 · v2.9.1 · 估算纳入 Ads 基线并放宽 T1 区间

- `estimates.json` 增加 `ADS-T1`（0.5h / 0.011s / 9 tests / 2 文件 / 12 行），样本从 2 增至 3。
- 校准结果：SSOT +14.4%、AI novel +3.1%、Ads −41.3%；聚合建议 0.977，但保留 1.05 避免被单个异常值带偏。
- T1 区间由 ±35% 放宽到 **±60%**（0.37–1.47h），以覆盖 0.5–1.0h 的实际方差；T0/T2 保持 ±35%。
- 59 项校准/估算测试仍全绿；规划器的 T1 区间同步变宽。

## 2026-12-03 · v2.9.0 · 第三试点 Ads automation（T1）

- 将无 git 的 `D:\Ads automation` 初始化为仓库并推送私有远端（51 文件；secrets 扫描干净；settings/output/input csv 保持忽略）。
- [PR #1](https://github.com/SwainLeung/ads-automation/pull/1) 合入（`b54137f`）：`validate` 拒绝重复 inventory SKU；9 tests 全绿（0.011s），真实 RED→GREEN。
- 新增最小 CI（unittest）；Ruleset 因私有 + 免费账户 **403**，记录于 `reports/pilot/ads-automation/protection.json`。
- 盘点 `04` 增至 4 行（示例 + 三个试点）；`07/11` 同步；结构检查 839 → **849**。

## 2026-12-02 · v2.8.1 · 第三试点候选评估与规划

- 只读扫描 `D:\AI sites bridge`：5,970 文件 / 40 MB、44 个测试文件、无 CI、落后远端 25、计算 T1、0/9 产物。
- 结论：可接入但暂缓；先同步、加最小 CI、限定只碰 `scripts/`，首个变更估算 1.03h（0.67–1.39h）。
- `hermes agent` 无 git，不适合试点。
- 新增 `config/backlog.next-pilot.json` 与 `reports/planning/next-pilot.md`（规划器实跑）；评估见 `reports/pilot/ai-sites-bridge/ASSESSMENT.md`。

## 2026-12-02 · v2.8.0 · Backlog 批量规划

- 新增 `src/vibe_delivery/plan.py` + `scripts/plan_changes.py`：读取 backlog JSON，逐项估算并按 expected 升序排列，汇总总量、区间、测试秒数与分级分布。
- 支持 `--format md --out reports/planning/*.md`，示例见 `docs/PLANNING.md`。
- 新增 `config/backlog.example.json`（T0/T1/T2 各一项，仅示例）。
- 新增 4 项规划测试（51 → 55）；结构检查保持 839。

## 2026-12-02 · v2.7.1 · 估算系数校准

- 新增 `src/vibe_delivery/calibrate.py` + `scripts/calibrate_estimates.py`：按试点实测计算原始预测、残差与聚合系数，默认 dry-run，`--write` 才更新。
- 两个基线原始残差：SSOT **+14.4%**、AI novel **+3.1%**；聚合建议 `1.054`，取 `calibration_factor=1.05`，平均绝对残差 **8.8%**。
- `estimate()` 应用校准系数：SSOT 规模 T1 估算由 0.87h → **0.92h**，更贴近实测 1.0h。
- 新增 3 项校准测试（48 → 51）；`docs/ESTIMATION.md` 增加校准命令与解读。

## 2026-12-02 · v2.7.0 · 试点成本基线估算器

- 新增 `config/estimates.json`：记录 `SSOT-T1`（1.0h / 0.125s / 10 tests / 2 文件）与 `AINOVEL-T2`（3.5h / 0.25s）基线及系数。
- 新增 `src/vibe_delivery/estimate.py` + `scripts/estimate_change.py`：按分级与规模输出 `human_hours{expected,low,high}`、`test_seconds`、置信度（单样本固定 `low`）。
- 脚手架 dry-run 结果附带默认估算；新增 `docs/ESTIMATION.md` 说明公式与校准方法。
- 盘点新增“试点基线（T1）”和“T1 测试耗时”两行；结构检查 832 → **839**，测试 43 → **48**。

## 2026-12-02 · v2.6.1 · 盘点纳入两个真实试点

- `04_变更包盘点` 从 1 行扩到 3 行：`CHG-2026-001` + `PILOT-AINOVEL-001`（T2）+ `PILOT-SSOT-001`（T1），声明/计算分级一致。
- `07_成本与风险` 增加“试点人工投入”（4.5h）；`11_指标与证据` 增加 AI novel、SSOT 与试点误报三行。
- `change_packages` auditor 改为按账本校验多行，拒绝美化试点状态；新增 1 项工作簿测试（42 → 43）。
- 结构检查 804 → **832**；`08_落地路线图` P3 目标更新为“真实项目试点 2 个”。

## 2026-12-02 · v2.6.0 · 第二试点 SSOT 完成（T1）

- SSOT [PR #1](https://github.com/SwainLeung/SSOT/pull/1) 合入（`a034d10`）：wildcard root 解析后必须位于仓库根内，否则抛 `CopyPolicyError`；新增 `PILOT-SSOT-001` T1 治理包。
- 真实 RED→GREEN：`12:34:31.683652Z`（ValueError）→ `12:34:41.953600Z`（10 tests OK）。
- CI actions 升 v7；PR/main 运行均成功；新增 [PR #2](https://github.com/SwainLeung/SSOT/pull/2)（`df063ea`）记录并验证 Ruleset。
- SSOT 为 public：创建 Ruleset `main-protection`（id `28565722`），必需检查 `test`，直推 main 被 GH013 拒绝。
- 指标：10/10 tests、0.125s、人工约 1h、误报 0；证据 `reports/pilot/ssot/`。

## 2026-12-02 · v2.5.1 · 第二试点候选评估（SSOT）

- 只读评估 `D:\SSOT`：23 文件、Python 3.11、9 tests 0.113s 全绿、guard/report clean、已有 GitHub Actions。
- 最近提交 `aaabd6b` 计算为 **T1**（10 道门禁）；结构化产物 0/9；无 STATUS.json。
- 脚手架 dry-run 生成 `PILOT-SSOT-001` 计划（7 文件，未写入）；建议首个变更：wildcard 不得逃逸 root。
- 评估报告与 readiness 证据入库；等待写入授权。

## 2026-12-02 · v2.5.0 · 第二项目上架脚手架

- 新增 `scripts/onboard_project.py`：为任意项目生成 `governance/changes/<id>/` 骨架（7 个文件），默认 dry-run，仅 `--write` 落盘；拒绝覆盖已有包、不碰业务代码。
- 新增 `docs/ONBOARDING.md`：分级选择、填写顺序、验证命令、CI/保护接入与常见坑。
- 新增 4 项测试（dry-run 不落盘、写入结构、拒绝覆盖、仅写 governance 目录）；测试 38 → 42。
- README 快速开始与目录同步。

## 2026-12-02 · v2.4.0 · 关闭 AI novel 试点（A-002）

- 回滚演练：恢复修复前实现 → `FAILED (failures=1, errors=1)`；恢复当前实现 → 8 tests OK；约 1 秒，工作区无残留。
- AI novel [PR #5](https://github.com/SwainLeung/ai-novel/pull/5) 合入（`6b89f45`）：正式接受 **GAP-002** 为历史 retrofit 例外（`DECISION-2026-12-02-RETROFIT-EXCEPTION`，2027-01-31 复核），新变更必须真实 RED→GREEN。
- 试点 A-002 关闭：采纳包 9/9、两次真实 TDD、8 测试/7 变异、CI + Ruleset、回滚演练、误报 0，人工约 3.5h。
- 盘点更新：未关闭问题 1 → **0**，结构检查 804；`STATUS.status=pass`。
- 工作簿 `09_问题台账` 允许 0 行，同时保留下拉格式便于后续追加。

## 2026-12-02 · v2.3.0 · AI novel 转 public 并启用 main Ruleset

- 经所有者确认，`SwainLeung/ai-novel` 由 private 转为 **public**（公开前检查：无密钥/`.env`，2,580 文件约 70 MB）。
- 创建 Ruleset `main-protection`（id `28563594`）：必须 PR、必需检查 `candidate-archive / governance`、禁删除/禁强推、无绕过角色。
- 直推 `main` 被拒（GH013：PR + required check）；[PR #4](https://github.com/SwainLeung/ai-novel/pull/4) 检查通过后合入（`4fc8e18`），证明保护生效。
- 证据：`reports/pilot/ai-novel/protection.json` 状态 `active`；`transplant.json` 记录 PR #4 与 6 次 CI 运行。

## 2026-12-02 · v2.2.0 · REQ-004 跨章节守卫（第二次真实 TDD）

- AI novel [PR #3](https://github.com/SwainLeung/ai-novel/pull/3) 合入（`2c2095b`）：`list_candidate_versions` 跳过 frontmatter `chapter` 与请求章节不一致的版本。
- 真实 RED→GREEN：`11:54:56.503533Z` RED（错误章节被列入）→ `11:54:58.026351Z` GREEN（8/8）。
- 新增 REQ-004 场景/任务/链路、oracle BR-005 与 GS-007、决策记录；变异扩到 7 个并全部杀死（7/7）。
- `evidence/tdd.json` 现有 2 条真实红绿；`evidence/retrofit.json` 仍保留 6 项历史 retrofit。
- AI novel CI 在 PR 与 main push 上各跑一次，均成功（46876090335 / 46876188823）。

## 2026-12-02 · v2.1.0 · GAP-001 真实 TDD 修复与 AI novel CI

- AI novel [PR #2](https://github.com/SwainLeung/ai-novel/pull/2) 合入（`b4b17f7`）：`restore_candidate_draft` 拒绝 `baseline` 并抛 `PermissionError`，`expectedFailure` 转硬断言。
- 真实 RED→GREEN：09:44:02Z RED（baseline 恢复成功）→ 09:44:03Z GREEN（7/7），证据 `evidence/tdd.json`；其余 6 项移到 `evidence/retrofit.json`。
- 变异测试扩到 6 个并全部杀死（6/6 = 1.0）；新增 GAP-001 决策记录，spec/feature/trace/manifest/README 同步关闭。
- AI novel 新增 `.github/workflows/tests.yml`（契约 + 归档回归 + 治理 + 仓库审计）；PR run 46854182147、main run 46854237096 均成功。
- 分支保护仍不可用：私有仓库 + 免费账户 Ruleset API 403，记录于 `reports/pilot/ai-novel/protection.json`。

## 2026-12-02 · v2.0.1 · AI novel 采纳包合并

- [PR #1](https://github.com/SwainLeung/ai-novel/pull/1) 已 squash 合入 AI novel `main`（`47b139f`），分支已删除。
- 合入后复跑 7 项契约测试：6 pass + 1 expected failure（0.251s）；`candidate_version_archive.py` 相对 `811b887` 无 diff。
- 证据更新：`reports/pilot/ai-novel/transplant.json` 记录 PR、merge commit 与合并时间；A-002 同步。

## 2026-12-02 · v2.0.0 · AI novel 采纳包补齐到 9/9

- 采纳包新增 `oracle/`（4 份真值 + 哈希登记）、`mutants.json`、`evidence/tdd.json`、`decisions/`，产物 **9/9**。
- 变异测试针对真实 `candidate_version_archive.py`：**5/5 杀死，分数 1.0**（运行在临时副本，未改源码）。
- 契约测试扩到 7 项：6 pass + 1 expected failure（GAP-001），0.247s；新增 reviewer/note 与相同正文恢复的边界断言。
- `seal_adoption.py` 生成 retrofit 证据：不伪造 RED，`tdd.json` 显式 `mode=retrofit`，仅 GAP-001 记录真实 RED。
- 补丁累计：17 个新增文件 / 714 行 / 0 删除，业务实现未修改。

## 2026-12-02 · v1.9.0 · AI novel 采纳补丁（仅新增，不改实现）

- 在 `D:\AI novel` 分支 `pilot/gate-adoption`（基于 `811b887`）新增 9 个文件 / 408 行，0 删除，未修改 `candidate_version_archive.py`。
- 新增黑盒契约测试 `build/scripts/test_candidate_archive_contract.py`：3 pass + 1 expected failure（0.158s）。
- 新增 `governance/changes/PILOT-AINOVEL-001/`：L2 spec、DDD、4 个 Gherkin 场景、任务、追踪链与 README。
- 发现真实缺口 **GAP-001**：`restore_candidate_draft` 未拒绝 `baseline`；测试以 `expectedFailure` 记录，待实现修正后转硬断言。
- `pilot_audit.py` 支持发现目标仓库内 `governance/changes/*/manifest.json`；采纳包就绪度 5/9（缺 tdd/oracle/truth_registry/decisions）。

## 2026-12-02 · v1.8.0 · 外部变更包支持与 AI novel 影子 T2 包

- 门禁支持**包级**真值与变异配置：`<package>/oracle/truth-oracle.json`、`<package>/mutants.json` 优先于全局配置，变更包可自带证据而不改仓库级设置。
- 新增 `examples/PILOT-AINOVEL-001-candidate-archive/`：AI novel 候选稿归档“版本号/恢复权限/对比”边界，含 L3 规范、DDD、3 场景、3 任务、4 份真值、6 个变异体、签核记录。
- 新增 `scripts/seal_pilot.py`（真值登记 + 决策 + TDD 封存）与 `scripts/audit_change.py`（任意外部包跑门禁并出指标）。
- 试点结果：**14/14 门禁通过，变异 6/6 = 1.0，门禁耗时 0.06s**；产物见 `reports/pilot/ai-novel/gate-run.json`、`metrics.json`。
- 三级矩阵扩展到 5 个包（含外部 T2 试点），CI 断言不变；测试 36 → 38。

## 2026-12-02 · v1.7.0 · 启用 main Ruleset，关闭 A-003

- 仓库转 public 后创建 Ruleset `main-protection`（id `28543393`）：PR + `build / gates / tests` + 禁删除/禁强推，无绕过角色。
- 直推 `main` 被拒绝，改走分支 + PR；PR 检查通过后合入。
- A-003 关闭；`reports/branch-protection.json` 状态更新为 `active`。
- 盘点同步：治理缺口 2 → 1（仅 A-002 试点），文档与 STATUS 的 next_action 更新。

## 2026-12-01 · v1.6.0 · 转公开、MIT 与首个真实试点

- 仓库由 private 转为 **public**；License 使用 **MIT**（`LICENSE`，作者 SwainLeung），`pyproject.toml` 与 README 同步声明。
- 新增 `scripts/pilot_audit.py`：对真实仓库做只读画像、分级与门禁就绪度评估，输出 `reports/pilot/<id>/`。
- 对 `D:\AI novel` 完成只读试点：HEAD `811b887`（211 文件/+9602 行）计算为 T2；结构化产物 0/9；STATUS 过期 2059.7h；Python 测试 120 / JS 244；无 CI。
- 实测目标测试：`test_agent_governance.py` PASS（257ms）、`test_candidate_version_archive.py` PASS（365ms），均使用临时目录，未写入正式稿件。
- A-002 状态改为“整改中”，试点报告 `reports/pilot/ai-novel/PILOT-REPORT.md`。

## 2026-12-01 · v1.5.0 · T1 夹具与三级矩阵

- 新增 T1 夹具 `CHG-2026-004-t1-readingtime`：阅读时长估算，10 道门禁、70s，跳过 SPEC-L3/ORACLE/MUT/REVIEW。
- 新增 `scripts/seal_tdd.py`：按包的 `evidence/timeline.json` 封存 TDD 证据（夹具用）。
- 新增 `scripts/audit_fixtures.py`：对 T2/T0/T1/降级反例逐个跑门禁，断言状态、分级、启用门禁数、成本与跳过项；结果写 `reports/fixture-matrix.json`。
- CI 新增 `Tier matrix` 步骤，分级行为从单元测试升级为流水线检查。
- 测试 33 → 36（T1 通过/门禁数/预算）。

## 2026-12-01 · v1.4.0 · 分级夹具与 CI 加固

- CI 升级 `actions/checkout@v7`、`setup-python@v7`、`upload-artifact@v7`，消除 Node 20 弃用告警；新增 `main` 直推 warning（A-003 可见化）。首次 v7 运行 [run 46601988211](https://github.com/SwainLeung/ai-coding/actions/runs/46601988211) 成功。
- `package.load_context` 支持轻量变更包：spec/ddd/tasks/trace/tdd/features/tests 均可选，不再强制 `test_coupon.py`。
- 新增 T0 夹具 `CHG-2026-002-docs`：只跑 5 道门禁、成本 10s，BDD/TDD/MUT 等 9 道 skip，用于验证“低风险跳过”。
- 新增降级反例 `CHG-2026-003-downgrade`：声明 T0 但命中 money，`G-TIER-01` 判失败，验证不可降级。
- 测试 27 → 33（新增 6 项：T0 通过/门禁数/预算、降级计算分级/门禁失败/包阻断）。
- 新增 `docs/CI.md`（流水线、分级行为、保护限制）与 `docs/PILOT-PLAN.md`（A-002 试点方案与指标）。
- 文档数字与状态同步：816 项结构检查、33 tests、A-001 已关闭、A-003 为计划限制。

## 2026-12-01 · v1.3.0 · 分支保护评估（受计划限制）

- 新增 `scripts/branch_protection.py`：检查/创建 `main` Ruleset（PR + `build / gates / tests` 必过 + 禁删除/禁强推），默认 dry-run。
- 尝试启用时 GitHub 返回 403：`Upgrade to GitHub Pro or make this repository public to enable this feature.`；证据写入 `reports/branch-protection.json`，登记为 A-003。
- 决策：保持私有、暂不升级；A-003 作为治理执行缺口跟踪，升级或转公开后运行 `--apply` 即可启用。
- 盘点随之刷新：采纳缺口 1 → 2，工作表检查项 810。

## 2026-12-01 · v1.2.0 · 门禁接入 CI

- 新增 `.github/workflows/ci.yml`：push/PR 触发 `classify → build_workbook → audit → unittest`，上传账本、工作簿与 STATUS 作为证据。
- `audit` 退出码直接作为构建结果（0/1/2），不使用 `continue-on-error`；门禁阻断时 CI 必然失败。
- 首次远端运行 [run 46597361293](https://github.com/SwainLeung/ai-coding/actions/runs/46597361293) 成功。
- A-001（CI 未接入）关闭；剩余采纳缺口仅 A-002（真实项目试点）。

## 2026-12-01 · v1.1.0 · 关闭首轮门禁阻断

- 新增 `test_paid_user_within_window_gets_nothing`：覆盖“注册 7 天内但已有支付订单”，杀死 MUT-06。变异分数由 5/6（0.833）升至 **6/6（1.0）**。
- 为 REQ-004 新增 Gherkin 场景“累计优惠接近上限时只补差额”，并补 `用户已用优惠 N 分` step definition；BDD 覆盖 4/4。
- 新增 TASK-05（领域时钟适配器 `coupon_clock.py`）与 `test_days_between_whole_days`，孤儿源文件清零；追踪链 4/4。
- 重封 `config/truth-oracle.json` 与 `evidence/tdd.json`（5 条 RED→GREEN 记录，测试哈希一致）；决策记录哈希随之更新。
- 全量重跑：14/14 门禁通过，`STATUS.status=pass`、`stage=verify`，工作簿结构检查 0 失败，27 个测试全绿。
- 保留历史证据：首轮 `blocked` 的 run 账本未删除，`CHANGELOG` 记录“阻断→修复→复跑”的完整闭环。

## 2026-12-01 · v1.0.0 · 初始项目

- 从 `idea/VibeCoding：驱动开发方法汇总.pdf` 拆出五层方法栈（Vibe/SDD/DDD/BDD/TDD）与 14 道门禁，写入 `config/method-stack.json`、`config/gates.json`、`config/tiers.json`。
- 新增 `src/vibe_delivery/`：分级计算、门禁引擎、源码级变异测试、变更包编排、13 Sheet inventory、13 个 auditor、账本与状态投影。
- 新增示例 T2 变更包 `examples/CHG-2026-001-coupon`，含 RFC、spec、ddd、Gherkin、tasks、trace、TDD 证据与 4 个受保护真值文件；真值哈希与决策记录由 `scripts/seal_evidence.py` 封存。
- 新增 13 Sheet 交付盘点工作簿，样式对齐 `D:\AI SEO` 工作簿规范（标题/说明/表头色、冻结、下拉、条件格式、打印标题）。
- 新增 27 个 unittest；首次全量运行：840 项结构检查 0 失败，门禁 11 pass / 2 warn / 1 fail。
- 登记治理私有 registry（`vibe-delivery`，L2，`project_root_execution`），生成启动上下文与 Manager 路由证据。
- 首个审计结论：`CHG-2026-001` 被 `G-MUT-01` 阻断（MUT-06 存活，0.833 < 0.90）。这是门禁设计目标，不是构建失败。

## 2026-12-01 · 已知限制

- 仅一个示例变更包；真实项目未试点，误报率与等待时间未知（A-002）。
- 变异测试为单文件源码替换，不支持跨文件变异与等价变异体自动识别。
- 示例优惠券参数为演示值，不对应任何生产资金规则。

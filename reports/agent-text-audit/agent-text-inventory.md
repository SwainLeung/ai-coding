# Agent-facing Text Inventory

- Root: `D:\AI coding\vibe-delivery`
- Files: 35 · Bytes: 181170 · Statements: 1665
- Roles: {'agent_instruction': 1, 'historical_or_reference': 3, 'reference': 31}
- Heuristic classes: {'irreducible_judgment': 1079, 'enforceable_by_mechanism': 152, 'duplicate_of_code_or_type': 2, 'historical_or_reference': 432}
- Policy: Read-only heuristic inventory. No document is deleted or rewritten. Human review + preregistered blind ablation are required before pruning.

## Files

| File | Bytes | Role | Statements | Classification counts |
|---|---:|---|---:|---|
| `AGENTS.md` | 5099 | agent_instruction | 56 | {'irreducible_judgment': 43, 'enforceable_by_mechanism': 12, 'duplicate_of_code_or_type': 1} |
| `CHANGELOG.md` | 32647 | historical_or_reference | 267 | {'historical_or_reference': 267} |
| `CHECKLIST.md` | 20292 | historical_or_reference | 96 | {'historical_or_reference': 96} |
| `README.md` | 10271 | reference | 43 | {'irreducible_judgment': 37, 'enforceable_by_mechanism': 6} |
| `REPORT.md` | 6867 | historical_or_reference | 69 | {'historical_or_reference': 69} |
| `SECURITY.md` | 803 | reference | 7 | {'irreducible_judgment': 4, 'enforceable_by_mechanism': 3} |
| `docs/ADOPTION-ROADMAP.md` | 4389 | reference | 54 | {'irreducible_judgment': 47, 'enforceable_by_mechanism': 7} |
| `docs/AGENT-TEXT-ABLATION.md` | 1713 | reference | 13 | {'irreducible_judgment': 13} |
| `docs/AGENT-TEXT-AUDIT.md` | 1797 | reference | 23 | {'irreducible_judgment': 22, 'enforceable_by_mechanism': 1} |
| `docs/ARCHITECTURE.md` | 4914 | reference | 33 | {'irreducible_judgment': 28, 'enforceable_by_mechanism': 5} |
| `docs/AUTONOMY-POLICY.md` | 1441 | reference | 22 | {'irreducible_judgment': 20, 'enforceable_by_mechanism': 2} |
| `docs/CEM-CONTEXT-INDEX.md` | 1866 | reference | 28 | {'irreducible_judgment': 26, 'enforceable_by_mechanism': 2} |
| `docs/CHANGE-POLICY.md` | 3227 | reference | 15 | {'irreducible_judgment': 12, 'enforceable_by_mechanism': 3} |
| `docs/CI.md` | 3922 | reference | 50 | {'irreducible_judgment': 42, 'enforceable_by_mechanism': 8} |
| `docs/ESTIMATION.md` | 2108 | reference | 24 | {'irreducible_judgment': 20, 'enforceable_by_mechanism': 4} |
| `docs/EXCEL-STANDARD.md` | 5347 | reference | 60 | {'irreducible_judgment': 54, 'enforceable_by_mechanism': 6} |
| `docs/FAILURE-TO-RULE.md` | 2093 | reference | 29 | {'irreducible_judgment': 25, 'enforceable_by_mechanism': 4} |
| `docs/GATE-PHASES.md` | 4783 | reference | 39 | {'irreducible_judgment': 31, 'enforceable_by_mechanism': 8} |
| `docs/GATE-POLICY.md` | 4713 | reference | 50 | {'irreducible_judgment': 31, 'enforceable_by_mechanism': 18, 'duplicate_of_code_or_type': 1} |
| `docs/GOVERNANCE-BINDING.md` | 4269 | reference | 41 | {'irreducible_judgment': 38, 'enforceable_by_mechanism': 3} |
| `docs/LOCAL-PLUGINS.md` | 5364 | reference | 45 | {'irreducible_judgment': 42, 'enforceable_by_mechanism': 3} |
| `docs/METHOD-STACK.md` | 3472 | reference | 38 | {'irreducible_judgment': 27, 'enforceable_by_mechanism': 11} |
| `docs/MIGRATION-UAM-TO-PDM-TDM.md` | 3549 | reference | 53 | {'irreducible_judgment': 52, 'enforceable_by_mechanism': 1} |
| `docs/MODEL-MAPPING.md` | 4698 | reference | 64 | {'irreducible_judgment': 52, 'enforceable_by_mechanism': 12} |
| `docs/ONBOARDING.md` | 2980 | reference | 29 | {'irreducible_judgment': 26, 'enforceable_by_mechanism': 3} |
| `docs/ONE-CLICK-ENABLE.md` | 3455 | reference | 42 | {'irreducible_judgment': 39, 'enforceable_by_mechanism': 3} |
| `docs/PILOT-PLAN.md` | 3130 | reference | 43 | {'irreducible_judgment': 39, 'enforceable_by_mechanism': 4} |
| `docs/PIPELINE-ORCHESTRATOR.md` | 2748 | reference | 18 | {'irreducible_judgment': 18} |
| `docs/PLANNING.md` | 1580 | reference | 21 | {'irreducible_judgment': 20, 'enforceable_by_mechanism': 1} |
| `docs/PLUGIN-ADMISSION.md` | 3831 | reference | 53 | {'irreducible_judgment': 51, 'enforceable_by_mechanism': 2} |
| `docs/PLUGIN-ARCHITECTURE.md` | 11238 | reference | 96 | {'irreducible_judgment': 87, 'enforceable_by_mechanism': 9} |
| `docs/SPEC-KIT-ADOPTION.md` | 2909 | reference | 33 | {'irreducible_judgment': 33} |
| `docs/SPEC-KIT-ASSESSMENT.md` | 3892 | reference | 45 | {'irreducible_judgment': 42, 'enforceable_by_mechanism': 3} |
| `docs/TRUTH-ORACLE.md` | 4112 | reference | 43 | {'irreducible_judgment': 36, 'enforceable_by_mechanism': 7} |
| `docs/VERIFICATION-ADAPTERS.md` | 1651 | reference | 23 | {'irreducible_judgment': 22, 'enforceable_by_mechanism': 1} |

## Candidates requiring human review

### AGENTS.md
- L22 [enforceable_by_mechanism/medium]: 2. 确认 `config/binding.local.json` 存在；缺绑定只允许本地代码/文档工作。
- L24 [enforceable_by_mechanism/medium]: 4. 改 Excel 内容前先改 `src/vibe_delivery/inventory.py` 或 `config/sheets.json`，不要手工编辑 `.xlsx`。
- L28 [enforceable_by_mechanism/medium]: - **一 Sheet 一 auditor**：`src/vibe_delivery/auditors/` 下 13 个模块，`registry` 按 `config/sheets.json` 顺序编排；不要把某张表的规则塞进 CLI。
- L29 [duplicate_of_code_or_type/medium]: - **单一数据源**：`inventory.build()` 同时供 builder 与 auditor 使用；工作簿只是投影，账本才是事实源。
- L32 [enforceable_by_mechanism/medium]: - **真值只读**：`examples/*/oracle/`、`config/truth-oracle.json` 不得由实现侧修改；变更需 `product-owner` 签核。
- L34 [enforceable_by_mechanism/medium]: - **测试哈希即证据**：`evidence/tdd.json` 的红绿两阶段 `test_sha256` 必须一致，且与当前测试文件一致（不一致至少 WARN）。
- L38 [enforceable_by_mechanism/medium]: - 修改 `specs/**`、`governance/changes/**/{manifest,spec,ddd,tasks,trace}.json` 后：调用工具 `gate_checkpoint`，`phase=spec`（或 `python scripts\plugin_cli.py checkpoint --phase spec`）。
- L40 [enforceable_by_mechanism/medium]: - 开 PR 前：`phase=verify`；合并前仍运行 `audit` + `check_project`（账本/工作簿/STATUS）。
- L48 [enforceable_by_mechanism/medium]: - 改 `src/`、`scripts/`、`tests/`、`docs/`、`config/`（非 `.local`）、`examples/`（除 `oracle/`）。
- L50 [enforceable_by_mechanism/medium]: - 用 `scripts/register_project.py --write` 更新治理私有 registry（先 dry-run，自动备份）。
- L54 [enforceable_by_mechanism/medium]: - 提交 `config/*.local.json`、`.agent-manager/`、凭据、真实用户数据、生产日志。
- L71 [enforceable_by_mechanism/medium]: - 全部单元测试必须通过（数量由测试发现结果决定）；新增门禁/工作表规则需同时补测试。
- … 1 more in JSON

### README.md
- L25 [enforceable_by_mechanism/medium]: | SDD 如何不沦为一次性文档？ | `spec.json` 四级字段 + `G-SPEC-L1/L2/L3` + `G-TRACE-01` 追踪链 |
- L26 [enforceable_by_mechanism/medium]: | 五层如何叠加而不互相拆台？ | `config/method-stack.json` 五层职责与“不能做什么”，每层绑定门禁 |
- L28 [enforceable_by_mechanism/medium]: | 同源共错怎么破？ | `oracle/` 真值包哈希登记 + `G-ORACLE-01` 写边界 + `G-MUT-01` 变异测试 |
- L29 [enforceable_by_mechanism/medium]: | 如何避免“方法论剧场”？ | `G-COST-01` 成本预算 + `G-COST-02` 价值审计（无 `prevents` 不得上线） |
- L152 [enforceable_by_mechanism/medium]: - **策略面**：`D:\AI Agent Governance`（只读）。项目已登记到 `config/project-roots.local.json`，`execution_scope=project_root_execution`，`risk_tier=L2`。
- L174 [enforceable_by_mechanism/medium]: `main` 分支保护已生效（Ruleset `main-protection`：必须 PR、`build / gates / tests` 通过、禁删除/禁强推、无绕过角色）。检查：`python scripts\branch_protection.py`；证据：`reports/branch-protection.json`。

### SECURITY.md
- L4 [enforceable_by_mechanism/medium]: - `config/binding.local.json` 只含本机路径，已被 `.gitignore` 忽略；公开基线只保留 `binding.example.json`。
- L5 [enforceable_by_mechanism/medium]: - 治理/控制面仓库只读；`scripts/register_project.py --write` 只写 `D:\AI Agent Governance\config\project-roots.local.json`，且写前自动备份。
- L6 [enforceable_by_mechanism/medium]: - `examples/*/oracle/` 与 `config/truth-oracle.json` 为受保护真值，实现侧与 Agent 不得写入；哈希漂移由 `G-ORACLE-01` 判失败。

### docs/ADOPTION-ROADMAP.md
- L7 [enforceable_by_mechanism/medium]: - 上线：G-META-01、G-TIER-01、G-SPEC-L1、G-COST-01/02。
- L10 [enforceable_by_mechanism/medium]: - 当前：已具备并接入 CI（run 46597361293）；T0 示例与降级反例已纳入测试。
- L14 [enforceable_by_mechanism/medium]: - 上线：G-DDD-01、G-BDD-01、G-TDD-01、G-TRACE-01。
- L21 [enforceable_by_mechanism/medium]: - 上线：G-ORACLE-01、G-MUT-01、G-REVIEW-01。
- L56 [enforceable_by_mechanism/medium]: - 不要把 T2 变更拆小成多个 T0 来绕过；`G-TIER-01` 会按信号与受保护路径重算。
- L72 [enforceable_by_mechanism/medium]: **S3 流程**：`uv tool install specify-cli` → `specify init . --integration <agent> --ignore-agent-tools` → `python scripts\bootstrap_spec_kit.py --root <项目> --write` → 首个 `specs/001-*` → CI 加 `sdd_check`。
- L76 [enforceable_by_mechanism/medium]: **回退**：删除 `.specify/`、`specs/`、`scripts/sdd_check.py` 与 CI 步骤即可；CLI 用 `uv tool uninstall specify-cli`。

### docs/AGENT-TEXT-AUDIT.md
- L45 [enforceable_by_mechanism/medium]: - No gate/test/config is changed by the tool.

### docs/ARCHITECTURE.md
- L57 [enforceable_by_mechanism/medium]: - 每个门禁都有 `prevents` 与 `evidence`；否则 `G-COST-02` 失败。
- L63 [enforceable_by_mechanism/medium]: | 新门禁 | `config/gates.json` + `src/vibe_delivery/gates.py` + `package.GATE_FUNCS` | `prevents`/`evidence`/成本、分级绑定、测试 |
- L64 [enforceable_by_mechanism/medium]: | 新工作表 | `config/sheets.json` + `inventory.py` + `auditors/<name>.py` + `auditors/__init__.py` | 列定义、宽度、auditor 映射、测试期望 Sheet 数 |
- L65 [enforceable_by_mechanism/medium]: | 新真值文件 | `examples/*/oracle/` + `scripts/seal_evidence.py` 重封 | `config/truth-oracle.json` 哈希、`G-ORACLE-01` |
- L66 [enforceable_by_mechanism/medium]: | 新变异体 | `config/mutation.json` | 对应测试；若等价变异体必须登记 `waiver` 与理由 |

### docs/AUTONOMY-POLICY.md
- L12 [enforceable_by_mechanism/medium]: - existing `config/tiers.json` (`compute_tier`, protected paths/signals)
- L13 [enforceable_by_mechanism/medium]: - `config/autonomy-policy.json` (one-way signals and level definitions)

### docs/CEM-CONTEXT-INDEX.md
- L5 [enforceable_by_mechanism/medium]: 五种模型中，CEM（Context-Enhanced Model）是把代码库、文档、历史证据作为上下文注入规划。本仓库已有 `config/method-stack.json`（规则上下文）与 `evidence/`（时序证据）；本索引补上**可检索**的一层，但不夸大为向量 RAG。
- L18 [enforceable_by_mechanism/medium]: - `config/*.json`（跳过 `binding.*` / `*local*`）

### docs/CHANGE-POLICY.md
- L3 [enforceable_by_mechanism/medium]: `src/vibe_delivery/change_policy.py` and `scripts/change_policy_check.py` implement a hash-bound state machine for code/workspace changes. It is self-contained in vibe-delivery and never imports from another repository.
- L75 [enforceable_by_mechanism/medium]: 5. Post-apply verification must pass non-empty checks and have zero runtime errors; a regression blocks the change.
- L87 [enforceable_by_mechanism/medium]: Verification is adapter-based: web projects may use Playwright/HTTP checks, libraries/tests may use test/build/import checks. The policy requires evidence, not a specific tool.

### docs/CI.md
- L13 [enforceable_by_mechanism/medium]: | Classify | `python scripts/classify.py` | 分级不可计算 |
- L14 [enforceable_by_mechanism/medium]: | Build | `python scripts/build_workbook.py` | 工作簿无法重建 |
- L15 [enforceable_by_mechanism/medium]: | Gates | `python scripts/audit.py` | **退出码非 0：门禁阻断** |
- L17 [enforceable_by_mechanism/medium]: | Tier matrix | `python scripts/audit_fixtures.py` | 分级矩阵不符（门禁数/成本/跳过项） |
- L40 [enforceable_by_mechanism/medium]: | `CHG-2026-003-downgrade` | 声明 T0 / 计算 T2 | **fail**（`G-TIER-01`） | 5 | 10s |
- L56 [enforceable_by_mechanism/medium]: `python scripts\check_project.py` 是上述三步的封装，返回 0 表示工具链通过（示例包被阻断时仍为 0，但会列出阻塞项）。
- L61 [enforceable_by_mechanism/medium]: 2. `G-MUT-01` 失败：补测试或登记等价变异体 waiver，**不要**调阈值。
- L62 [enforceable_by_mechanism/medium]: 3. 工作表结构失败：不要手改 xlsx，改 `inventory.py`/`config/sheets.json` 后重建。

### docs/ESTIMATION.md
- L13 [enforceable_by_mechanism/medium]: 数据在 [`config/estimates.json`](../config/estimates.json)，来源是 `reports/pilot/*/transplant.json`。
- L44 [enforceable_by_mechanism/medium]: - **T1 基准**：SSOT 实测 1.0h、10 tests 0.125s；模型给 0.85h，落在区间内。
- L52 [enforceable_by_mechanism/medium]: 2. 在 `config/estimates.json` 增加一条 `baseline`（`sample_size` +1）；
- L54 [enforceable_by_mechanism/medium]: 4. 重跑 `python scripts\estimate_change.py` 与 43+ 项测试。

### docs/EXCEL-STANDARD.md
- L5 [enforceable_by_mechanism/medium]: 事实源不是 Excel，而是 `reports/audit/<run-id>/ledger.json`。Excel 是投影，由 `python scripts\build_workbook.py` 重建；手工改会被 `audit` 判为漂移。
- L33 [enforceable_by_mechanism/medium]: - 列宽写在 `config/sheets.json` 的 `widths`，不要用“自动调整列宽”。
- L57 [enforceable_by_mechanism/medium]: 2. 第 3 行表头与 `config/sheets.json` 的 `columns` 完全一致。
- L76 [enforceable_by_mechanism/medium]: - 改内容：改 `inventory.py`（数据）或 `config/sheets.json`（列/宽度/主题），再重建。
- L78 [enforceable_by_mechanism/medium]: - 改规则：改 `auditors/<sheet>.py`，并在 `tests/` 补对应断言。
- L82 [enforceable_by_mechanism/medium]: - `D:\AI SEO\scripts\build_workbook.py`（openpyxl 样式、下拉、条件格式、表格、定义名称）

### docs/FAILURE-TO-RULE.md
- L3 [enforceable_by_mechanism/medium]: A1/A2 are implemented as **proposal-only** tooling. They never edit `config/gates.json`, tests, lint/type config, skills or docs, and they never auto-approve a change.
- L34 [enforceable_by_mechanism/medium]: - target suggestion: gate/test/lint/type/skill/docs
- L38 [enforceable_by_mechanism/medium]: - a proposal is a suggestion only; a human must approve and implement it through the normal gate/test/change-policy process
- L62 [enforceable_by_mechanism/medium]: - no automatic test/lint/skill changes

### docs/GATE-PHASES.md
- L5 [enforceable_by_mechanism/medium]: **以前：门禁是“后置全量审计”**——`audit` 在变更完成后一次跑 14 道门禁并生成账本，开发过程中容易反复跑全量 `audit`/`check_project`，既慢又重复读取。
- L12 [enforceable_by_mechanism/medium]: | `spec` | SDD（L1–L3）+ DDD | G-META-01、G-TIER-01、G-SPEC-L1/L2/L3、G-DDD-01 | 6 |
- L13 [enforceable_by_mechanism/medium]: | `test` | 上面的 + BDD + TDD + TRACE | 再加 G-BDD-01、G-TDD-01、G-TRACE-01 | 9 |
- L14 [enforceable_by_mechanism/medium]: | `verify` | 全部（Oracle/变异/成本/签核） | 再加 G-ORACLE-01、G-MUT-01、G-COST-01/02、G-REVIEW-01 | 14 |
- L29 [enforceable_by_mechanism/medium]: 3. **提交 PR 前**：跑 `--phase verify`（等价全量门禁）；`audit` 仍负责写账本与工作簿，`check_project` 仍是发布闸门。
- L35 [enforceable_by_mechanism/medium]: - `spec`/`test` 阶段不构建工作簿、不跑变异、不读 oracle 哈希；`verify` 才触发 `G-MUT-01`。
- L36 [enforceable_by_mechanism/medium]: - `G-TDD-01` 只校验证据文件，不重复执行测试；`G-MUT-01` 只在 verify 执行一次变异。
- L52 [enforceable_by_mechanism/medium]: - `audit`/`check_project` 仍是全量：它们负责账本、工作簿、STATUS，不能省略；只是**不必在开发循环里反复跑**。

### docs/GATE-POLICY.md
- L13 [enforceable_by_mechanism/medium]: - `compute_tier()` 从 `files/diff_lines/signals` 计算最小可接受分级；`declared_tier` 低于它即 `G-TIER-01` 失败。
- L14 [enforceable_by_mechanism/medium]: - 命中 `protected_paths`（`oracle/`、`config/truth-oracle.json`、`decisions/`）或 `protected_signals`（money/auth/pii/migration/api_contract/schema/oracle）一律 T2，不可降级。
- L21 [enforceable_by_mechanism/medium]: | G-META-01 | VIBE | 全部 | 1s | 是 | manifest 必填字段 | 范围/负责人不明，回滚找不到边界 |
- L22 [enforceable_by_mechanism/medium]: | G-TIER-01 | VIBE | 全部 | 2s | 是 | 声明 ≥ 计算；受保护信号强制 T2 | 高风险变更被降级跳过门禁 |
- L26 [enforceable_by_mechanism/medium]: | G-DDD-01 | DDD | T1/T2 | 8s | 是 | 上下文/统一语言/不变量 | 跨上下文同名异义 |
- L27 [enforceable_by_mechanism/medium]: | G-BDD-01 | BDD | T1/T2 | 12s | 是 | 场景↔测试映射；step 是代码 | 验收场景被对话总结掉 |
- L28 [enforceable_by_mechanism/medium]: | G-TDD-01 | TDD | T1/T2 | 15s | 是 | RED 早于 GREEN；测试哈希一致 | 删弱测试 / 同轮拟合 |
- L29 [enforceable_by_mechanism/medium]: | G-TRACE-01 | SDD | T1/T2 | 20s | 是 | REQ→决策→任务→代码→测试 | 代码来历不明，无法定位重跑范围 |
- L30 [enforceable_by_mechanism/medium]: | G-ORACLE-01 | Oracle | T2 | 5s | 是 | 真值哈希未漂移；未写 oracle/ | 同源共错 |
- L31 [enforceable_by_mechanism/medium]: | G-MUT-01 | Oracle | T2 | 120s | 是 | 变异分数 ≥0.90（存活需 waiver） | 测试陪实现演戏 |
- L32 [enforceable_by_mechanism/medium]: | G-COST-01 | Cost | 全部 | 3s | 是 | 分级总成本 ≤ 预算 | 门禁拖垮流水线，团队绕过 |
- L33 [enforceable_by_mechanism/medium]: | G-COST-02 | Cost | 全部 | 2s | 是 | 每条门禁有非空且不重复的 prevents | 方法论剧场 |
- … 7 more in JSON

### docs/GOVERNANCE-BINDING.md
- L10 [enforceable_by_mechanism/medium]: 绑定文件：`config/binding.local.json`（本地路径，git 忽略）；公开模板 `config/binding.example.json`。字段：`project{id,role,risk_tier,execution_scope}`、`governance{root,contract,state_schema,registry}`、`manager{root,contract,adapter}`。
- L31 [enforceable_by_mechanism/medium]: 备份文件：`D:\AI Agent Governance\config\project-roots.local.json.bak-<UTC 时间戳>`；注册后 registry 共 44 项。
- L76 [enforceable_by_mechanism/medium]: - `rollback/VIBE_DELIVERY-baseline-<date>.zip`：不含 `config/*.local.json` 与运行态。

### docs/LOCAL-PLUGINS.md
- L19 [enforceable_by_mechanism/medium]: `PluginHost.discover()` 会跳过 `kind: "local-cli"`，所以本地插件不会误入运行时生命周期；`scripts/local_plugin_check.py` 单独检查它们。
- L90 [enforceable_by_mechanism/medium]: - 两者共享 manifest 概念，但不要把 local-cli 插件塞进 `config/plugins.json`；host 会跳过它们。
- L99 [enforceable_by_mechanism/medium]: - 质量门禁：`specs/013-*`、`DOMAIN.md`、`features/*.feature`、`tests/test_*.py`。

### docs/METHOD-STACK.md
- L3 [enforceable_by_mechanism/medium]: 五层不是一个菜单，而是一套叠放：Vibe 提供速度，SDD/DDD/BDD/TDD 分别守住意图、边界、共识与实现纪律。配置在 `config/method-stack.json`，Excel 见 `01_方法栈`。
- L7 [enforceable_by_mechanism/medium]: | Vibe Coding | 多快能跑起来 | `manifest.json` | G-META-01、G-TIER-01 | 3s | 不得直接写受保护真值/资金路径；不得跳过分级 |
- L8 [enforceable_by_mechanism/medium]: | SDD | 做什么、为什么、算不算完成 | `spec.json` + `trace.json` | G-SPEC-L1/L2/L3、G-TRACE-01 | 31s | 不得为适配实现而改写规范；变更只走 `change_entry` |
- L9 [enforceable_by_mechanism/medium]: | DDD | 边界在哪、语言是否统一 | `ddd.json` | G-DDD-01 | 8s | 不得跨上下文共享可变模型；不变量不得只写在注释里 |
- L10 [enforceable_by_mechanism/medium]: | BDD | 行为是否符合共识 | `features/*.feature` + `steps.py` | G-BDD-01 | 12s | 不得用 prompt 代替 step definitions |
- L11 [enforceable_by_mechanism/medium]: | TDD | 这一小步写得对不对 | `tests/` + `evidence/tdd.json` | G-TDD-01、G-MUT-01 | 135s | 不得删弱测试；不得同轮写测试与实现 |
- L25 [enforceable_by_mechanism/medium]: | 同源共错 | 实现、测试、验收由同一 Agent 解释后一起偏离 | `oracle/` 只读真值 + 哈希登记（G-ORACLE-01）+ 变异测试（G-MUT-01） |
- L26 [enforceable_by_mechanism/medium]: | 方法论剧场 | 门禁齐全但无一道能防真实失败 | `G-COST-02` 要求每条 `prevents` 非空且不重复；`G-COST-01` 控预算 |
- L45 [enforceable_by_mechanism/medium]: | 追踪链 | `trace.json` 五段链路 + `G-TRACE-01` |
- L47 [enforceable_by_mechanism/medium]: | 不允许同轮写测试与实现 | `G-TDD-01` 时序 + 哈希一致性 |
- L48 [enforceable_by_mechanism/medium]: | 真值在 Agent 控制范围外 | `oracle/` + `config/truth-oracle.json` 哈希 |

### docs/MIGRATION-UAM-TO-PDM-TDM.md
- L39 [enforceable_by_mechanism/medium]: 对应门禁：`G-SPEC-L1/L2/L3`、`G-DDD-01`、`G-BDD-01`、`G-TDD-01`、`G-TRACE-01`、`G-ORACLE-01`、`G-MUT-01`、`G-REVIEW-01` 等 14 道。

### docs/MODEL-MAPPING.md
- L25 [enforceable_by_mechanism/medium]: | 变更意图与范围 | `manifest.json`、`G-META-01` |
- L26 [enforceable_by_mechanism/medium]: | 分级规划 | `config/tiers.json`、`G-TIER-01` |
- L28 [enforceable_by_mechanism/medium]: | 领域边界 | `ddd.json`、`G-DDD-01` |
- L29 [enforceable_by_mechanism/medium]: | 追踪链 | `trace.json`、`G-TRACE-01` |
- L30 [enforceable_by_mechanism/medium]: | 成本/价值 | `G-COST-01/02` |
- L31 [enforceable_by_mechanism/medium]: | 真值签核 | `oracle/`、`decisions/`、`G-REVIEW-01` |
- L37 [enforceable_by_mechanism/medium]: | 行为场景 | `features/*.feature`、`G-BDD-01` |
- L38 [enforceable_by_mechanism/medium]: | 红绿证据 | `evidence/tdd.json`（时序 + 测试哈希）、`G-TDD-01` |
- L39 [enforceable_by_mechanism/medium]: | 变异测试 | `mutants.json` / `config/mutation.json`、`G-MUT-01` |
- L40 [enforceable_by_mechanism/medium]: | 真值 oracle | `oracle/truth-oracle.json` 哈希登记、`G-ORACLE-01` |
- L47 [enforceable_by_mechanism/medium]: | 方法栈约束 | `config/method-stack.json` |
- L49 [enforceable_by_mechanism/medium]: | 轻量检索 | `scripts/build_context_index.py` → `reports/context-index.json` |

### docs/ONBOARDING.md
- L73 [enforceable_by_mechanism/medium]: - **只补文档不补测试**：`G-BDD-01`/`G-TDD-01` 会失败。
- L75 [enforceable_by_mechanism/medium]: - **把 T2 写成 T0**：`G-TIER-01` 会按信号/路径重算并拒绝。
- L76 [enforceable_by_mechanism/medium]: - **真值与实现一起改**：`G-ORACLE-01` 会报哈希漂移；先改真值并签核。

### docs/ONE-CLICK-ENABLE.md
- L24 [enforceable_by_mechanism/medium]: | 机检 | `scripts/sdd_check.py` | SDD 产物/FR/任务/checklist |
- L25 [enforceable_by_mechanism/medium]: | 机检 | `scripts/governance_selfcheck.py` | 变更包/BDD 映射/TDD 哈希/trace |
- L26 [enforceable_by_mechanism/medium]: | BDD 执行 | `scripts/bdd_run.py` | 按 `@test` 绑定运行场景 |

### docs/PILOT-PLAN.md
- L20 [enforceable_by_mechanism/medium]: | D1 | 按 `manifest.json` 建档，`python scripts\classify.py` 确认分级 | 分级结论 + 依据 |
- L24 [enforceable_by_mechanism/medium]: | D9 | 真值包登记（决策表/契约/黄金样本） | `config/truth-oracle.json` 哈希 |
- L68 [enforceable_by_mechanism/medium]: - 形成一页复盘：哪道门禁最有用、哪道最该删/降级（对应 `G-COST-02`）。
- L74 [enforceable_by_mechanism/medium]: - 若团队用“拆分变更”绕过 T2：检查 `G-TIER-01` 信号覆盖，补受保护路径。

### docs/PLANNING.md
- L7 [enforceable_by_mechanism/medium]: 参考 [`config/backlog.example.json`](../config/backlog.example.json)：

### docs/PLUGIN-ADMISSION.md
- L7 [enforceable_by_mechanism/medium]: - 关掉它会绕过治理：14 道门禁（尤其 TIER/SPEC/TDD/MUT/ORACLE/REVIEW）、`audit`、`check_project`、账本、`STATUS.json`。
- L75 [enforceable_by_mechanism/medium]: - 外部来源目前只校验 `plugin.sig` 是否存在；是否被信任还取决于 `config/plugin-trust.json` 的公钥与 `require_signature`。

### docs/PLUGIN-ARCHITECTURE.md
- L13 [enforceable_by_mechanism/medium]: | plugin manager（enable/disable/install） | `PluginHost.enable/disable/reload` + `config/plugins.json` |
- L49 [enforceable_by_mechanism/medium]: - 当前态在 `config/plugins.json`：
- L179 [enforceable_by_mechanism/medium]: 4. 在 `config/plugins.json` 的 `enabled` 中加入 `<id>`（或 `plugins --enable`）；
- L180 [enforceable_by_mechanism/medium]: 5. 跑 `python scripts\plugin_cli.py tools` 与单元测试。
- L200 [enforceable_by_mechanism/medium]: - `PluginHost.fingerprint()`：对 `plugins/**` 文件内容 + `config/plugins.json` + `config/plugin-trust.json` 做 sha256。
- L228 [enforceable_by_mechanism/medium]: - 配置：`config/plugin-trust.json`
- L255 [enforceable_by_mechanism/medium]: - manifest 使用 `kind: "local-cli"`；`PluginHost.discover()` 会跳过它们，`config/plugins.json` 不应列出它们。
- L258 [enforceable_by_mechanism/medium]: - 脚手架：`python scripts\new_plugin.py --id <id> --write`
- L259 [enforceable_by_mechanism/medium]: - 检查：`python scripts\local_plugin_check.py --plugin plugins\<id> --run`

### docs/SPEC-KIT-ASSESSMENT.md
- L10 [enforceable_by_mechanism/medium]: | 机器强制 | `audit` / 14 gates / `check_project` / CI | `sdd_check`（20）+ `governance_selfcheck`（31）/ CI |
- L11 [enforceable_by_mechanism/medium]: | `.specify/` | 无 | 有（手工 constitution，无官方 scripts/templates） |
- L49 [enforceable_by_mechanism/medium]: 新增 `scripts/sdd_joint_check.py`：

### docs/TRUTH-ORACLE.md
- L18 [enforceable_by_mechanism/medium]: 登记在 `config/truth-oracle.json`：每份文件的 sha256、`agent_writable=false`、`forbidden_writes`。`G-ORACLE-01` 每次审计重算哈希；任何漂移即失败。
- L28 [enforceable_by_mechanism/medium]: 1. 重算 4 份真值哈希写入 `config/truth-oracle.json`；
- L29 [enforceable_by_mechanism/medium]: 2. 用当前 `manifest.json` 与测试文件哈希生成 `evidence/tdd.json`（红绿两阶段同哈希）；
- L32 [enforceable_by_mechanism/medium]: 顺序纪律：**先改真值 → 再签核 → 再改实现与测试**。反过来做，`G-ORACLE-01` 或 `G-REVIEW-01` 会失败。
- L38 [enforceable_by_mechanism/medium]: 1. 读 `config/mutation.json` 的目标模块与测试模块；
- L57 [enforceable_by_mechanism/medium]: - **首轮（v1.0.0）**：分数 `5/6 = 0.833`，阈值 `0.90` → `G-MUT-01` fail → 变更包 `blocked`。MUT-06 存活说明测试只覆盖了“超窗口的老用户”，没有覆盖“窗口内但已支付”的人；删除支付校验后所有测试仍绿，正是 PDF 所说的“测试陪实现演戏”。
- L65 [enforceable_by_mechanism/medium]: - 变异运行 120s 计入 T2 预算；若真实项目测试更慢，需要缓存或抽样，并在 `G-COST-01` 里显式调整预算（走决策记录）。

### docs/VERIFICATION-ADAPTERS.md
- L38 [enforceable_by_mechanism/medium]: - `reports\verification\unit-tests\VERIFICATION.json`

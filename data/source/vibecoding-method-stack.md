# VibeCoding 驱动开发方法汇总 · 拆解底稿

来源：`idea/VibeCoding：驱动开发方法汇总.pdf`（6 页）。本文是按页拆出的可执行结论，以及每条结论在本项目中的落点。PDF 为 slide 式排版，原文带页码，下列“页码”指 PDF 页序。

## 第 1 页 · SDD 四阶段与“活规范”

原文要点：

1. SDD 把开发拆成四个有检查点的阶段：**Specify → Plan → Tasks → Implement**，每阶段输出下一阶段输入。
2. Specify 必须含：用户故事（意图与价值）、验收标准（可观察、可测试）、功能/非功能需求、**显式边缘案例**；“规范中没写的功能，就不会出现在最终产品里”。
3. Plan 把规范转成架构、技术栈与实现序列，技术选择必须可追溯到规范。
4. Tasks 拆到“可独立实现和验证”，形成有序检查清单。
5. Implement 每完成一个任务都要对照规范验证，而不是“代码跑通就算完成”。
6. 规范是“活”的：变更入口永远是规范，不是散落代码或聊天记录。
7. 可以从 L1 极简规范（字段 + 基本校验，5 分钟）起步，逐步升到 L2/L3；要接受“爬坡期”（有团队首月耗时 +30%，第三个月 −40%）。
8. 其他范式：TDD 管“行为对不对”，BDD 管“行为是否符合预期”，DDD 管“边界与语言”，契约驱动管“接口承诺”，Plan Mode 管“执行前对齐”。

本项目落点：

- `L1/L2/L3` → `config/policy.json` 的 `spec_levels` 与 `G-SPEC-L1/L2/L3`。
- 用户故事/验收/边缘案例 → `examples/CHG-2026-001-coupon/spec.json` 的 `requirements[]`。
- “规范没写就不出现” → `G-TRACE-01` 要求每条 REQ 有任务、代码、测试。
- 爬坡期与成本 → `G-COST-01` 预算 + T0/T1/T2 分档（见 `docs/GATE-POLICY.md`）。

## 第 2 页 · 四层各守一段 + Vibe Coding 的四个结构性弱点

原文要点：

1. Vibe Coding 的本质是意图对齐，快在原型，但在生产级系统暴露四个弱点：
   - **上下文腐烂**：对话一长注意力分散，新开对话状态丢失；
   - **隐性假设**：AI 悄悄做假设，复杂业务里是定时炸弹；
   - **审查瘫痪**：几分钟上万行，逐行 review 不现实；
   - **不可复现**：没有稳定规范当种子，Reroll 结果漂移。
2. SDD 针对这四个弱点：规范是独立于对话的存档点；边缘案例显式化；建立规范→任务→代码/测试追踪链；Spec 稳了代码才是可抛弃消耗品。
3. 一句话：Vibe Coding 负责“生成”的效率，SDD 负责“生成什么”和“生成得对不对”的可控性。

本项目落点：

- 上下文腐烂 → `spec.json` 为独立锚点，`G-SPEC-L1` 防止只有 prompt。
- 隐性假设 → `edge_cases` 缺失即 `G-SPEC-L2` 失败。
- 审查瘫痪 → 审查对象变为“是否满足可测条件”，由 `G-BDD-01`/`G-TDD-01` 机器检查。
- 不可复现 → `evidence/tdd.json` 记录红绿时序与测试哈希，Reroll 有种子。

## 第 3 页 · 叠一套而不是选一个

原文要点：

1. 方法论栈分层：SDD 是“契约层”（该不该做、边界在哪）；DDD 是“边界与语言层”；BDD 是“共识层”；TDD 是“实现纪律层”；Vibe 提供生成速度，被约束而不是被取代。
2. SDD 单独运行的致命弱点：文字无法直接执行，Agent 会按模糊规范形成自己的解读，构建出内部一致却偏离本意的代码。
3. DDD 为 SDD 提供领域锚点；引用 ICSE 2026 实证（214 次提交、77 段 AI 对话）：架构契约 + 形式化规范 + 领域模型序列化能提升 DDD 遵循度。
4. BDD 把验收标准翻译成 Agent 能精确执行的 Gherkin；关键约束：Agent 可生成 Gherkin，**step definitions 必须仍然是代码**，否则多步场景会被“总结”掉。
5. TDD 是 Agent 的“超能力”，但核心反模式是 **Agent 删除或弱化测试来让它们通过**；TDD 必须被 hook 强制执行（如 TDD-Guard 在 PreToolUse 阻止“没有失败测试的实现”和“过度实现”）。
6. 同源共错（common-mode error）：实现、测试、验收都由同一 Agent 解释时，流水线可以一致通过却一起偏离业务本质。例子：优惠券“新用户首单满 100 减 20”，Agent 把“新用户”解释成“注册 7 天内”，测试也配合这个错误解释通过。

本项目落点：

- 五层职责与越界项 → `config/method-stack.json`，Excel `01_方法栈`。
- step definitions 必须是代码 → `G-BDD-01` 检查 `features/steps.py`，出现 `prompt/llm/openai` 判失败。
- 测试被弱化 → `G-TDD-01` 检查红绿两阶段 `test_sha256` 一致且与当前文件一致。
- 同源共错 → 真值包 + `G-ORACLE-01` + `G-MUT-01`；示例里“新用户窗口”正是 PDF 举的例子。

## 第 4 页 · 真值包与可操作工作流

原文要点：

1. 四种方法各自无法单独解决同源共错：SDD 的规范可被 Agent 一起改写；BDD 的真值仍来自 Agent 理解；TDD 的测试可刚好配合错误实现；DDD 的边界内不变量需独立守护。
2. 解法：把“真值”放在 Agent 控制范围之外。最小真值包 = 业务决策表、API 契约、黄金样本、受保护业务规则（资金上限、权限范围、状态转换）；Agent 可读不可改。流水线从独立仓库或签名制品拉取。
3. 用变异测试检验测试本身：故意删掉“新用户校验”或放宽退款上限，若测试仍通过，说明测试在“陪实现演戏”。
4. 工作流：入口是 RFC/PRD 而不是一句 vibe prompt → 分解为限界上下文工作单元（DDD 提供边界、语言、不变量）→ 每个单元带 DDD 边界元数据、BDD Gherkin、任务依赖 → RED→GREEN→REFACTOR，TDD 工具强制 → BDD 外层验收、TDD 内层实现。
5. 时序纪律：**不允许同一轮次同时写测试与实现**，必须强制检查点：测试先失败（RED 被确认），才允许写实现。
6. SDD 的角色是贯穿始终的追踪链：需求条目→设计决策→任务→代码 Diff→测试，目的是回答“代码为什么存在、测试保护哪条风险、规则变更后哪些用例必须重跑”。

本项目落点：

- 四类真值 → `oracle/business-rules.json`、`oracle/api-contract.json`、`oracle/golden-samples.jsonl`、`oracle/protected-rules.md`。
- 变异测试 → `src/vibe_delivery/mutation.py` + `config/mutation.json` 六个变异体。
- 同轮拟合 → `G-TDD-01` 的 `red.at < green.at`、exit code 与哈希检查。
- 追踪链字段 → `trace.json` 的 req/decision/task/files/tests。

## 第 5 页 · 成本权衡与风险分层

原文要点：

1. 融合深度必须匹配任务风险，否则陷入“方法论剧场”。
2. 判断框架：TDD 适用于逻辑分支多、输入输出契约明确、错误暴露周期长的代码；不适合 UI 布局、一次性脚本、目标不清的探索。SDD 的适用门槛是“多文件、跨服务边界、需要初级工程师写设计文档才能说清”；diff 能用一句话说清就跳过 SDD。
3. 成本意识：只保留能防止一次失败、或能提供值得其延迟的证据的门禁；等待、误报阻塞、重复检查、人工接管、维护成本都要计入。
4. 起步路径：低风险 = Vibe + 事后审查；中等风险 = 轻量 SDD（每故事一份短规范）+ BDD 场景；高风险/核心域 = DDD 边界 + SDD 规范链 + BDD 可执行验收 + hook 强制 TDD + 独立真值 oracle + 变异测试门禁。
5. 最终形态：每一层约束都落在 Agent 无法自己松绑的位置——SDD 管意图不漂移、DDD 管边界不融化、BDD 管行为共识不丢失、TDD 管实现不偷偷弱化验证。

本项目落点：

- 风险分层 → `config/tiers.json` 的 T0/T1/T2 与预算 60/300/900 秒。
- 门禁价值 → `G-COST-02` 要求每条 `prevents` 非空且不重复。
- “Agent 无法自己松绑” → 真值只读、门禁配置独立、T2 需人签核。

## 第 6 页 · 轻量标准下放与 pipeline 四层

原文要点：

1. 轻量版关键：同一套标准按风险分层，用工具强制化，而不是给每个 pipeline 手写规则。
2. Greenbar：最佳实践缺失时直接构建失败；核心是 blast radius 分层 trivial/scoped/critical，层级决定哪些门禁必须通过；`greenbar gate <tier>` 接入 CI 与分支保护后，跳过流程本身就是失败构建。
3. 轻量 SDD 工具：LightSpec（OpenSpec 的轻量 fork，分离 `specs/` 当前事实与 `changes/` 提议变更，使规范 diff 显式可审计）、LeanSpec（`lean-spec validate` 作为 pipeline 普通步骤）。
4. 四层 pipeline（快反馈在前、慢测试在后）：
   - 第一层：秒级/分钟级快检（格式、Schema、`lean-spec validate`、lint）；
   - 第二层：逻辑正确性（单元测试 + 契约测试）；
   - 第三层：行为验收（关键 Gherkin 场景必须有对应测试且通过，逐条映射到 TDD 用例）；
   - 第四层：证据与风险（覆盖率、安全扫描、生成物一致性 + Code Owner 人工批准）。
5. 落地顺序：先在快检层加规范 lint → 用 Greenbar 给现有 pipeline 标 tier → 只在真有业务规则的模块引入 Gherkin → 判断标准始终是“能防止一次真实失败，或提供值得其延迟的证据”。

本项目落点：

- blast radius → `config/tiers.json`（trivial/scoped/critical 对应 T0/T1/T2）。
- 四层 pipeline → Excel `08_落地路线图` 的 P0–P3；P0 对应快检，P1 对应逻辑/行为，P2 对应证据与风险，P3 接 CI。
- 规范 diff 可审计 → `change_entry` 字段声明 `specs/... -> changes/...`。
- 跳过流程即失败 → 当前缺口 A-001；`scripts/check_project.py` 已把 audit 作为硬步骤，CI 接入列入 P3。

## 拆解后的取舍（明确不做的）

| 原文概念 | 本项目取舍 | 原因 |
|---|---|---|
| 完整 DDD 建模（聚合/仓储/事件风暴） | 只保留限界上下文、统一语言、不变量三件套 | 门禁需要可机检的最小集合，完整建模不产生可验证差异 |
| 覆盖率门禁 | 未纳入 14 道门禁 | 覆盖率可被“无效断言”刷高；以变异分数替代 |
| 多语言/多仓库变异 | 单文件源码替换 | 首版聚焦可验证闭环，跨文件变异列入后续 |
| Plan Mode | 未单独建门禁 | 其价值被 `spec.json` + `tasks.json` + `G-SPEC-L1` 覆盖 |
| 契约测试全量执行 | 只校验契约文件存在与结构 | 真实契约测试需要运行态服务，留待试点项目接入 |

## 参考

- PDF 原文：`D:\AI coding\idea\VibeCoding：驱动开发方法汇总.pdf`
- 工作簿规范参照：`D:\AI SEO\artifacts\AI_SEO_内容审核工作簿.xlsx`、`D:\AI SEO\reports\executive-brief-20261201\AI_SEO_EXECUTIVE_BRIEF.xlsx`
- 治理契约：`D:\AI Agent Governance\docs\SYSTEM-MODEL.md`、`docs/DOCUMENTATION-CONTRACT.md`
- 控制面契约：`D:\AI Agent Manager\ADAPTER.md`

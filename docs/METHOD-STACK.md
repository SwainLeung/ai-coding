# Method Stack

五层不是一个菜单，而是一套叠放：Vibe 提供速度，SDD/DDD/BDD/TDD 分别守住意图、边界、共识与实现纪律。配置在 `config/method-stack.json`，Excel 见 `01_方法栈`。

| 层 | 回答的问题 | 产出物 | 门禁 | 成本 | 不能做什么 |
|---|---|---|---|---|---|
| Vibe Coding | 多快能跑起来 | `manifest.json` | G-META-01、G-TIER-01 | 3s | 不得直接写受保护真值/资金路径；不得跳过分级 |
| SDD | 做什么、为什么、算不算完成 | `spec.json` + `trace.json` | G-SPEC-L1/L2/L3、G-TRACE-01 | 31s | 不得为适配实现而改写规范；变更只走 `change_entry` |
| DDD | 边界在哪、语言是否统一 | `ddd.json` | G-DDD-01 | 8s | 不得跨上下文共享可变模型；不变量不得只写在注释里 |
| BDD | 行为是否符合共识 | `features/*.feature` + `steps.py` | G-BDD-01 | 12s | 不得用 prompt 代替 step definitions |
| TDD | 这一小步写得对不对 | `tests/` + `evidence/tdd.json` | G-TDD-01、G-MUT-01 | 135s | 不得删弱测试；不得同轮写测试与实现 |

## 为什么这样分工

- **SDD 单独会漂**：文字无法直接执行，Agent 会构建“内部一致但偏离本意”的实现（PDF p3）。
- **DDD 给锚点**：限界上下文与统一语言让每条规范有归属领域和精确术语。
- **BDD 给共识**：Gherkin 是 Agent 能精确执行的验收语言，但 step 必须是代码，否则多步场景会被“总结”掉。
- **TDD 给纪律**：Agent 最危险的反模式是删除/弱化测试来通过；所以红绿时序与测试哈希要留证。
- **Vibe 不被取代**：它提供生成速度；四层决定速度朝哪个方向、在多宽轨道内释放。

## 三个结构性风险与控制

| 风险 | 表现 | 控制 |
|---|---|---|
| 同源共错 | 实现、测试、验收由同一 Agent 解释后一起偏离 | `oracle/` 只读真值 + 哈希登记（G-ORACLE-01）+ 变异测试（G-MUT-01） |
| 方法论剧场 | 门禁齐全但无一道能防真实失败 | `G-COST-02` 要求每条 `prevents` 非空且不重复；`G-COST-01` 控预算 |
| 上下文腐烂 | 对话一长状态丢失 | `spec.json` 是独立于对话的存档点；Reroll 以 spec 版本为种子 |

## 分层不是“全都上”

按 PDF p5 的成本判断：

- diff 能用一句话说清 → 跳过 SDD，走 T0。
- 多文件、跨服务边界、需要写设计文档 → 至少 T1（SDD L2 + DDD + BDD + TDD）。
- 资金/权限/隐私/迁移/API 契约/触及真值 → T2（完整栈 + ORACLE + MUT + 人工签核）。

本项目的示例 `CHG-2026-001` 因命中 `money` 与 `api_contract` 被判 T2，因此即便改动只有 4 个文件，也必须跑变异测试与签核。这正是“深度匹配风险”，而不是“文件少就轻”。

## 与 PDF 的对应

| PDF 结论 | 本项目实现 |
|---|---|
| 规范是活的事实源 | `spec_version` + `change_entry` + `G-SPEC-L3` |
| 边缘案例显式化 | `requirements[].edge_cases`，缺失即 fail |
| 追踪链 | `trace.json` 五段链路 + `G-TRACE-01` |
| step definitions 必须是代码 | `features/steps.py` 检查，禁 prompt/LLM 调用 |
| 不允许同轮写测试与实现 | `G-TDD-01` 时序 + 哈希一致性 |
| 真值在 Agent 控制范围外 | `oracle/` + `config/truth-oracle.json` 哈希 |
| 变异测试检验测试可信度 | `mutation.py` 六个变异体，阈值 0.90 |
| 按 blast radius 分层 | `T0/T1/T2` + 预算 + 签核 |

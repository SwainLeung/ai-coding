# 五种 Vibe Coding 模型与本仓库的映射

> 定位：本仓库是 **PDM + TDM 的参考实现**，以 **CEM 作为增强**；**不声称**覆盖五种模型的完整实现，也不作为“Vibe Coding 已被形式化”的主要学术支撑。
> 形式化与分类学的直接来源：arXiv:2510.12399《A Survey of Vibe Coding with Large Language Models》。
> 决策依据：`idea/261217 vb的5大模型.txt`（2026-12-17）。

## 1. 结论与生态位

| 模型 | 本仓库角色 | 状态 |
|---|---|---|
| **UAM**（Unconstrained Automation） | **不做执行模式**；只作为迁移对照与风险基线 | 边界外 |
| **ICCM**（Iterative Conversational Collaboration） | 不做对话收敛引擎；仅保留人工审批节点 | 边界外 |
| **PDM**（Planning-Driven） | 核心：spec/DDD/trace/分级规划 + 门禁 | 参考实现 |
| **TDM**（Test-Driven） | 核心：BDD 场景、TDD 红绿、变异、oracle | 参考实现 |
| **CEM**（Context-Enhanced） | 增强：方法栈上下文、证据归档、**轻量上下文索引** | 部分实现 |

仓库不提供 UAM/ICCM 的“快速通道”或对话状态机——这与“门禁阻断、可审计”的核心价值相冲突。它们通过**边界说明**与**迁移示例**纳入，而不是通过代码覆盖。

## 2. 逐模型映射

### PDM — Planning-Driven（核心）

| 机制 | 文件 / 门禁 |
|---|---|
| 变更意图与范围 | `manifest.json`、`G-META-01` |
| 分级规划 | `config/tiers.json`、`G-TIER-01` |
| 规范四级字段 | `spec.json`、`G-SPEC-L1/L2/L3` |
| 领域边界 | `ddd.json`、`G-DDD-01` |
| 追踪链 | `trace.json`、`G-TRACE-01` |
| 成本/价值 | `G-COST-01/02` |
| 真值签核 | `oracle/`、`decisions/`、`G-REVIEW-01` |

### TDM — Test-Driven（核心）

| 机制 | 文件 / 门禁 |
|---|---|
| 行为场景 | `features/*.feature`、`G-BDD-01` |
| 红绿证据 | `evidence/tdd.json`（时序 + 测试哈希）、`G-TDD-01` |
| 变异测试 | `mutants.json` / `config/mutation.json`、`G-MUT-01` |
| 真值 oracle | `oracle/truth-oracle.json` 哈希登记、`G-ORACLE-01` |
| 阻断闭环 | `blocked → 补测试 → pass` 的账本记录 |

### CEM — Context-Enhanced（增强）

| 机制 | 文件 |
|---|---|
| 方法栈约束 | `config/method-stack.json` |
| 变更上下文 | `spec/DDD/feature/evidence` 归档 |
| 轻量检索 | `scripts/build_context_index.py` → `reports/context-index.json` |
| 试点上下文 | `reports/pilot/*/transplant.json` |

限制：当前是**关键词检索**，不是向量 RAG；未接入代码库 AST 索引或文档嵌入。详见 [CEM-CONTEXT-INDEX.md](CEM-CONTEXT-INDEX.md)。

### UAM — Unconstrained Automation（边界外）

UAM 的特征是“尽量不审查、以功能测试验收”。本仓库**不实现**：

- 无门禁快速通道；
- 接受技术债的免审计标记；
- 以“能跑”替代 oracle/变异。

适用场景与风险：原型验证、一次性脚本、无资金/权限/数据风险的探索。若需要，先走 T0（文档/格式）或留在本仓库之外；迁移路径见 [MIGRATION-UAM-TO-PDM-TDM.md](MIGRATION-UAM-TO-PDM-TDM.md)。

### ICCM — Iterative Conversational Collaboration（边界外）

ICCM 的特征是“人审 + 多轮对话收敛”。本仓库仅保留：

- T2/P3 的人工审批与签核（`decisions/`）；
- 需求澄清后的 `spec.json` 落盘。

**不实现**：对话历史状态机、收敛度度量、多轮会话证据。原因：这些属于交互层，与门禁层的“确定性证据”职责不同；强行纳入会让 `evidence/` 变成聊天记录。

## 3. 选择决策树

```text
变更是否影响资金/权限/真值/迁移？
├─ 是 → T2：PDM + TDM + oracle + 变异 + 签核
└─ 否 → 是否有行为变更？
   ├─ 是 → T1：PDM + DDD + BDD + TDD
   └─ 否 → T0：文档/格式快检
```

- 想要“UAM 式先跑起来”：用 T0 或仓库外的沙箱；不要降低 T1/T2 门禁。
- 需要“ICCM 式多轮讨论”：在进入本仓库前完成澄清，把结论写入 `spec.json`；仓库只接收确定性输入。

## 4. 学术表述边界

可以这样描述本仓库：

> 一个可执行、可审计的 PDM+TDM 参考实现，带 CEM 增强；对 UAM/ICCM 给出边界与迁移对照。

不应这样描述：

> 一个覆盖五种 Vibe Coding 模型的完整实现，或对五种模型分类体系的实证检验。

形式化主张的支撑是 arXiv:2510.12399 及其后续研究；本仓库提供的是工程侧的可复现案例。

## 5. 相关

- [CEM 上下文索引](CEM-CONTEXT-INDEX.md)
- [UAM→PDM/TDM 迁移示例](MIGRATION-UAM-TO-PDM-TDM.md)
- [方法与门禁](../README.md)

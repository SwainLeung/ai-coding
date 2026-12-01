# Truth Oracle and Mutation

## 为什么需要“真值”

PDF p3–p4 的核心警告是**同源共错**：当实现、测试、验收标准都由同一个 Agent 解释时，流水线可以一致通过，却一起偏离业务本质。四种方法都无法单独解决：规范可被一起改写、Gherkin 的真值仍来自 Agent、测试可以刚好配合错误实现、边界内的不变量需要独立守护。

解法：把真值放在 Agent 控制范围之外，最小集合为**业务决策表、API 契约、黄金样本、受保护业务规则**。

## 本项目的真值包

| ID | 文件 | 类型 | 内容 | 谁可写 |
|---|---|---|---|---|
| ORC-01 | `business-rules.json` | 业务决策表 | 新用户/门槛/优惠/上限四条规则 + 禁止变更清单 | product-owner |
| ORC-02 | `api-contract.json` | API 契约 | 请求/响应/错误码与取值范围 | api-owner |
| ORC-03 | `golden-samples.jsonl` | 黄金样本 | 6 组输入→期望输出 | product-owner |
| ORC-04 | `protected-rules.md` | 受保护规则 | 人可读的不变量与变更顺序 | product-owner |

登记在 `config/truth-oracle.json`：每份文件的 sha256、`agent_writable=false`、`forbidden_writes`。`G-ORACLE-01` 每次审计重算哈希；任何漂移即失败。

## 封存流程

```powershell
python scripts\seal_evidence.py
```

该脚本只做三件事：

1. 重算 4 份真值哈希写入 `config/truth-oracle.json`；
2. 用当前 `manifest.json` 与测试文件哈希生成 `evidence/tdd.json`（红绿两阶段同哈希）；
3. 生成 3 份决策记录，`artifact_sha256.manifest` 绑定当前 manifest。

顺序纪律：**先改真值 → 再签核 → 再改实现与测试**。反过来做，`G-ORACLE-01` 或 `G-REVIEW-01` 会失败。

## 变异测试怎么跑

`src/vibe_delivery/mutation.py` 是源码级、无外部依赖的最小实现：

1. 读 `config/mutation.json` 的目标模块与测试模块；
2. 对每个变异体，把 `old` 片段替换成 `new`，写入临时目录；
3. 以原模块名加载变异实现，强制清空 `sys.modules` 缓存后重新导入测试模块；
4. 用 `unittest` 跑整套测试：**任何失败/错误 = killed**，全绿 = survived；
5. 恢复原模块与 `sys.path`，返回 `{total, killed, survived, errors, score, results[]}`。

六个变异体（示例）：

| ID | 变异 | 期望 | 说明 |
|---|---|---|---|
| MUT-01 | 新用户窗口 7→14 天 | 杀死 | 第 8 天边界测试 |
| MUT-02 | 门槛 10000→8000 分 | 杀死 | 9999 分边界 |
| MUT-03 | 优惠 2000→1500 分 | 杀死 | 正常报价断言 |
| MUT-04 | `<=` 改 `<` | 杀死 | 第 7 天边界 |
| MUT-05 | 忽略累计上限 | 杀死 | 已用 4500 分 |
| MUT-06 | 移除“已支付订单”校验 | 杀死（修复后） | 首轮存活，补“注册 7 天内但已支付”测试后杀死 |

## 结果与修复记录

- **首轮（v1.0.0）**：分数 `5/6 = 0.833`，阈值 `0.90` → `G-MUT-01` fail → 变更包 `blocked`。MUT-06 存活说明测试只覆盖了“超窗口的老用户”，没有覆盖“窗口内但已支付”的人；删除支付校验后所有测试仍绿，正是 PDF 所说的“测试陪实现演戏”。
- **修复（v1.1.0）**：补 `test_paid_user_within_window_gets_nothing`（断言 `is_new_user(3, True) == False` 且报价为 0），MUT-06 被杀死，分数 `6/6 = 1.0`，门禁转 PASS。
- **没有做的事**：没有调低阈值，也没有给非等价变异体登记 waiver。阻断账本与首轮结果保留在 `reports/audit/` 与 `CHANGELOG.md`，可对照“阻断→修复→复跑”。

## 已知限制

- 只支持单文件字符串替换；跨文件、结构性变异（如交换参数顺序）未实现。
- 不自动识别等价变异体；等价判定需要人给出 waiver 理由，并进入台账。
- 变异运行 120s 计入 T2 预算；若真实项目测试更慢，需要缓存或抽样，并在 `G-COST-01` 里显式调整预算（走决策记录）。
- 变异测试证明“测试能发现这类改动”，不证明“规则本身正确”。规则正确性来自真值包与人工签核。

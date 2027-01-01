# 插件准入（Plugin Admission）

默认是内置模块；只有同时满足“可选、契约稳定、可独立启停”的板块才升级为插件。红线优先于评分。

## 1. 红线（任一命中即拒绝）

- 关掉它会绕过治理：14 道门禁（尤其 TIER/SPEC/TDD/MUT/ORACLE/REVIEW）、`audit`、`check_project`、账本、`STATUS.json`。
- 它是事实源/安全边界：truth oracle 校验、审批记录完整性、tier 计算、workbook/inventory 事实数据。
- 每次运行都必须存在。
- 它需要修改受保护状态：`oracle/`、账本、`STATUS`、信任配置、审批记录。
- 禁用后会让门禁从 fail 变成 pass。

`governance` 插件只**暴露** `gate_checkpoint` 工具；门禁逻辑仍是核心。禁用该插件后 `audit` 仍会跑全部门禁。

## 2. 评分卡（8 项，各 1 分）

| 项 | 问题 |
|---|---|
| optional | 禁用后核心仍完整工作？ |
| stable_contract | 能用服务名/版本 + 工具 Schema 描述？ |
| independent_lifecycle | 需要独立启用/停用/重载/升级？ |
| failure_isolation | 失败可回滚且不污染核心？ |
| testable | 有契约测试与参数校验？ |
| dependency_external | 依赖可外置，不压进核心？ |
| independent_owner | 不同 owner / 发布节奏？ |
| reuse_value | 有复用或第三方扩展价值？ |

**≥6 分且无红线 → 可做插件；3–5 分 → 先做内部模块；≤2 分 → 不做。** 阈值与条目写在 `plugins/plugin-policy.json`。

## 3. 机器可执行的准入 lint

```powershell
python scripts\plugin_admission.py
python scripts\plugin_admission.py --report reports\plugin-admission.json
```

检查项：

1. manifest 必填字段、id 格式、版本 semver；
2. 红线：id 是否核心、`provides` 是否命中禁止能力、工具名是否命中禁止前缀；
3. 工具数量上限（默认 3）；
4. 来源：`source` 必须在 allowed_sources；外部来源必须带 `plugin.sig`；
5. 运行时一致性：manifest 声明的 tools 必须等于插件实际注册的 tools；
6. 运行时加载：依赖/签名/apply 失败会作为 lint 错误（退出码 1）。

CI 已加入 `Plugin admission lint` 步骤（`.github/workflows/ci.yml`）。

## 4. 人工准入（lint 不能替代）

- 红线与评分卡评审（记录到 PR/变更单）；
- 服务契约是否稳定、是否重复已有能力；
- 一个插件建议 1 个服务、≤3 个工具；
- owner、版本策略、回退方案；
- 外部插件：公钥、签名、吊销策略、写工具审批。

## 5. 当前板块判定

| 板块 | 判定 | 理由 |
|---|---|---|
| tiers / 14 gates / auditors / ledger / status / truth oracle | 核心 | 治理正确性红线 |
| plugin host / signing / approvals | 核心 | 宿主与安全边界不能自举 |
| estimator（estimate/plan） | 插件 | 可选、契约稳定 |
| context-index（CEM 检索） | 插件 | 可选增强 |
| planner（组合服务） | 插件 | 消费两个服务 |
| maintenance（refresh_context_index） | 插件 | 可选写能力，需审批 |
| governance（gate_checkpoint 工具） | 插件（仅工具表面） | 门禁仍是核心 |
| 未来：Jira/Sheets/邮件集成、报表导出 | 候选插件 | 可选、外部依赖 |
| 未来：把强制门禁迁成插件 | 拒绝 | 禁用即绕过治理 |

机器判定记录在 `plugins/plugin-policy.json` 的 `current_decisions`。

## 6. 局限

- lint 只校验机械规则与运行时加载；**不判断**架构合理性、契约是否稳定、风险是否可接受——这些仍需人工评审。
- 外部来源目前只校验 `plugin.sig` 是否存在；是否被信任还取决于 `config/plugin-trust.json` 的公钥与 `require_signature`。
- 插件仍是进程内受信代码，没有沙箱；高权限能力不要通过插件开放。

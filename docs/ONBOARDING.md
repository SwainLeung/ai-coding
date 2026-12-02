# Onboarding a Second Project

把门禁扩面到新项目时，先用脚手架生成骨架，再按 RED→GREEN 填内容。**不要**直接在目标仓库改业务代码。

## 1. 选择目标与分级

- 首选：单一限界上下文、有现成测试、可回滚的中等风险变更（T1）。
- 涉及资金/权限/隐私/迁移/真值 → T2（需要 `oracle/`、`mutants.json`、签核）。
- 纯文档/格式 → T0，仅 5 道门禁。

## 2. 生成骨架（默认 dry-run）

```powershell
cd "D:\AI coding\vibe-delivery"
python scripts\onboard_project.py --root "D:\SomeProject" --id PILOT-SOME-001 --tier T1
```

确认输出路径后写入：

```powershell
python scripts\onboard_project.py --root "D:\SomeProject" --id PILOT-SOME-001 --tier T1 --write
```

只会创建 `D:\SomeProject\governance\changes\PILOT-SOME-001\`：

```text
manifest.json       范围、负责人、分级理由
spec.json           intent/scope/non_goals/acceptance
ddd.json            上下文、统一语言、不变量
features/change.feature  Gherkin 模板（@req / @test）
tasks.json          任务拆解
trace.json          REQ→任务→文件→测试
README.md           填写顺序与验证命令
```

不修改业务代码、配置或 CI；目标已存在同名包时拒绝覆盖。

## 3. 填写顺序

1. `manifest.json`：写清文件范围与分级理由（受保护信号会强制 T2）。
2. `spec.json` + `ddd.json`：先定意图、验收、边缘案例与不变量。
3. `features/`：每个业务 REQ 至少一个场景，`@test` 指向真实测试名。
4. `tasks.json` + `trace.json`：任务可独立验证，链路覆盖所有 REQ。
5. 测试先行：先让测试失败（RED），再实现到 GREEN，记录 `evidence/tdd.json`。
6. T2 追加 `oracle/`（4 份真值 + 注册表）、`mutants.json`、`decisions/`。

## 4. 验证

```powershell
# 先在目标仓跑它自己的测试
cd "D:\SomeProject"
python -m unittest discover -s tests -v   # 或项目自有命令

# 再用本仓库审计变更包
cd "D:\AI coding\vibe-delivery"
python scripts\audit_change.py --change "D:\SomeProject\governance\changes\PILOT-SOME-001"
```

T2 还需：

```powershell
python scripts\seal_pilot.py "D:\SomeProject\governance\changes\PILOT-SOME-001"
```

## 5. 接入 CI 与保护

- 在目标仓加一个最小 workflow，跑本项目对应测试。
- 仓库若为私有免费账户，Ruleset 会 403；升级 Pro 或转 public 后再启用。
- 启用后直推应被拒绝（GH013），必须走 PR。

## 6. 常见坑

- **只补文档不补测试**：`G-BDD-01`/`G-TDD-01` 会失败。
- **测试与实现同轮写**：RED 证据缺失，TDD 门禁无法通过；先失败再实现。
- **把 T2 写成 T0**：`G-TIER-01` 会按信号/路径重算并拒绝。
- **真值与实现一起改**：`G-ORACLE-01` 会报哈希漂移；先改真值并签核。
- **retrofit 包伪造 RED**：不要做；用 `DECISION` 记录例外，新变更必须真实红绿。

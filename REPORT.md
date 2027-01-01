# 进度汇报 · VibeDelivery 分层方法论门禁

日期：2026-12-01　｜　状态：**PASS（14/14 门禁通过，CI 已强制）**

## 一、交付结论

把 `idea/VibeCoding：驱动开发方法汇总.pdf` 的“Vibe + SDD/DDD/BDD/TDD 叠一套”拆成了一个可运行、会阻断、可审计的项目，而不是一份方法论文档。

| 维度 | 结果 |
|---|---|
| 方法栈 | 5 层（Vibe/SDD/DDD/BDD/TDD），每层有产物、门禁、负责人与“不能做什么” |
| 门禁 | 14 道，全部有 `prevents`（防止的真实失败）与可复现证据 |
| 风险分级 | T0/T1/T2（blast radius），预算 60s / 300s / 900s |
| 示例变更 | `CHG-2026-001`（新用户首单满减，T2），5 任务 / 4 源文件 / 186 行 |
| 门禁结果 | **14 通过 / 0 警告 / 0 失败** → `STATUS.status=pass`、`stage=verify` |
| 变异测试 | **6/6 杀死，分数 1.0**（阈值 0.90） |
| 工作簿 | 13 Sheet，800+ 项结构检查，0 失败 0 警告 |
| 测试 | 118 个 unittest 全绿 |
| 治理 | 已登记私有 registry（44 项）；契约自检 15/15；治理校验器 valid=true |
| CI | GitHub Actions 最新 run `46602976211` 成功；`audit` 退出码即构建结果；三级矩阵（T2/T1/T0/降级）在 CI 中逐项断言 |
| 分支保护 | 已启用 Ruleset `main-protection`（PR + `build / gates / tests` + 禁强推/删除，无绕过角色） |

## 二、门禁真的会阻断：一次完整闭环

这不是“一路绿灯”的演示。首轮审计时：

- MUT-06（删掉“已支付订单”校验）**存活**，变异分数 5/6 = 0.833 < 0.90；
- `G-MUT-01` 判定失败，`STATUS.status=blocked`、`stage=human_review`；
- 唯一正确修法被写入台账：补“注册 7 天内但已支付”的测试，**不允许**调低阈值。

修复动作（v1.1.0）：

1. 新增 `test_paid_user_within_window_gets_nothing` → 杀死 MUT-06；
2. 为 REQ-004 补 Gherkin 场景与 step definition → BDD 4/4；
3. 新增 TASK-05 追踪领域时钟 `coupon_clock.py` → 孤儿文件清零；
4. 重封真值与 TDD 证据（5 条 RED→GREEN，测试哈希一致）→ 重跑 14 道门禁全过。

首轮 `blocked` 的账本没有删除，`CHANGELOG.md` 记录了“阻断→修复→复跑”的完整证据链。这证明系统不是“写完就绿”，而是**能被自己的门禁拦住，也能在修复后被同一套门禁放行**。

## 三、项目结构

```text
vibe-delivery/
  config/            门禁/分级/方法栈/工作表/真值登记/策略（机器可读）
  data/source/       PDF 逐页拆解底稿（带页码与落点）
  examples/CHG-2026-001-coupon/
                     RFC / spec / ddd / Gherkin+steps / tasks / trace / TDD 证据 / 4 份真值
  src/vibe_delivery/ 14 道门禁 + 变异运行器 + 账本 + 13 个 auditor + Excel 生成器
  scripts/           build / audit / check / classify / seal / register / governance_check
  artifacts/         VIBE_DELIVERY_方法栈门禁盘点.xlsx（13 Sheet）
  reports/audit/     不可变账本（JSON + Markdown + 每 Sheet 结果，含首轮 blocked run）
  decisions/         3 份 T2 决策记录（哈希绑定 manifest）
  rollback/          基线 zip + 清单（86 文件，sha256 可验）
  docs/              架构/方法栈/门禁策略/真值/Excel 规范/治理绑定/路线图
```

## 四、Excel 盘点（13 Sheet，首页总览）

`00_总览` 一页给出 6 个 KPI、4 条结论、下一步与证据入口；其余按方面拆：方法栈、门禁矩阵、分级规则、变更包、追踪链、真值 Oracle 与变异、成本与风险、路线图、问题台账、角色权限、指标证据、字典规则。

版式对齐 AI SEO 工作簿规范：标题/说明/表头色带、冻结 A4、关闭网格线、下拉（结果/分级/风险/状态等）、条件格式、ListObject、打印标题与横向适配。

## 五、证据链

| 证据 | 路径 |
|---|---|
| 审计账本（事实源） | `reports/audit/latest.json` / `latest.md` |
| 首轮阻断账本（历史） | `reports/audit/<首轮 run>/ledger.json` |
| 状态账本 | `STATUS.json`（pass / verify） |
| 对账 | `reports/reconciliation.json`（workbook 哈希 matched） |
| 契约自检 | `reports/governance-conformance.json`（15/15） |
| 治理校验 | `reports/governance-validator.json`（valid=true） |
| 治理注册 | `reports/governance-registration.json` |
| CI 运行 | [run 46602976211](https://github.com/SwainLeung/ai-coding/actions/runs/46602976211)（success，含 Tier matrix） |
| 分支保护 | `reports/branch-protection.json`（status=active，ruleset id 28543393） |
| 启动上下文 | `reports/evidence/startup-context.json`（ready） |
| 控制面路由 | `reports/manager-route.json`（ok，规则 `profile-correction-resource-safety`） |
| 回滚 | `rollback/ROLLBACK-MANIFEST.json` + baseline zip |
| 工作簿 | `artifacts/VIBE_DELIVERY_方法栈门禁盘点.xlsx` |

## 六、试点结果（已关闭）

| 项 | 结果 |
|---|---|
| 采纳包 | 9/9 产物，已合并（PR #1） |
| 真实 TDD | 2 条（GAP-001、REQ-004），RED→GREEN 证据齐全 |
| 测试 / 变异 | 8/8 通过；7/7 杀死（1.0） |
| CI / 保护 | tests.yml 6 次运行成功；public + Ruleset 28563594，直推被拒 |
| 回滚演练 | 旧实现 1 fail + 1 error → 恢复 8 pass（约 1s） |
| 误报 / 人工接管 | 0 / 0；人工投入约 3.5h |

A-002 已关闭。历史 6 项 retrofit 测试经 `DECISION-2026-12-02-RETROFIT-EXCEPTION` 接受为例外（2027-01-31 复核），新变更必须真实 RED→GREEN。

## 七、下一步

1. **VD-015**：在 AI novel 选一个真实小变更，按 T2 补齐 spec/DDD/Gherkin/TDD 证据，记录门禁耗时、误报、人工接管与回滚。
2. 所有后续改动走分支 + PR；`main` 直推会被 Ruleset 拒绝，PR 必须通过 `build / gates / tests`。
3. 保持 24h 内重跑审计；状态过期即视为观测失败。

## 八、边界与已知限制

- 示例优惠券参数为演示值，不含真实资金规则；真实数据接入前需脱敏并在 CHANGELOG 标注。
- 变异测试为单文件源码替换，不支持跨文件/结构性变异与等价变异体自动识别。
- CI 已强制门禁，`main` 已启用 Ruleset；直接 push 会被拒绝，PR 必须通过 `build / gates / tests`。
- 公开仓库 + MIT License；`LICENSE` 与 `pyproject.toml` 一致。
- 工作簿是投影，账本才是事实源；手工改 xlsx 会被审计判为漂移。

## 九、复现命令

```powershell
cd "D:\AI coding\vibe-delivery"
python scripts\build_workbook.py
python scripts\audit.py                 # 退出码 0（PASS）
python -m unittest discover -s tests -v # 118 tests OK
python scripts\governance_check.py      # 15/15 pass
```

# Changelog

只记录真实变更（门禁、规则、契约、结构），不记录例行 audit。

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

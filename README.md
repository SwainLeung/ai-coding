---
project_id: vibe-delivery
version: 1.0.0
last_modified: 2026-12-01
cycle: per-change
owner: vibe-delivery-maintainer
---

# VibeDelivery · 分层方法论门禁与交付盘点

把 `idea/VibeCoding：驱动开发方法汇总.pdf` 里“Vibe Coding + SDD/DDD/BDD/TDD 叠一套”的思路，落成一个**可执行、可审计、会阻断**的项目：不是再写一份方法论文档，而是把每一层约束变成流水线上跑得起来、且 Agent 无法自己松绑的门禁。

> **定位（2026-12-17）**：本项目是 **PDM（规划驱动）+ TDM（测试驱动）的参考实现**，以 **CEM** 为增强；不声称覆盖五种 Vibe Coding 模型。UAM / ICCM 只作为边界与迁移对照，见 [docs/MODEL-MAPPING.md](docs/MODEL-MAPPING.md)。

## 一句话结论

- **工具链与示例变更均已通过**：13 张工作表、14 道门禁、870 项结构检查、118 个单元测试。
- **门禁先阻断、后修复闭环已验证**：首轮 `CHG-2026-001` 因 MUT-06 存活被判 `blocked`；补“注册 7 天内但已支付”测试后变异分数 6/6 = 1.0，14/14 门禁通过，`STATUS.status=pass`。阻断记录保留在 `CHANGELOG.md` 与历史账本中。
- 当前**无未关闭项**：AI novel 试点已关闭（两次真实 TDD、CI、Ruleset、回滚演练）；GAP-002 作为历史 retrofit 例外接受（2027-01-31 复核）。

## 这个项目回答什么

| 来源问题（PDF） | 本项目的落地物 |
|---|---|
| SDD 如何不沦为一次性文档？ | `spec.json` 四级字段 + `G-SPEC-L1/L2/L3` + `G-TRACE-01` 追踪链 |
| 五层如何叠加而不互相拆台？ | `config/method-stack.json` 五层职责与“不能做什么”，每层绑定门禁 |
| 轻量标准如何下放到各 pipeline？ | `blast radius` 分级 T0/T1/T2，按变更影响决定门禁强度与预算 |
| 同源共错怎么破？ | `oracle/` 真值包哈希登记 + `G-ORACLE-01` 写边界 + `G-MUT-01` 变异测试 |
| 如何避免“方法论剧场”？ | `G-COST-01` 成本预算 + `G-COST-02` 价值审计（无 `prevents` 不得上线） |
| AI 会不会偷偷弱化测试？ | `evidence/tdd.json` 的 RED→GREEN 时序与测试哈希一致性 |
| 怎么汇报？ | 13 Sheet Excel 盘点（`00_总览` 一页看清）+ `STATUS.json` + `dashboard.html` |

## 快速开始

```powershell
cd "D:\AI coding\vibe-delivery"

# 1) 只看当前状态与门禁
python scripts\show_status.py          # 或 python -m vibe_delivery show（先 pip install -e .）

# 2) 重建 Excel 盘点（13 Sheet）
python scripts\build_workbook.py

# 3) 跑门禁 + 审计工作簿 + 写账本/STATUS/dashboard
python scripts\audit.py                # 退出码：0 PASS / 1 WARN / 2 FAIL

# 4) 提交前全检（build + audit + 118 tests）
python scripts\check_project.py

# 5) 变更分级（不改任何文件）
python scripts\classify.py

# 6) 治理契约自查（15 项：registry/schema/证据/新鲜度/回滚/路由）
python scripts\governance_check.py

# 7) 给第二个项目生成采纳包骨架（默认 dry-run）
python scripts\onboard_project.py --root "D:\SomeProject" --id PILOT-SOME-001 --tier T1

# 8) 用试点基线估算工期（SSOT T1 = 1.0h / 0.125s）
python scripts\estimate_change.py --tier T1 --files 2 --diff-lines 24 --scenarios 1 --tests 10

# 9) 用实测校准估算系数（默认 dry-run）
python scripts\calibrate_estimates.py

# 10) 批量规划 backlog（示例）
python scripts\plan_changes.py --input config\backlog.example.json --format md

# 11) 跨仓 SDD 联合检查（ai-coding + Ads automation）
python scripts\sdd_joint_check.py

# 12) 给新项目注入 Spec Kit 启动包（默认 dry-run）
python scripts\bootstrap_spec_kit.py --root "D:\NewProject" --write

# 13) 一键注入 SDD/DDD/BDD/TDD 全方法栈（默认 dry-run）
python scripts\enable_method_stack.py --root "D:\NewProject" --id new-project

# 14) CEM 轻量上下文索引（D:\ 项目可复用）
python scripts\build_context_index.py --query "coupon"

# 15) 插件宿主：列出插件/工具，或调用一个工具
python scripts\plugin_cli.py plugins
python scripts\plugin_cli.py tools
python scripts\plugin_cli.py tool estimate_change --args-file .\args.json

# 16) 分阶段门禁检查点（spec/test/verify）与插件热重载
python scripts\plugin_cli.py checkpoint --phase spec
python scripts\plugin_cli.py watch --interval 1 --duration 3

# 17) 模型工具 gate_checkpoint（写后即查；5 秒同输入去重）
python scripts\plugin_cli.py tool gate_checkpoint --args-file .\args.json

# 18) 插件准入 lint（红线/manifest/工具上限/来源签名）
python scripts\plugin_admission.py

# 19) 本地 CLI 插件脚手架与质量门禁
python scripts\new_plugin.py --id ai-seo-example-module --write
python scripts\local_plugin_check.py --plugin plugins\ai-seo-example-module --run

# 20) Host-level pipeline（sync/async、缓存、artifact refs、gate）
python scripts\pipeline_cli.py plugins
python scripts\pipeline_cli.py validate --pipeline path\to\pipeline.json
python scripts\pipeline_cli.py run --pipeline path\to\pipeline.json

# 21) Hash-bound change policy（source map → self-review → approval → apply → verify）
python scripts\change_policy_check.py --change path\to\CHANGE.json --root .

# 22) Failure→Rule 提案与 Pattern Registry（只提案，不改 gate）
python scripts\failure_to_rule.py propose --input failures.json --out reports\failure-rule-proposals --registry reports\pattern-registry.json
python scripts\failure_to_rule.py registry --registry reports\pattern-registry.json --markdown

# 23) 通用 Verification Adapter（tests / e2e / Playwright / health check 由项目包装）
python scripts\verify_adapter.py --adapter path\to\adapter.json --root . --out reports\verification\unit-tests

# 24) One-way door / Autonomy Matrix（只分类，不自动合并）
python scripts\autonomy_check.py --manifest path\to\manifest.json
```

`audit` 当前返回 **0（PASS）**：14 道门禁全部通过。若未来回归到阻断状态，退出码为 `2`，`STATUS.status=blocked`，并在 `09_问题台账` 给出修复项。

## 目录

```text
config/                 机器可读契约（门禁/分级/方法栈/工作表/真值登记/策略）
.github/workflows/      CI：classify → build → audit（退出码即门禁）→ tests
data/source/            PDF 拆解后的方法栈底稿（带页码出处）
examples/
  CHG-2026-001-coupon/  示例 T2 变更包：RFC/spec/ddd/feature/tasks/trace/tdd 证据/真值包
  CHG-2026-002-docs/    T0 夹具：5 道门禁、10s、BDD/TDD/MUT 跳过
  CHG-2026-003-downgrade/ 反例：声明 T0 但命中 money，G-TIER-01 阻断
  CHG-2026-004-t1-readingtime/ T1 夹具：10 道门禁、70s、跳过 ORACLE/MUT/REVIEW
  PILOT-AINOVEL-001-candidate-archive/ AI novel 影子 T2 包：14/14、变异 6/6、自带真值与变异配置
src/vibe_delivery/
  gates.py              14 道门禁实现
  mutation.py           源码级变异测试运行器
  package.py            变更包加载与门禁编排
  inventory.py          13 Sheet 数据装配（builder 与 auditor 共用）
  auditors/             一 Sheet 一 auditor（00–12）+ base 结构检查
  ledger.py             汇总账目、跨表对账、ledger.json/md
  status.py             STATUS.json / dashboard.json / dashboard.html 投影
  workbook.py           openpyxl 生成器（样式对齐 AI SEO 工作簿规范）
scripts/                build / audit / check / classify / seal / register
tests/                  118 个 unittest（分级、门禁、变异、工作簿、账本）
artifacts/              VIBE_DELIVERY_方法栈门禁盘点.xlsx
reports/audit/<run-id>/ 不可变账本（JSON + Markdown + 每 Sheet 结果）
decisions/              T2 变更签核、领域语言、真值固定三份决策记录
rollback/               基线包与回滚清单
docs/                   架构、方法栈、门禁策略、真值、Excel 规范、CI、上架指南、工期估算、Backlog 规划、Spec Kit 评估/启动、一键赋能、模型映射/CEM/迁移、插件架构、插件准入、本地 CLI 插件、门禁阶段嵌入、试点方案、治理绑定、路线图
```

## 治理与控制面

- **策略面**：`D:\AI Agent Governance`（只读）。项目已登记到 `config/project-roots.local.json`，`execution_scope=project_root_execution`，`risk_tier=L2`。
- **控制面**：`D:\AI Agent Manager`（可选路由）。`reports/manager-route.json` 记录本次 `adapter prepare` 的路由证据。
- 启动上下文：`reports/evidence/startup-context.json`，由治理脚本生成，缺失 README/AGENTS/CHECKLIST 时 preflight 会 blocked。
- 契约自查：`reports/governance-conformance.json`（15/15 通过），覆盖 registry 一致性、状态 schema、证据可解析、新鲜度、回滚哈希、启动上下文与路由证据。

## 边界

- 本仓库不含任何真实客户数据、凭据或生产日志；示例优惠券规则为演示用途。
- 不修改 Governance / Manager 源码；注册只写私有 registry，且自动备份。
- Excel 是投影，`reports/audit/<run-id>/ledger.json` 才是事实源；手工改 xlsx 会被 `audit` 判为漂移。
- 门禁不替代人的判断：T2 变更仍需 `product-owner` 签核，且签核绑定 manifest 哈希。

## License

MIT © 2026 SwainLeung。完整文本见 [LICENSE](LICENSE)。

## 当前未关闭项

**无。** 试点 A-002 已关闭：AI novel 采纳包 9/9、两次真实 RED→GREEN、8 测试/7 变异全绿、CI 与 Ruleset 生效、回滚演练通过。

已关闭：F-001（MUT-06 存活）、F-002（REQ-004 无场景）、F-003（`coupon_clock.py` 未追踪）、A-001（CI 未接入）、A-002（真实项目试点）、A-003（分支保护受限）。详见 `CHECKLIST.md`、`CHANGELOG.md` 与 Excel `09_问题台账`。

`main` 分支保护已生效（Ruleset `main-protection`：必须 PR、`build / gates / tests` 通过、禁删除/禁强推、无绕过角色）。检查：`python scripts\branch_protection.py`；证据：`reports/branch-protection.json`。

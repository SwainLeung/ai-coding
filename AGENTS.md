---
project_id: vibe-delivery
version: 1.0.0
last_modified: 2026-12-01
cycle: per-change
owner: vibe-delivery-maintainer
---

# VibeDelivery Agent Operating Contract

本文件是 `D:\AI coding\vibe-delivery` 的 Agent 操作契约；`README.md` 负责方向与入口，本文件负责“可以怎么改、必须怎么验”。

## Scope

- 项目根：`D:\AI coding\vibe-delivery`，执行范围 `project_root_execution`，风险级别 `L2`。
- 产物：`artifacts/VIBE_DELIVERY_方法栈门禁盘点.xlsx`；引擎：`src/vibe_delivery/`；账目：`reports/`。
- 治理绑定：`D:\AI Agent Governance`（只读策略面）、`D:\AI Agent Manager`（控制面，可选路由）。

## Before work

1. 读 `README.md`、`CHECKLIST.md`、本文件与 `docs/GATE-POLICY.md`。
2. 确认 `config/binding.local.json` 存在；缺绑定只允许本地代码/文档工作。
3. 启动或切换前，按治理契约运行 `prepare_project_context.py --project-id vibe-delivery --reason "..."`，产物落 `reports/evidence/`。
4. 改 Excel 内容前先改 `src/vibe_delivery/inventory.py` 或 `config/sheets.json`，不要手工编辑 `.xlsx`。

## Architecture rules

- **一 Sheet 一 auditor**：`src/vibe_delivery/auditors/` 下 13 个模块，`registry` 按 `config/sheets.json` 顺序编排；不要把某张表的规则塞进 CLI。
- **单一数据源**：`inventory.build()` 同时供 builder 与 auditor 使用；工作簿只是投影，账本才是事实源。
- **门禁只增不改语义**：门禁 ID 稳定（`G-<LAYER>-NN`）；新增门禁必须同时补 `prevents`、`evidence`、成本与至少一个测试。
- **分级只升不降**：声明分级不得低于 `compute_tier()` 的计算结果；受保护路径/信号强制 T2。
- **真值只读**：`examples/*/oracle/`、`config/truth-oracle.json` 不得由实现侧修改；变更需 `product-owner` 签核。
- **STATUS 只由 status.py 写**：`STATUS.json`、`dashboard.json`、`dashboard.html` 由 `audit` 生成；手工改必须在 `CHANGELOG.md` 说明原因。
- **测试哈希即证据**：`evidence/tdd.json` 的红绿两阶段 `test_sha256` 必须一致，且与当前测试文件一致（不一致至少 WARN）。

## 阶段检查点（写后即查）

- 修改 `specs/**`、`governance/changes/**/{manifest,spec,ddd,tasks,trace}.json` 后：调用工具 `gate_checkpoint`，`phase=spec`（或 `python scripts\plugin_cli.py checkpoint --phase spec`）。
- 修改 `features/**`、`evidence/tdd.json` 后：`phase=test`。
- 开 PR 前：`phase=verify`；合并前仍运行 `audit` + `check_project`（账本/工作簿/STATUS）。
- 同一输入 5 秒内不重复调用（工具按 package/config 哈希去重）；不要每改一行跑全量 `audit`。
- checkpoint 失败先修复再进入下一阶段；不要带失败继续写实现。

## Allowed / forbidden

允许：

- 改 `src/`、`scripts/`、`tests/`、`docs/`、`config/`（非 `.local`）、`examples/`（除 `oracle/`）。
- 重新生成 `artifacts/*.xlsx`；在 `reports/audit/` 追加新 run，不覆盖历史 run。
- 用 `scripts/register_project.py --write` 更新治理私有 registry（先 dry-run，自动备份）。

禁止：

- 提交 `config/*.local.json`、`.agent-manager/`、凭据、真实用户数据、生产日志。
- 修改 `D:\AI Agent Governance` / `D:\AI Agent Manager` 源码；只允许按契约读取，注册写操作仅限私有 registry。
- 为让门禁通过而：删弱测试、降低阈值、把关键变更声明为 T0、修改 `oracle/`、复制 `prevents` 文本。
- 手工改 `.xlsx` 后不重建 builder，导致产物与 inventory 漂移。

## Verification

提交前至少运行：

```powershell
python scripts\build_workbook.py
python scripts\audit.py
python -m unittest discover -s tests -v
python scripts\check_project.py
```

- 工具链（`verdict.toolkit`）必须 `pass`：0 条工作表结构失败。
- 全部单元测试必须通过（数量由测试发现结果决定）；新增门禁/工作表规则需同时补测试。
- 本地 CLI 插件变更还需运行 `python scripts\local_plugin_check.py --plugin plugins\<id> --run`。
- 示例变更包允许 `blocked`，但必须在 `09_问题台账` 有对应条目；不允许把 fail 静默降级为 warn。
- `STATUS.json` 的 `last_verified_at` 必须是本次运行时间，证据路径可解析。

## Handoff

- 报告：`run_id`、`verdict`（toolkit/package）、门禁失败项、证据路径、未完成项。
- `CHANGELOG.md` 只记录真实变更（门禁、规则、契约、结构），不记录例行 audit。
- `CHECKLIST.md` 更新当前队列：完成项写证据路径，未完成项写下一动作。
- 治理状态超过 24h（`freshness_ttl_hours`）先重跑 audit，再声明完成。

## Data boundary

示例变更包 `CHG-2026-001` 的优惠券规则、决策记录均为演示数据，不含真实资金参数。接入真实项目时，真实业务真值留在受控目录，并在 `CHANGELOG.md` 标注来源与脱敏方式。

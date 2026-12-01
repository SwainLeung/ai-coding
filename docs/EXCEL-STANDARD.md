# Excel Standard

工作簿 `artifacts/VIBE_DELIVERY_方法栈门禁盘点.xlsx` 的规范，对齐 `D:\AI SEO` 的工作簿标准（`AI_SEO_内容审核工作簿.xlsx` 与 `AI_SEO_EXECUTIVE_BRIEF.xlsx`）：首页总览、一 Sheet 一主题、表头色带、冻结、下拉、条件格式、打印标题。

事实源不是 Excel，而是 `reports/audit/<run-id>/ledger.json`。Excel 是投影，由 `python scripts\build_workbook.py` 重建；手工改会被 `audit` 判为漂移。

## 13 张表

| Sheet | 主题 | 负责人 | 主要列 |
|---|---|---|---|
| 00_总览 | 一页看清状态 | delivery-lead | 6 个 KPI + 4 条结论 + 下一步 + 证据入口 |
| 01_方法栈 | 五层职责与越界 | delivery-lead | 层/问题/输入/产出/门禁/成本/不能做什么 |
| 02_门禁矩阵 | 14 道门禁全貌与本次结果 | delivery-lead | 检查/证据/成本/阻断/防止的失败/结果 |
| 03_分级规则 | T0–T2 触发与预算 | delivery-lead | 信号/上限/必需门禁/签核/预算 |
| 04_变更包盘点 | 变更声明 vs 计算分级 | spec-owner | 分级/状态/规范级别/场景/任务/追踪/变异 |
| 05_追踪链 | REQ→决策→任务→代码→测试 | spec-owner | 五段链路 + 缺口 |
| 06_真值Oracle与变异 | 真值哈希与变异结果 | oracle-owner | 对象/证据/阈值/结果 |
| 07_成本与风险 | 预算、阻断工时、剧场指数 | delivery-lead | 当前/预算/余量/风险/缓解 |
| 08_落地路线图 | 90 天 P0–P3 | delivery-lead | 目标/门禁上线/退出标准 |
| 09_问题台账 | fail/warn + 采纳缺口 | delivery-lead | 风险/整改/负责人/截止/证据 |
| 10_角色与权限 | 人机分工 | delivery-lead | 可写/禁止/签核/Agent 可代行 |
| 11_指标与证据 | 当前值均来自本次账本 | delivery-lead | 当前/目标/差距/证据 |
| 12_字典与规则 | 下拉选项与判定标准 | delivery-lead | 组/取值/定义/量化锚点 |

## 版式约定（不要逐表手工调）

- 行 1：标题，深色填充 + 15–16pt 白色粗体微软雅黑，高 38–42。
- 行 2：说明，`#D9E2F3` 填充 + 9pt `#595959`，自动换行，高 34。
- 行 3：表头，`#2F5597` 填充 + 9pt 白色粗体，居中换行，高 34。
- 行 4 起：数据，9pt 微软雅黑、左对齐顶端换行、细边框 `#D9D9D9`；行高按最长单元格估算（26–72）。
- 冻结 `A4`；关闭网格线；缩放 90；打印横向、`fitToWidth=1`、标题行 `1:3`（表格页）。
- 每张表一个 ListObject（`T_<sheet>`，`TableStyleLight9`），并开自动筛选。
- 列宽写在 `config/sheets.json` 的 `widths`，不要用“自动调整列宽”。

## 下拉与条件格式

下拉来源是 `12_字典与规则` 的 B 列，通过定义名称引用：

| 应用位置 | 名称 | 取值 |
|---|---|---|
| 02!J | 结果 | 通过/警告/失败/跳过 |
| 03!A | 分级 | T0 轻变更/T1 范围内变更/T2 关键变更 |
| 05!F | 追踪状态 | 已追踪/未追踪 |
| 09!E | 风险等级 | 高/中/低 |
| 09!I | 状态 | 待整改/整改中/已关闭/计划中 |
| 10!F | 代行 | 是/否 |

条件格式按状态词着色：失败/阻断/存活/高/待整改 → 红；警告/有条件/中/计划中 → 琥珀；通过/可发布/杀死/低/已关闭 → 绿；跳过/未知 → 灰。

## 定义名称

`结果`、`分级`、`风险等级`、`状态`、`追踪状态`、`代行` 等由 builder 从字典页自动生成；新增字典分组时同步加 `DV_MAP`，否则下拉没有来源。

## 一致性规则（auditor 实际检查的）

1. 标题以 Sheet ID 开头（总览允许含“总览”即可），说明行非空。
2. 第 3 行表头与 `config/sheets.json` 的 `columns` 完全一致。
3. 数据行数、逐行内容与 `inventory.build()` 一致（数值按数值比较，避免 `1.0` vs `1` 误报）。
4. 表内主键不重复；字典页允许组重复，但 `(组, 取值)` 不可重复。
5. 总览 6 个 KPI 等于账本：`sheets/gates/issues/mutation_score/T2 cost/BDD 覆盖`。
6. `09_问题台账` 行数 = 门禁 findings + 采纳缺口；每条有负责人、截止、状态、证据；高风险截止 ≤ 3 天。
7. `07_成本与风险` 的 T0/T1/T2 成本 = 账本门禁成本；预算 = `policy.json`。
8. `02_门禁矩阵` 行数 = `gates.json` 门禁数；成本、阻断、分级、本次结果与配置/账本一致。
9. 指标页的当前值必须来自本次账本，目标值不得写成“已达成”。
10. 字典覆盖所有下拉名称与必需分组。

任何一条不满足 → `source=workbook` 的 fail → `verdict.toolkit=fail`。

## 重建与审计

```powershell
python scripts\build_workbook.py   # 重建 13 Sheet
python scripts\audit.py            # 800+ 项结构检查 + 13 个领域 auditor
```

- 改内容：改 `inventory.py`（数据）或 `config/sheets.json`（列/宽度/主题），再重建。
- 改样式：改 `workbook.py` 的样式常量与 `_build_overview`，再重建。
- 改规则：改 `auditors/<sheet>.py`，并在 `tests/` 补对应断言。

## 参考

- `D:\AI SEO\scripts\build_workbook.py`（openpyxl 样式、下拉、条件格式、表格、定义名称）
- `D:\AI SEO\reports\executive-brief-20261201\AI_SEO_EXECUTIVE_BRIEF.xlsx`（首页 KPI 三段式布局）
- `D:\AI SEO\docs\ARCHITECTURE.md`（一 Sheet 一 auditor 的组织方式）

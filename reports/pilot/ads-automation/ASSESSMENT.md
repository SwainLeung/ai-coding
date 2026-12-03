# 第三试点候选评估 · Ads automation

日期：2026-12-03　｜　方式：只读扫描 + 脚手架 dry-run（未写入）

## 结论

项目本身适合 T1 试点：小（59 文件）、8 个测试 0.010s 全绿、已有 `STATUS.json`/`governance/`、默认 `DRY_RUN`。**但当前没有 git**，无法完成 PR、Ruleset、可回滚合并这一套；需要先决定版本化方式。

## 画像

| 项 | 事实 |
|---|---|
| 路径 | `D:\Ads automation`（**无 `.git`**，无嵌套仓库） |
| 规模 | 59 个文件（不含 `__pycache__`） |
| 代码 | `src/ads_automation/main.py` 规则引擎；`scripts/`、`tests/` |
| 测试 | `tests/test_engine.py`，**8 tests / 0.010s，全绿** |
| 治理 | 有 `governance/`、`STATUS.json`、`AGENTS.md`、`WORKFLOW.md` |
| 状态 | `status=pass`，但 `generated_at` 为 2026-11-04，**已过期约 690h**（TTL 24h） |
| CI | 无 `.github/workflows` |
| 分级 | 计算 **T1**（10 道门禁），治理产物 0/9 |

## 估算与脚手架

- 首个受限变更（2 文件 / 80 行 / 1 场景 / 4 测试）：**0.91h（0.59–1.23h）**，测试约 0.08s。
- 脚手架 dry-run 计划：`D:\Ads automation\governance\changes\PILOT-ADS-001`（7 文件，未写入）。
- 建议首个变更：`engine.plan` 的某个边界规则（如库存状态缺失时的处理），只碰 `src/ads_automation/main.py` + `tests/test_engine.py`。

## 阻塞

| 阻塞 | 影响 |
|---|---|
| 无 git | 不能开 PR、不能启用 Ruleset、回滚只能靠文件备份 |
| 无 CI | 门禁只能本地跑，失败不会阻止合并（因为没有“合并”） |
| STATUS 过期 | 需重跑其 `scripts/governance_check.py` 或更新状态 |
| 含 PDF/xls 资产 | 若初始化 git，需确认是否纳入、是否含敏感数据 |

## 建议

**方案 A（推荐）**：在本地 `git init`，加 `.gitignore`（排除 `output/`、`__pycache__`、原始 PDF/xls 视需要），建私有远端后按 SSOT 流程做 T1 + CI + Ruleset。

**方案 B**：不初始化 git，做**本地只读优先的 T1 试点**：先备份目标文件，生成治理包，按 RED→GREEN 修改，记录证据；跳过 PR/Ruleset，回滚靠备份。能验证 TDD 与门禁，但验证不了“保护”。

**方案 C**：换一个已有 git 的仓库。

## 下一步

等确认 A/B/C 后再写入；当前未修改任何文件。

## 执行结果（2026-12-03）

| 项 | 结果 |
|---|---|
| 版本化 | `git init` + 私有远端 `SwainLeung/ads-automation`（51 文件；settings/output/input csv 忽略） |
| 变更 | `validate` 拒绝重复 inventory SKU（`src/ads_automation/main.py`） |
| TDD | RED 03:20:43Z（无错误）→ GREEN 03:20:48Z（9/9，0.011s） |
| PR | [#1](https://github.com/SwainLeung/ads-automation/pull/1) 合入 `b54137f` |
| CI | `.github/workflows/tests.yml`，PR run `47027011441` 成功 |
| 保护 | Ruleset 403（私有 + 免费）；需 Pro 或转 public |
| 成本 | 人工约 0.5h；误报 0 |

产物：`reports/pilot/ads-automation/transplant.json`、`metrics.json`、`protection.json`。

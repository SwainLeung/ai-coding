# CI Pipeline

## 触发与目标

`.github/workflows/ci.yml` 在 `push`（`main`）、`pull_request` 与手动 `workflow_dispatch` 时运行，目标是让**门禁成为合并前置条件**，而不是本地建议。

## 步骤

| 步骤 | 命令 | 失败含义 |
|---|---|---|
| Checkout / Setup Python | `actions/checkout@v7`、`actions/setup-python@v7`（3.12） | 环境问题 |
| Direct-push warning | 仅 `push` 到 `main` 时输出 warning | 分支保护缺失（正常情况下不会触发） |
| Classify | `python scripts/classify.py` | 分级不可计算 |
| Build | `python scripts/build_workbook.py` | 工作簿无法重建 |
| Gates | `python scripts/audit.py` | **退出码非 0：门禁阻断** |
| Tests | `python -m unittest discover -s tests -v` | 56 个测试失败 |
| Tier matrix | `python scripts/audit_fixtures.py` | 分级矩阵不符（门禁数/成本/跳过项） |
| Upload evidence | `actions/upload-artifact@v7`（即使失败也上传） | 证据缺失 |

`audit` 的退出码直接决定 job 结果：`0=PASS`、`1=WARN`、`2=FAIL/BLOCKED`；**禁止**加 `continue-on-error`，否则门禁形同虚设。

## 分级在 CI 中的行为

CI 每次只审计当前接入的变更包（`CHG-2026-001`，T2）。分级差异由门禁编排体现：

| 分级 | 启用门禁 | 成本 | 跳过 |
|---|---|---|---|
| T0 | 5 | 10s | BDD/TDD/DDD/TRACE/ORACLE/MUT/REVIEW 等 |
| T1 | 10 | 70s | SPEC-L3、ORACLE、MUT、REVIEW |
| T2 | 14 | 209s | 无 |

`skip` 不计入通过率，也不会被隐藏。三个正例 + 一个反例 + 一个外部试点包由 `audit_fixtures.py` 在 CI 中断言：

| 变更包 | 分级 | 状态 | 启用门禁 | 成本 |
|---|---|---|---|---|
| `CHG-2026-001-coupon` | T2 | pass | 14 | 209s |
| `PILOT-AINOVEL-001-candidate-archive` | T2 | pass | 14 | 209s |
| `CHG-2026-004-t1-readingtime` | T1 | pass | 10 | 70s |
| `CHG-2026-002-docs` | T0 | pass | 5 | 10s |
| `CHG-2026-003-downgrade` | 声明 T0 / 计算 T2 | **fail**（`G-TIER-01`） | 5 | 10s |

试点包使用**包级** `oracle/truth-oracle.json` 与 `mutants.json`，证明门禁可审计外部变更包，而不必改全局配置。

矩阵结果写入 `reports/fixture-matrix.json`；任一行数/成本/跳过项不符即 CI 失败。

## 本地等价命令

```powershell
python scripts\classify.py
python scripts\build_workbook.py
python scripts\audit.py
python -m unittest discover -s tests -v
python scripts\audit_fixtures.py
```

`python scripts\check_project.py` 是上述三步的封装，返回 0 表示工具链通过（示例包被阻断时仍为 0，但会列出阻塞项）。

## 失败排查

1. 看 `reports/audit/latest.md` 的“发现”表与门禁表。
2. `G-MUT-01` 失败：补测试或登记等价变异体 waiver，**不要**调阈值。
3. 工作表结构失败：不要手改 xlsx，改 `inventory.py`/`config/sheets.json` 后重建。
4. 证据在 Actions 的 `audit-evidence` artifact（ledger、workbook、STATUS、dashboard）。

## 分支保护（已启用）

仓库已转为 **public**，`main` Ruleset `main-protection` 已生效（id `28543393`）：

- 禁止直接 push 与 force push，禁止删除分支；
- 必须经 PR 合入，且 `build / gates / tests` 检查通过；
- 无绕过角色（`bypass_actors: []`）。

验证与管理：

```powershell
python scripts\branch_protection.py            # 检查（active/blocked）
python scripts\branch_protection.py --apply    # 创建或确认 Ruleset
gh api repos/SwainLeung/ai-coding/rulesets     # 查看 Ruleset
```

直推会被拒绝，这是预期行为；请用分支 + PR。证据：`reports/branch-protection.json`，PR 验证记录见 `reports/ruleset-pr-proof.md`。

## 维护

- Python 固定 3.12；依赖仅 `openpyxl`。
- Action 版本固定大版本（`@v7`），升级时先本地跑一遍再推送。
- 变更包、门禁或工作表结构变动后，同步更新测试与本文档。

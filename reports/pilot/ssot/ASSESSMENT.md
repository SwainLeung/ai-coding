# 第二试点候选评估 · SSOT

日期：2026-12-02　｜　对象：`D:\SSOT`　｜　方式：只读评估 + 脚手架 dry-run（未写入目标仓库）

## 结论

`SSOT` 是比 AI novel 更合适的**第二个试点**：仓库小（23 个受控文件）、Python + unittest、已有 GitHub Actions、许可证与文档齐全，最近一次提交正好是 T1 规模。

建议首个变更：**复制策略的 wildcard 边界**（在 `aaabd6b` 基础上补一条“wildcard 不得逃逸 root”的校验），约 1 个文件 + 2–3 个测试。

## 画像

| 项 | 事实 |
|---|---|
| 仓库 | `SwainLeung/SSOT`（git，分支 `master` → `origin/main`） |
| 文件 | 23 个受控文件（不含 .git） |
| 技术栈 | Python 3.11，`src/ssot_guard/`，`unittest` |
| 测试 | 2 个测试文件，**9 tests / 0.113s，全绿** |
| CI | `.github/workflows/ci.yml`：guard + report + tests（actions v4/v5） |
| 治理文档 | README / CHANGELOG / CHECKLIST / SECURITY / LICENSE 齐全；**无 STATUS.json** |
| 最近提交 | `aaabd6b` Support wildcard project roots in copy policy（T1，2 文件 +30/−6） |
| 门禁就绪度 | **0/9** 结构化产物；计算分级 **T1**（需 10 道门禁） |

## 只读验证

| 命令（cwd=`D:\SSOT`） | 结果 |
|---|---|
| `python -m unittest discover -s tests -v` | 9 tests OK，0.113s |
| `python scripts/ssot-guard.py --registry config/ssot-registry.json` | `SSOT guard: clean` |
| `python scripts/ssot-report.py --registry config/ssot-registry.json --json` | 0 findings |

## 脚手架 dry-run

```text
python scripts\onboard_project.py --root "D:\SSOT" --id PILOT-SSOT-001 --tier T1
→ D:\SSOT\governance\changes\PILOT-SSOT-001\（7 文件，written=false）
```

未写入任何文件；确认后才执行 `--write`。

## 建议的首个变更

- **规则**：copy policy 的 wildcard 只允许匹配 registry 内已声明 root 的子路径，拒绝 `..` 或绝对路径逃逸。
- **RED**：构造 wildcard 逃逸样例，当前实现匹配成功 → 测试失败。
- **GREEN**：匹配前规范化路径并校验前缀。
- **门禁**：T1（10 道：META/TIER/SPEC-L1/L2/DDD/BDD/TDD/TRACE/COST），预计门禁 <1s，人工 2–3h。
- **不选**：guard/report 全链路重构——影响面大且无独立回滚点。

## 风险与待办

| 项 | 说明 |
|---|---|
| 无 STATUS.json | 接入后需补状态账本（或由本项目生成） |
| 分支命名 | 本地 `master` 跟踪 `origin/main`，PR base 需确认是 `main` |
| CI 版本 | actions v4/v5 有 Node20 弃用提醒，可顺手升 v7 |
| 授权 | 写入 `D:\SSOT` 需明确授权（当前仅 dry-run） |

## 下一步

1. 授权后运行 `--write` 生成 `PILOT-SSOT-001` 骨架；
2. 选 wildcard 边界变更，按 RED→GREEN 实施；
3. 加/更新 CI，按仓库可见性决定是否启用 Ruleset；
4. 回填耗时、误报、回滚指标到本项目。

证据：`reports/pilot/ssot/readiness.json`、`readiness.md`、本文件。

## 执行结果（2026-12-02）

| 项 | 结果 |
|---|---|
| 变更 | wildcard root 逃逸校验（`target_roots`/`project_roots`/`_roots`） |
| TDD | RED 12:34:31.683652Z（ValueError）→ GREEN 12:34:41.953600Z（10/10） |
| PR | [#1](https://github.com/SwainLeung/SSOT/pull/1) 合入 `a034d10`；[#2](https://github.com/SwainLeung/SSOT/pull/2) 记录 Ruleset `df063ea` |
| CI | actions v7；PR/main 运行均成功 |
| 保护 | Ruleset `main-protection`（28565722），必需检查 `test`，直推被拒 |
| 成本 | 人工约 1h；测试 0.125s；误报 0 |

产物：`reports/pilot/ssot/transplant.json`、`metrics.json`。

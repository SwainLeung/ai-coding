# Ruleset 与 PR 验证记录

日期：2026-12-02　｜　仓库：`SwainLeung/ai-coding`　｜　PR：[#1](https://github.com/SwainLeung/ai-coding/pull/1)

## Ruleset

| 字段 | 值 |
|---|---|
| name | `main-protection` |
| id | `28543393` |
| target | branch（默认分支 `main`） |
| enforcement | active |
| rules | `deletion`、`non_fast_forward`、`pull_request`、`required_status_checks` |
| required check | `build / gates / tests` |
| bypass actors | 无 |

## 直推被拒（2026-12-02）

```text
$ git push origin HEAD:main
remote: error: GH013: Repository rule violations found for refs/heads/main.
remote: - Changes must be made through a pull request.
remote: - Required status check "build / gates / tests" is expected.
To https://github.com/SwainLeung/ai-coding.git
 ! [remote rejected] HEAD -> main (push declined due to repository rule violations)
error: failed to push some refs to 'https://github.com/SwainLeung/ai-coding.git'
```

## PR 流程

- 分支：`chore/close-a003`
- PR #1 必须通过 `build / gates / tests` 才可合入；
- 合入方式：squash + 删除分支；
- 本文件随该 PR 合入，作为“保护生效”的仓库内证据。

## 复现

```powershell
python scripts\branch_protection.py        # 期望 status=active
gh pr checks 1 --watch                     # 检查必须为 pass
```

# Spec Kit 启动包（给其他项目）

目标：让新项目在 `specify init` 之后，**一键获得**本方法栈的宪法、模板、自检与 CI 约定；没有 CLI 时也能手工起步。

## 1. 前置

```powershell
uv tool install specify-cli
specify --version   # 1.4.7+
```

CLI 是用户级安装，可 `uv tool uninstall specify-cli` 回退。

## 2. 初始化项目

已有项目（推荐先建分支）：

```powershell
specify init . --integration copilot --ignore-agent-tools
```

- `--ignore-agent-tools` 跳过对 agent 二进制的检查；`.github/skills/speckit-*` 仍会生成。
- 不想引入 skills 时，改用 `--manual` 手工模式（下一步）。

## 3. 注入治理启动包

从本仓库运行：

```powershell
python scripts\bootstrap_spec_kit.py --root "D:\NewProject" --write
```

无 CLI 时：

```powershell
python scripts\bootstrap_spec_kit.py --root "D:\NewProject" --manual --write
```

会创建（**不覆盖已有文件**）：

```text
.specify/memory/constitution.md   # 仅 --manual 且缺失时
specs/README.md
governance/SPEC-KIT.md
scripts/sdd_check.py
```

dry-run 会列出 `create/skip` 计划；`--write` 才落盘。

## 4. 第一个 feature

```text
specs/001-<slug>/
  spec.md          # 从 templates/spec-kit/spec-template.md 复制
  plan.md          # plan-template.md，含 Constitution Check
  tasks.md         # tasks-template.md，T001… 映射 FR
  checklists/requirements.md
```

要求：spec 无 `[NEEDS CLARIFICATION]`，验收可观察，checklist 全勾选。

## 5. 接入 CI

```yaml
- name: SDD artifacts
  run: python scripts/sdd_check.py
- name: Unit tests
  run: python -m unittest discover -s tests -v
```

`bootstrap` 已把 `sdd_check.py` 复制到项目；若项目已有治理检查，一并运行。

## 6. 与既有治理桥接

- 叙述层：`specs/<feature>/`
- 机器层：项目既有 `governance/changes/` 或 JSON 契约
- 映射：`specs/<feature>/bridge.json`（参考 `templates/spec-kit/bridge.example.json`），把 `FR-###` 对到 `REQ-###`
- 单向依赖：门禁读机器层；`spec.md` 负责意图与验收，不替代门禁

## 7. 验证清单

```powershell
python scripts\sdd_check.py
python -m unittest discover -s tests -v
```

跨仓联合检查（本仓库）：

```powershell
python scripts\sdd_joint_check.py --ads-root "D:\Ads automation"
```

## 8. 该不该 init

| 场景 | 建议 |
|---|---|
| 新项目、需要 `/speckit.*` 协作 | init + bootstrap |
| 已有强门禁/JSON 契约 | 只加 `specs/` 叙述层，暂不 init |
| 没有 CLI | `--manual` 生成宪法与模板 |
| 私有免费仓库 | CI 可跑；Ruleset 需 Pro/public |

## 9. 边界

启动包**不是** Spec Kit 官方 preset/extension；它只注入文件与自检，不修改 CLI 安装。升级 `specify-cli` 不会覆盖项目文件，但重新 `specify init` 可能覆盖 `.specify/`，执行前先备份。

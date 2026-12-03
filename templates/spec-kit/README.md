# Spec Kit 启动模板

供新项目在 `specify init` 之后使用，或没有 CLI 时手工复制。配合 `scripts/bootstrap_spec_kit.py` 使用。

## 文件

| 文件 | 用途 |
|---|---|
| `constitution-template.md` | 项目宪法（安全、SSOT、Spec before Code、证据、审批） |
| `spec-template.md` | feature 叙述：用户故事、FR、验收、成功标准 |
| `plan-template.md` | 技术方案与 Constitution Check |
| `tasks-template.md` | 分阶段任务（T001…），映射 FR |
| `checklist-template.md` | 需求质量检查，reviewer 所有 |
| `sdd_check.py` | 产物自检（20+ 项），复制到项目 `scripts/` |
| `bridge.example.json` | `FR-###` ↔ 既有治理 `REQ-###` 的映射示例 |

## 用法

```powershell
# 已安装 specify 并 init
uv tool install specify-cli
specify init . --integration copilot --ignore-agent-tools

# 从本仓库注入模板与自检（不覆盖已有文件）
python scripts\bootstrap_spec_kit.py --root "D:\NewProject" --write

# 无 CLI 时手工生成最小宪法
python scripts\bootstrap_spec_kit.py --root "D:\NewProject" --manual --write
```

然后把 `spec-template.md` 复制为 `specs/001-<slug>/spec.md`，按同一目录补 plan/tasks/checklist。

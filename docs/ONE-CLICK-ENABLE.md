# 一键方法栈赋能（SDD/DDD/BDD/TDD）

给新项目注入与 ai-coding 对齐的方法栈产物、机检和 CI。**默认 dry-run，只新增缺失文件，不改业务代码。**

## 用法

```powershell
# 预览
python scripts\enable_method_stack.py --root "D:\NewProject" --id new-project

# 写入
python scripts\enable_method_stack.py --root "D:\NewProject" --id new-project --write
```

## 注入内容

| 层 | 文件 | 作用 |
|---|---|---|
| SDD | `.specify/memory/constitution.md` | 5 条原则（安全、SSOT、Spec before Code、证据、审批） |
| SDD | `specs/README.md` | feature 目录约定 |
| DDD | `governance/ddd/context-map.json` | 上下文/语言/不变量种子 |
| DDD/BDD/TDD | `governance/templates/{ddd.json,feature.feature,tdd.json,trace.json}` | 变更包模板 |
| 方法栈 | `governance/METHOD-STACK.md` | T0/T1/T2 产物与判定标准 |
| 机检 | `scripts/sdd_check.py` | SDD 产物/FR/任务/checklist |
| 机检 | `scripts/governance_selfcheck.py` | 变更包/BDD 映射/TDD 哈希/trace |
| BDD 执行 | `scripts/bdd_run.py` | 按 `@test` 绑定运行场景 |
| CI | `.github/workflows/method-stack.yml` | 两个检查 + 单元测试 |
| 换行 | `.gitattributes` | `text eol=lf`，二进制例外 |

已存在的文件一律 `skip`，不覆盖。

## 兼容性

| 目标项目 | 支持度 | 说明 |
|---|---|---|
| Python + unittest，git，无 CI | ✅ 全量 | 默认路径 |
| 已有 `.github/workflows` | ✅ | 新增独立 `method-stack.yml`，不合并旧文件 |
| 已有 `.specify`（如 Ads） | ⚠️ 部分 | 只补缺失；不会覆盖已有 constitution |
| 无 git | ⚠️ | 警告：PR/回滚/Ruleset 不可用 |
| pytest / Node / Java | ⚠️ | 产物可注入；CI 的 `unittest` 步骤需按栈替换 |
| 已有治理包 | ✅ | 检查器会直接校验 |

## 首次接入后的流程

1. 写第一个 feature：`specs/001-<slug>/`（从 `templates/spec-kit/` 复制 spec/plan/tasks/checklist）。
2. 建变更包：

```powershell
python "D:\AI coding\vibe-delivery\scripts\onboard_project.py" --root . --id PILOT-<PROJECT>-001 --tier T1 --write
```

3. 先 RED 再 GREEN，把证据写入 `governance/changes/<ID>/evidence/tdd.json`。
4. 本地跑：

```powershell
python scripts\sdd_check.py
python scripts\governance_selfcheck.py
python scripts\bdd_run.py
python -m unittest discover -s tests -v
```

5. 提交 PR；若仓库 public/Pro，启用 Ruleset（必需检查 `method-stack / checks`）。

## 刚接入时的空状态

- 0 个 feature / 0 个变更包：检查器给 **warning**，不阻断，方便先接 CI。
- 需要强制时设置环境变量：

```yaml
env:
  SDD_STRICT: "1"
  METHOD_STACK_STRICT: "1"
```

之后 0 feature/0 包会变成 error。

## 回滚

```powershell
Remove-Item -Recurse -Force .specify, specs, governance\METHOD-STACK.md, governance\ddd, governance\templates
Remove-Item scripts\sdd_check.py, scripts\governance_selfcheck.py
Remove-Item .github\workflows\method-stack.yml
```

`.gitattributes` 若原本存在不会被修改；否则删除即可。

## 与 Spec Kit CLI 的关系

- 已 `specify init`：本工具在其上补治理桥与自检，不重复生成 `.github/skills`。
- 未安装 CLI：`enable_method_stack.py` 直接生成宪法与 `specs/`，后续可再 `uv tool install specify-cli` 迁移。
- 官方模板与本地模板不冲突：`specs/` 是共同目录，`sdd_check` 只校验结构与 FR/任务映射。

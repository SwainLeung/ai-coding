# Governance and Control-Plane Binding

## 两个外部系统

| 系统 | 角色 | 本项目如何使用 | 不允许 |
|---|---|---|---|
| `D:\AI Agent Governance` | 策略面 | 读取系统模型、状态 schema、私有 registry；写 registry 只经 `register_project.py --write`（自动备份） | 修改其源码/文档；伪造 registry |
| `D:\AI Agent Manager` | 控制面 | 调 `adapter prepare` 取路由证据，落 `reports/manager-route.json` | 让 adapter 改本项目规则；提交 `.agent-manager/` 运行态 |

绑定文件：`config/binding.local.json`（本地路径，git 忽略）；公开模板 `config/binding.example.json`。字段：`project{id,role,risk_tier,execution_scope}`、`governance{root,contract,state_schema,registry}`、`manager{root,contract,adapter}`。

## 注册

```powershell
python scripts\register_project.py            # dry-run，写 reports/governance-registration.json
python scripts\register_project.py --write    # 写私有 registry，自动备份
```

登记结果（本次）：

```json
{
  "id": "vibe-delivery",
  "path": "D:/AI coding/vibe-delivery",
  "role": "governance_toolkit",
  "risk_tier": "L2",
  "execution_scope": "project_root_execution"
}
```

备份文件：`D:\AI Agent Governance\config\project-roots.local.json.bak-<UTC 时间戳>`；注册后 registry 共 44 项。

## 启动上下文

真实项目启动/切换前，按治理契约生成上下文：

```powershell
cd "D:\AI Agent Governance"
python scripts\prepare_project_context.py `
  --project-id vibe-delivery `
  --reason "build layered method-stack gate audit workbook" `
  --output-dir "D:\AI coding\vibe-delivery\reports\evidence"
```

- 返回 `status=ready` 才会进入项目执行；缺 `README.md`/`AGENTS.md`/`CHECKLIST.md` 会 `blocked` 并列出缺失文件。
- 最新一次记录复制为 `reports/evidence/startup-context.json`，并被 `STATUS.json.startup_context_ref` 引用。

## 状态契约

`STATUS.json` 遵循 `governed-project-state@1.1.0`，最小字段：

`schema_version / project_id / stage / status / owner / generated_at / evidence / next_action`，外加 `run_id / last_verified_at / freshness_ttl_hours / execution_scope / source_refs / dependencies / failure / reconciliation / metrics / rollback_ref`。

状态映射（本项目）：

| 审计 overall | STATUS.status | stage | failure |
|---|---|---|---|
| pass | pass | verify | null |
| warn | warn | verify | null |
| fail | **blocked** | **human_review** | `{code: GATE_BLOCKED, message, owner, unblock_action}` |

`freshness_ttl_hours=24`：过期即视为观测失败，必须重跑 audit 再声明完成；`reconciliation.status=matched` 表示账本与工作簿哈希一致。

## 控制面路由证据

```powershell
cd "D:\AI Agent Manager"
python scripts\agent-manager.py adapter prepare --task "gate audit layered SDD DDD BDD TDD delivery workbook"
```

抽取 `task / decisions / active_rule_ids / status`，落 `reports/manager-route.json`。该调用只读准备，不写 Governance/Manager 源码，运行态留在被忽略的 `.agent-manager/`。

## 回滚

- `rollback/ROLLBACK-MANIFEST.json`：基线文件清单、sha256、创建时间、恢复命令。
- `rollback/VIBE_DELIVERY-baseline-<date>.zip`：不含 `config/*.local.json` 与运行态。
- 回滚必须能解析到实际制品，而不只是哈希或说明（Governance `DOCUMENTATION-CONTRACT.md` 要求）。

## 契约自查

```powershell
python scripts\governance_check.py
```

15 项检查写入 `reports/governance-conformance.json`：registry 存在且与 binding 一致、STATUS 通过 schema、五件套文档存在、`STATUS.run_id` 与账本一致、证据路径可解析、24h 新鲜度、回滚哈希、启动上下文 ready、Manager 路由 ok。当前 15/15 pass。

## 文档契约

| 文件 | 角色 | 不得声称 |
|---|---|---|
| `README.md` | 方向与入口 | 不因文件存在就代表工作完成 |
| `AGENTS.md` | Agent 可改什么、怎么验 | 不替代人工审批 |
| `CHANGELOG.md` | 只追加的事件史 | 不表示当前状态 |
| `CHECKLIST.md` | 可执行队列 | 无证据不得标 done |
| `dashboard.html` | 只读投影 | 无权发布或替代账本 |
| `STATUS.json` | 当前状态账本 | pass 必须有新鲜证据 |

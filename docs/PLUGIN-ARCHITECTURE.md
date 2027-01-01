# 插件架构（Everything is a plugin）

参考 DeepSeek Harness（Cordis）的思路：**能力以插件形式进入运行时，通过服务相互约定，通过工具暴露给模型，停用时退出运行时**。本仓库用 Python 标准库实现了一个最小版本，不引入新依赖。

## 1. 与 DSH 的对应

| DSH / Cordis | 本仓库 |
|---|---|
| 插件模块导出 `apply(ctx)` / `dispose` | `plugins/<id>/plugin.py` 的 `apply(ctx)` / `dispose(ctx)` |
| `inject: ['tools', ...]` | manifest 的 `requires` + `ctx.get_service(name)` |
| `ctx.tools.register(defineTool({...}))` | `ctx.register_tool({name, description, parameters, handler, danger})` |
| `ctx.<service>` | `ctx.register_service(name, version, obj)` / `ctx.get_service(name)` |
| plugin manager（enable/disable/install） | `PluginHost.enable/disable/reload` + `config/plugins.json` |
| profile 组合与重启生效 | 每次 `load()` 按状态文件启停；`reload()` 可热重载 |

差异：DSH 支持 npm 安装、版本兼容与 HMR；本仓库**只加载仓库内 `plugins/`**，不执行安装脚本，不做版本区间（只校验 `api_version == 1`）。

## 2. 插件：怎样进入与退出运行时

清单 `plugins/<id>/plugin.json`：

```json
{
  "id": "planner",
  "version": "1.0.0",
  "api_version": 1,
  "entry": "plugin.py",
  "requires": ["estimator", "context-index"],
  "provides": ["planning"],
  "tools": ["contextual_estimate"]
}
```

生命周期：

```text
discover()        扫描 plugins/*/plugin.json，校验 id/api_version/entry
   ↓
load()            读取 config/plugins.json；按 requires 拓扑排序
   ↓
_apply()          导入 plugin.py → ctx → apply(ctx)
   ↓              注册服务与工具；失败则回滚该插件
enable(id)        加入 enabled → reload()；缺少依赖则拒绝
disable(id)       被其他插件 require 时拒绝；否则移除 enabled → reload()
reload()          dispose(ctx) → 移除该插件的服务/工具 → 重新 load()
```

- 工具/服务都记录 `provider`；停用只移除该插件注册的项，不影响其他插件。
- 当前态在 `config/plugins.json`：

```json
{"schema_version":"vibe-delivery-plugins@1.0.0","enabled":["estimator","context-index","planner"]}
```

- 状态文件缺失时默认启用全部已发现插件（便于新环境起步）。

## 3. 服务：组件之间如何约定能力

服务 = `(name, version, provider, object)`，按名字注入：

```python
# estimator/plugin.py
ctx.register_service("estimate", "1.0.0", {"estimate": estimate, "plan": plan})

# planner/plugin.py
ctx.register_service("planning", "1.0.0", {...})
def apply(ctx):
    estimate_service = ctx.get_service("estimate")   # 缺服务或版本不符会抛 ServiceError
```

约定：

| 服务 | 版本 | 提供者 | 消费方 |
|---|---|---|---|
| `estimate` | 1.0.0 | estimator | planner |
| `context` | 1.0.0 | context-index | planner |
| `planning` | 1.0.0 | planner | （工具 `contextual_estimate`） |

- 服务名全局唯一；重复注册报 `ServiceError`。
- 依赖写在 manifest 的 `requires`，宿主保证提供者在消费者之前加载；循环依赖报 `PluginError`。
- 版本暂时只做精确匹配（`ctx.get_service("estimate", version="1.0.0")` 可选），不做 semver 协商。

## 4. 工具：模型能看到的表面

每个工具带 JSON Schema（`parameters`）、`description`、`danger`：

```json
{
  "name": "estimate_change",
  "description": "Estimate delivery hours and test seconds for one change from pilot baselines.",
  "danger": "read",
  "parameters": {
    "type": "object",
    "properties": {
      "tier": {"type": "string", "enum": ["T0", "T1", "T2"]},
      "files": {"type": "integer"},
      "diff_lines": {"type": "integer"},
      "scenarios": {"type": "integer"},
      "tests": {"type": "integer"}
    },
    "required": ["tier"],
    "additionalProperties": false
  }
}
```

调用路径：

```powershell
# 模型/代理可见的清单
python scripts\plugin_cli.py tools

# 调用（参数走文件，避免 shell 引号问题）
python scripts\plugin_cli.py tool estimate_change --args-file .\args.json
python scripts\plugin_cli.py tool contextual_estimate --args-file .\args-ctx.json

# 插件启停
python scripts\plugin_cli.py plugins
python scripts\plugin_cli.py plugins --disable planner
python scripts\plugin_cli.py plugins --enable planner
```

宿主在调用前校验：必填字段、类型、枚举、`additionalProperties=false`；未知工具或参数错误返回退出码 2。`danger=write` 的工具必须传 `--approve`（当前没有审批 UI，只是硬闸门）。

### 当前工具清单

| 工具 | 插件 | 说明 |
|---|---|---|
| `estimate_change` | estimator | 单变更工期/测试耗时估算 |
| `plan_changes` | estimator | backlog JSON 批量规划 |
| `context_search` | context-index | CEM 关键词检索 |
| `context_index_stats` | context-index | 索引条目与类型统计 |
| `contextual_estimate` | planner | 估算 + 附带上文（消费 estimate/context 两个服务） |

## 5. 一次实操（3 个插件协同）

```powershell
python scripts\plugin_cli.py tool contextual_estimate --args-file .\args-ctx.json
```

`args-ctx.json`：

```json
{"query": "coupon", "tier": "T1", "files": 2, "diff_lines": 24, "scenarios": 1, "tests": 10}
```

返回：

```json
{
  "estimate": {"human_hours": {"expected": 0.92, "low": 0.37, "high": 1.47}, "test_seconds": 0.2},
  "context": [
    {"path": "config/mutation.json", "kind": "config", "score": 5},
    {"path": "examples/CHG-2026-001-coupon/tasks.json", "kind": "tasks", "score": 5}
  ]
}
```

这一次调用验证了四件事：

1. **插件进入**：host 扫描 manifest，按依赖顺序 apply 三个插件；
2. **服务约定**：planner 通过 `get_service("estimate")` / `get_service("context")` 消费能力；
3. **工具表面**：`contextual_estimate` 有 Schema，模型可按名调用；
4. **协同产出**：估算与上下文在一个结果里返回。

退出验证：`plugins --disable planner` 后，`tools` 中不再有 `contextual_estimate`；再启用恢复。planner 依赖 estimator/context-index，直接停用 estimator 会被拒绝。

## 6. 如何新增插件

```text
plugins/<id>/
  plugin.json
  plugin.py      # def apply(ctx): ... / def dispose(ctx): ...
```

1. `id` 与目录名一致；`api_version` 为 1；
2. `apply(ctx)` 里 `register_service` / `register_tool`；
3. 需要别的插件：manifest 写 `requires`，代码里 `ctx.get_service(name)`；
4. 在 `config/plugins.json` 的 `enabled` 中加入 `<id>`（或 `plugins --enable`）；
5. 跑 `python scripts\plugin_cli.py tools` 与单元测试。

## 7. 边界与后续

| 能力 | 当前 | 后续 |
|---|---|---|
| 插件安装 | 仅仓库内 `plugins/` | 包管理/签名/来源校验 |
| 热重载 | `reload()` 手动 | 文件监听（HMR） |
| 审批 | `danger=write` + `--approve` 硬闸门 | 审批记录、工具级策略 |
| 版本 | `api_version == 1` | semver 范围与兼容检查 |
| 服务发现 | 名字 + 版本 | 能力标签/多提供者 |
| 沙箱 | 无（插件是受信代码） | 进程/权限隔离 |

核心门禁（gates/auditors）仍保持内置；插件层是**能力扩展面**。是否把内置门禁也迁成插件，取决于是否需要第三方扩展门禁——当前不做“为插件而插件”的迁移。


## 8. 生命周期增强（热重载 / 审批 / 签名）

### 8.1 文件监听热重载

- `PluginHost.fingerprint()`：对 `plugins/**` 文件内容 + `config/plugins.json` + `config/plugin-trust.json` 做 sha256。
- `reload_if_changed()`：指纹变化则 `reload()`（dispose → 重新 apply），返回是否重载。
- `watch(interval, duration, max_reloads)`：轮询实现（标准库，无 watchdog 依赖）。

```powershell
python scripts\plugin_cli.py watch --interval 1
python scripts\plugin_cli.py watch --interval 0.5 --duration 5 --max-reloads 2
```

说明：这是**轮询热重载**，不是 inotify/HMR；变更后重启相关插件，停用/启用期间仍遵守依赖约束。

### 8.2 工具级审批记录

`danger=write` 的工具调用必须携带 `approval={approved, approver, reason}`（CLI：`--approve --approver X --reason "..."`）。宿主在 `reports/plugin-approvals.jsonl` 追加记录：

```json
{"at":"...","tool":"refresh_context_index","plugin":"maintenance","args_sha256":"...","approver":"tester","reason":"refresh context index","decision":"approved"}
```

- 未审批：记录 `decision=denied` 并抛 `ApprovalRequired`（退出码 2）。
- 已审批执行失败：记录 `decision=error`。
- 参数只存 sha256，不落敏感原文。

示例写工具：`maintenance` 插件的 `refresh_context_index`（重写 `reports/context-index.json`）。因此插件清单现在为 4 个、工具 6 个。

### 8.3 插件签名与来源校验

- 算法：**Ed25519**（`cryptography`）；签名文件 `plugin.sig`，覆盖 manifest（去 signature）+ 插件目录全部文件摘要。
- 配置：`config/plugin-trust.json`

```json
{"require_signature": false, "verify_if_signed": true, "allowed_sources": ["plugins"], "public_keys": {}}
```

- `require_signature=true`：未签名插件拒绝加载。
- `public_keys.<id>`：填公钥 hex；有 `plugin.sig` 时校验，篡改任一文件即失败。
- `source` 字段必须在 `allowed_sources` 内；目录解析后必须位于 `plugins/` 内。
- 默认仓库插件未签名（本地信任）；生产可生成密钥并签名：

```powershell
python scripts\sign_plugin.py --keygen --key-file .\keys\plugin.key   # 输出 public_key_hex
python scripts\sign_plugin.py --dir plugins\estimator --key-file .\keys\plugin.key
```

边界：私钥不入库；当前没有密钥轮换、吊销列表与公钥分发机制。


## 9. 模型侧检查点工具

`governance` 插件提供 `gate_checkpoint`（`phase=spec|test|verify`，可选 `change`），输出精简 gates/findings，替代模型直接跑全量 `audit`。5 秒内相同 package/config 哈希的重复调用返回 `deduplicated: true`。工具说明与 `AGENTS.md` 共同规定触发时机；真正的 DSH hook 自动触发暂未实现。

## 10. 本地 CLI 插件（local-cli）

除了 `apply(ctx)` 运行时插件，仓库新增了第二种明确类型：**本地 CLI 插件**。它不进入 `PluginHost` 生命周期，由 Agent 直接调用 `cli.py`，适合生成确定性静态产物（例如 AI SEO 页面模块）。

- manifest 使用 `kind: "local-cli"`；`PluginHost.discover()` 会跳过它们，`config/plugins.json` 不应列出它们。
- 必须有 `output_contract`：`deterministic=true`、`site_plugin_required=false`。
- 必须声明并可执行 `quality_gates`：SDD / DDD / BDD / TDD。
- 脚手架：`python scripts\new_plugin.py --id <id> --write`
- 检查：`python scripts\local_plugin_check.py --plugin plugins\<id> --run`
- 完整说明与 AI SEO 实践教训见 `docs/LOCAL-PLUGINS.md`。

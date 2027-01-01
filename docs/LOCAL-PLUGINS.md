# 本地 CLI 插件（Local CLI Plugin）

这份文档来自 AI SEO Woo Product Modules 的本地插件实践，目标是让 vibe-delivery 同时承载两类插件：

1. **运行时插件（runtime）**：`plugins/<id>/plugin.py` 的 `apply(ctx)` / `dispose(ctx)`，注册服务和模型工具。
2. **本地 CLI 插件（local-cli）**：不进入运行时 host，由 Agent 调用 `cli.py` 生成确定性静态产物；没有站点插件、没有远程调用、没有宿主生命周期。

## 两类插件对比

| 维度 | runtime | local-cli |
|---|---|---|
| 入口 | `plugin.py` + `apply(ctx)` | `cli.py` + 子命令 |
| 清单 | `plugin.json` + `api_version` | `plugin.json` + `kind: "local-cli"` |
| 运行 | `PluginHost` 加载并热重载 | Agent 直接执行 CLI |
| 输出 | 服务/工具返回值 | 文件 + JSON summary + sha256 |
| 典型场景 | 估算、上下文索引、治理检查 | AI SEO 页面模块、静态 HTML 渲染、报告生成 |
| 站点依赖 | 无 | **显式禁止** `site_plugin_required=true` |

`PluginHost.discover()` 会跳过 `kind: "local-cli"`，所以本地插件不会误入运行时生命周期；`scripts/local_plugin_check.py` 单独检查它们。

## 从 AI SEO 插件得到的流程启发

1. **先定输出契约，再写渲染器**：`tools` 必须有 name/description/command/parameters；`output_contract` 必须声明 `deterministic`、`site_plugin_required=false`、`kind=static-artifact`。
2. **本地源 + 确定性渲染**：sidecar/DESIGN.md 是输入，静态片段是输出；相同输入产生相同 sha256。
3. **样式也走设计事实源**：解析站点 `DESIGN.md` 的 Canonical tokens，生成 `--ai-seo-*` CSS 变量；默认值兜底，不硬编码品牌色。
4. **四类质量门禁进入脚手架**：SDD（spec/plan/tasks）、DDD（DOMAIN.md）、BDD（features + runner）、TDD（tests），而不是后补文档。
5. **Agent 写入前后都要有证据**：CLI 返回 bytes/sha256/out；页面迁移保留 before/after HTML；失败时 fail closed。
6. **站点侧不装插件**：插件只负责渲染，Agent 负责写入与回读；旧短代码、PHP 站点插件、WooCommerce 运行时都不是依赖。
7. **WordPress 静态注入要防格式破坏**：内联 CSS/JS 先压缩，避免 `wpautop` 在 `<style>` 内插入段落标签。
8. **本地插件也要能独立生成和检查**：生成器固定质量门禁，检查器验证 manifest、工具命令、质量门禁路径与可执行测试。

## 生成一个新的本地插件

```powershell
python scripts\new_plugin.py --id ai-seo-example-module --name "AI SEO Example Module" --description "Deterministic static fragment for an AI SEO page." --write
python scripts\local_plugin_check.py --plugin plugins\ai-seo-example-module --run
```

生成内容：

```text
plugins/<id>/
  plugin.json          kind=local-cli、tools、output_contract、quality_gates
  cli.py               status / render 子命令，输出 JSON + sha256
  bdd.py               executable BDD runner
  features/smoke.feature
  tests/test_plugin.py
  spec/spec.md          FR-001
  spec/plan.md
  spec/tasks.md
  DOMAIN.md
  README.md
```

生成器默认 dry-run；只有 `--write` 才落盘，已存在目录会拒绝。

## 检查本地插件

```powershell
python scripts\local_plugin_check.py --plugin plugins\<id>
python scripts\local_plugin_check.py --plugin plugins\<id> --run
python scripts\local_plugin_check.py --plugin plugins\<id> --run --report reports\local-plugin-<id>.json
```

检查项：

- `plugin.json` 必填字段、semver、`kind`
- `tools` 的 name/description/command/parameters
- `output_contract.deterministic=true` 且 `site_plugin_required!=true`
- `quality_gates` 的 SDD/DDD/BDD/TDD 入口存在且可解析
- `--run` 执行 BDD 与 TDD，退出码必须为 0

## Agent 工作流

```text
需求 → 生成/更新 sidecar 或输入数据
→ 写 spec.md / plan.md / tasks.md（FR → T 映射）
→ 写 DOMAIN.md 与 features/*.feature
→ 实现纯渲染器（TDD）
→ python scripts/new_plugin.py --write（如为新插件）
→ python scripts/local_plugin_check.py --plugin ... --run
→ 生成静态片段（hash 记录）
→ Agent 写入目标页面 → 回读验证 → 保留 before/after 证据
```

## 与运行时插件的关系

- 需要模型在会话中注册工具、消费其他插件服务、参与审批/热重载：用 runtime 插件。
- 只需要按任务生成稳定文件/HTML/报告、便于人工回读或 Agent 后处理：用 local-cli 插件。
- 两者共享 manifest 概念，但不要把 local-cli 插件塞进 `config/plugins.json`；host 会跳过它们。
- 新插件同样遵守 `plugins/plugin-policy.json` 的红线：不提供 `gates/audit/ledger/status/oracle/approvals/trust` 能力，不绕过 `tools` 声明一致性。

## 本次实践的具体例子

AI SEO 仓库的 `plugins/ai-seo-woo-product-modules`（AI SEO 仓库内提交）：

- `kind` 约定来自本章；manifest 有不含 `kind` 的旧格式，检查器兼容缺省但建议新插件显式写 `kind: "local-cli"`。
- `output_contract`：`static-html-fragment`、内联 CSS、box 内联脚本、确定性输出。
- 质量门禁：`specs/013-*`、`DOMAIN.md`、`features/*.feature`、`tests/test_*.py`。
- 站点侧没有 AI SEO Woo 插件；6 个公开页与 2 个草稿页是静态片段。

# Spec Kit 联合部署评估（ai-coding / Ads automation）

日期：2026-12-03　｜　结论：**CLI 安装到位；仓库内 `specify init` 暂缓，先做双轨桥接。**

## 现状

| 项 | ai-coding（vibe-delivery） | Ads automation |
|---|---|---|
| SDD 形态 | 自有 JSON 契约：`spec.json`（L1–L3）、`ddd.json`、`feature`、`tasks`、`trace` + 14 道门禁 | 手工 Spec Kit 风格：`constitution` + `specs/001`（spec/plan/tasks/checklist） |
| 机器强制 | `audit` / 14 gates / `check_project` / CI | `sdd_check`（20）+ `governance_selfcheck`（31）/ CI |
| `.specify/` | 无 | 有（手工 constitution，无官方 scripts/templates） |
| `specify` CLI | **已安装 1.4.7**（用户级） | 同机可用 |

CLI 验证：

```text
uv tool install specify-cli   -> 1.4.7
specify init <temp> --integration copilot --ignore-agent-tools
-> .specify/{memory,templates,scripts,workflows} + .github/skills/speckit-*
```

## 是否在 ai-coding 执行 `specify init`？

**暂不。** 理由：

1. **双源真相**：ai-coding 的 `spec.json` 是门禁输入（META/TIER/SPEC/DDD/BDD/TDD/TRACE 都读它）。Spec Kit 的 `spec.md` 是叙述性文档，两者并存会产生“以哪个为准”的歧义。
2. **门禁更强**：现有 14 道门禁包含真值哈希、变异分数、成本、签核；Spec Kit 的 `/speckit.analyze` 是文本一致性检查，不能替代。
3. **agent 集成不匹配**：`specify init` 生成 `.github/skills/speckit-*`（Copilot 等），DSH 当前不消费；直接 init 会引入未使用的命令文件。
4. **迁移成本**：现有 4 个示例包 + 试点证据需要映射到 `spec.md`，短期收益低于维护成本。

## 推荐的双轨模型

```text
specs/<feature>/spec.md        # Spec Kit 叙述：为什么、用户故事、验收
specs/<feature>/plan.md
specs/<feature>/tasks.md
examples/<CHG>/spec.json       # 机器契约：REQ、分级、门禁输入（不变）
governance/changes/<ID>/       # 证据：TDD/trace/decision（不变）
```

桥接规则：

- `spec.md` 的 `FR-###` 必须在 `spec.json` 有对应 `REQ-###`；在 `trace.json` 增加 `fr` 字段或维护 `specs/<feature>/bridge.json`。
- 新功能先写 `specs/`（产品意图），再落 `examples/`（门禁包）；已有变更不强制回填。
- 两个仓库共用一份 constitution 模板与 `sdd_check` 规则。

## 联合检查

新增 `scripts/sdd_joint_check.py`：

```powershell
python scripts\sdd_joint_check.py
python scripts\sdd_joint_check.py --ads-root "D:\Ads automation"
```

检查：

- ai-coding：`examples/*/spec.json` 可解析、含 intent/acceptance、`docs/` 存在；
- Ads：`sdd_check.py` 与 `governance_selfcheck.py` 均返回 0；
- 输出两边的 feature/package 数量与失败项。

它不是 CI 门禁（依赖外部路径），作为跨仓发布前检查。

## 何时真正 init

满足任一条件再执行：

1. 需要用 `/speckit.*` 做产品发现/多 agent 协作；
2. 团队接受 `spec.md` 为叙述层、JSON 为门禁层的双轨；
3. 先在分支跑 `specify init . --integration <agent>`，审查 diff 后再合并。

迁移顺序：constitution → `specs/` → bridge 映射 → 逐步把新变更纳入双轨；**不要**一次性替换现有 JSON 包。

## 成本与风险

| 项 | 估计 |
|---|---|
| CLI 安装 | 已完成（uv 用户级，可 `uv tool uninstall specify-cli` 回退） |
| ai-coding init + 审查 | 0.5–1 天 |
| 双轨桥接 | 每个 feature 30–60 分钟 |
| 主要风险 | 双源不一致、`.github/skills` 噪声、后续 CLI 升级覆盖模板 |

## 结论

- **CLI：装**（已装，联合调用可用）。
- **ai-coding：暂不 init**；先以 `specs/` + `examples/` 双轨和 `sdd_joint_check` 联合产出。
- Ads 的手工 `.specify` 可在需要时用官方模板替换，但要保留 `sdd_check` 与 `governance_selfcheck`。

# 门禁与 SDD/DDD/BDD/TDD 的阶段嵌入

## 结论

**以前：门禁是“后置全量审计”**——`audit` 在变更完成后一次跑 14 道门禁并生成账本，开发过程中容易反复跑全量 `audit`/`check_project`，既慢又重复读取。  
**现在：新增阶段检查点**，把门禁前移到对应的 SDD/DDD/BDD/TDD 阶段；全量审计仍是合并前的最终闸门，但不再是唯一的执行时机。

## 阶段 → 门禁

| 阶段 | 对应方法层 | 门禁 | 数量 |
|---|---|---|---|
| `spec` | SDD（L1–L3）+ DDD | G-META-01、G-TIER-01、G-SPEC-L1/L2/L3、G-DDD-01 | 6 |
| `test` | 上面的 + BDD + TDD + TRACE | 再加 G-BDD-01、G-TDD-01、G-TRACE-01 | 9 |
| `verify` | 全部（Oracle/变异/成本/签核） | 再加 G-ORACLE-01、G-MUT-01、G-COST-01/02、G-REVIEW-01 | 14 |

```powershell
python scripts\plugin_cli.py checkpoint --phase spec
python scripts\plugin_cli.py checkpoint --phase test
python scripts\plugin_cli.py checkpoint --phase verify
python scripts\plugin_cli.py checkpoint --phase spec --change CHG-2026-001
```

输出：`phase / change_id / status / gates（只列非 skip）/ findings`；退出码 0=pass、1=warn、2=fail。

## 怎么嵌进实践

1. **写 spec/DDD 时**：只跑 `--phase spec`。缺 REQ、缺 DDD 不变量、分级不符会立即暴露，不必等变异测试。
2. **写场景/测试时**：跑 `--phase test`。BDD 映射、TDD 红绿、trace 覆盖即时反馈；**不触发** oracle/变异/成本/签核。
3. **提交 PR 前**：跑 `--phase verify`（等价全量门禁）；`audit` 仍负责写账本与工作簿，`check_project` 仍是发布闸门。
4. **不要每改一行就跑全量 `audit`**：spec/test 阶段足够；verify 只在阶段末尾/PR 前跑。

## 避免重复读取与空跑

- 每次 checkpoint 只 `load_context()` **一次**，所有门禁用同一个 `ctx`；不会为每道门禁重新解析 package。
- `spec`/`test` 阶段不构建工作簿、不跑变异、不读 oracle 哈希；`verify` 才触发 `G-MUT-01`。
- `G-TDD-01` 只校验证据文件，不重复执行测试；`G-MUT-01` 只在 verify 执行一次变异。
- 模型工具侧：用 `contextual_estimate` 一次拿“估算 + 上下文”，避免分别调用 estimate 与 context 造成重复读取；插件服务复用同一 `ctx.root`。

## 实测（本仓库 CHG-2026-001，T2）

| 阶段 | 非 skip 门禁 | 结果 |
|---|---|---|
| spec | 6 | pass |
| test | 9 | pass |
| verify | 14 | pass |

耗时均在 ~0.4s 量级（本仓库变异测试很快）；在真实大仓库中 verify 的变异与测试才是主要成本，前两个阶段保持轻量。

## 仍未做（诚实边界）

- 没有跨阶段缓存/增量：每次 checkpoint 仍完整加载 package 文件；如果上下文很大，可加基于文件哈希的 context 缓存。
- `audit`/`check_project` 仍是全量：它们负责账本、工作簿、STATUS，不能省略；只是**不必在开发循环里反复跑**。
- 门禁没有嵌入到“对话回合”里自动触发；阶段检查点需要由代理/人显式调用。后续可把 `checkpoint` 挂到工具（如 `gate_checkpoint`）让模型在写 spec/test 后自动调用。

## 嵌入关系图

```text
SDD/DDD 编写 ──► checkpoint spec   (META/TIER/SPEC/DDD)
     │
BDD/TDD 编写 ──► checkpoint test   (BDD/TDD/TRACE，无变异)
     │
PR 前 ────────► checkpoint verify (Oracle/MUT/Cost/Review)
     │
合并前 ───────► audit + check_project（账本/工作簿/STATUS）
```


## 模型工具与自动调用（B1/B2）

- B1：`governance` 插件注册工具 `gate_checkpoint(phase, change?)`，返回精简的 `status / gates / findings`。模型可直接调用：

```powershell
python scripts\plugin_cli.py tool gate_checkpoint --args-file .\args.json
# args.json: {"phase":"spec"}
```

- B2：触发规则写入 `AGENTS.md`：改 `specs/**`、spec/DDD 文件后调 `spec`；改 `features/**`、`evidence/tdd.json` 后调 `test`；开 PR 前调 `verify`。当前是**指令级自动**（代理按契约调用），不是 DSH 生命周期 hook。
- 去重：工具按 package/config 内容哈希 + 5 秒 TTL 去重，完全相同的输入会返回 `deduplicated: true` 与上次结果；不缓存门禁结果到文件之外，TTL 过期或文件变化即重跑。
- 窄版 A：`load_context_cached()` 在**同一进程内**缓存 `load_context`（key 含 package/decisions/config 内容哈希，命中返回深拷贝）；不缓存门禁结果、不跨进程共享。CLI 每次新进程时收益有限，长驻宿主/连续工具调用时有效。

DSH hook（`dsh-hook-protocol`）监听文件写入实现真自动调用仍是后续项；当前指令级触发零侵入、可立即执行。

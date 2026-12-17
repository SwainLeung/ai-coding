# CEM 轻量上下文索引

## 为什么

五种模型中，CEM（Context-Enhanced Model）是把代码库、文档、历史证据作为上下文注入规划。本仓库已有 `config/method-stack.json`（规则上下文）与 `evidence/`（时序证据）；本索引补上**可检索**的一层，但不夸大为向量 RAG。

## 做什么

`src/vibe_delivery/context_index.py` 扫描：

- `examples/*/{spec,ddd,tasks,trace}.json`
- `examples/*/features/*.feature`
- `examples/*/evidence/tdd.json`
- `examples/*/oracle/*`
- `decisions/*.md`
- `docs/*.md`
- `reports/pilot/*/transplant.json`
- `config/*.json`（跳过 `binding.*` / `*local*`）

每条记录：路径、类型、字符数、压缩后的 800 字符摘要。

```powershell
python scripts\build_context_index.py                 # 统计
python scripts\build_context_index.py --query "coupon"
python scripts\build_context_index.py --write         # 生成 reports/context-index.json
```

## 输出示例

```json
{
  "path": "examples/CHG-2026-001-coupon/spec.json",
  "kind": "spec",
  "chars": 1234,
  "excerpt": "...",
  "score": 3
}
```

当前索引约 60 条（随文档增长）。

## 用法

1. 规划新变更前，先用 `--query` 找相似 spec / DDD / oracle / 试点报告；
2. 把命中的路径写入新变更的 `spec.json` 的 `context_refs` 或 `trace.json`；
3. 修改文档后重建 `reports/context-index.json`（可选，CI 不强制）。

## 与“完整 CEM”的差距

| 能力 | 当前 | 完整 CEM 需要 |
|---|---|---|
| 代码库索引 | 文件级摘要 | AST/符号级索引 |
| 检索 | 关键词计数 | 向量/混合检索 |
| 上下文注入 | 人工查询 | 自动装配到 prompt |
| 版本一致性 | 需手动重建 | 索引与代码版本绑定 |

这些差距是**有意的**：本仓库的角色是 PDM+TDM 参考实现，CEM 只做低冲突增强。

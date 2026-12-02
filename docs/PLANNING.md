# Backlog 规划

把多个候选变更放进一个 JSON，用试点基线批量估算，得到排序、总量与区间。

## 输入

参考 [`config/backlog.example.json`](../config/backlog.example.json)：

```json
{
  "items": [
    {"id": "NEXT-001", "project": "A", "title": "规则小修", "tier": "T0", "files": 1, "diff_lines": 20, "scenarios": 0, "tests": 2},
    {"id": "NEXT-002", "project": "B", "title": "单上下文变更", "tier": "T1", "files": 3, "diff_lines": 120, "scenarios": 1, "tests": 6}
  ]
}
```

## 运行

```powershell
python scripts\plan_changes.py --input config\backlog.example.json
python scripts\plan_changes.py --input config\backlog.example.json --format md --out reports\planning\backlog.md
```

## 输出

示例（当前系数）：

| ID | 分级 | 人工（h） | 区间 | 测试耗时（s） |
|---|---|---|---|---|
| NEXT-001 | T0 | 0.3 | 0.2–0.41 | 0.04 |
| NEXT-002 | T1 | 1.03 | 0.67–1.39 | 0.12 |
| NEXT-003 | T2 | 2.59 | 1.68–3.5 | 0.24 |

合计 3.92h（2.55–5.3h），按 expected 升序排列。

## 用法建议

1. 按 **T0 → T1 → T2** 排期，先清小变更建立节奏；
2. 用 `high` 做承诺、`expected` 做计划、`low` 做乐观目标；
3. T2 项单独留签核与回滚时间（模型未计入评审等待）；
4. 新试点完成后回填基线并重跑 `calibrate_estimates.py --write`，再重新规划。

## 边界

- 模型只估“设计与实现 + 测试”，不含需求澄清、跨团队等待、发布窗口。
- 样本仍小，输出 `confidence=low`；不要用它替代排期评审。

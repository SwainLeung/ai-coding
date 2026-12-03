# 工期估算（T1/T2 基线）

用真实试点回填的基线，给后续项目一个**数量级**估算，而不是承诺。

## 基线

| 基线 | 分级 | 人工 | 测试 | 文件 | 行数 | 场景 | 测试数 | 样本 |
|---|---|---|---|---|---|---|---|---|
| `SSOT-T1` | T1 | **1.0h** | **0.125s** | 2 | 24 | 1 | 10 | 1 |
| `ADS-T1` | T1 | **0.5h** | **0.011s** | 2 | 12 | 1 | 9 | 1 |
| `AINOVEL-T2` | T2 | 3.5h | 0.25s | 17 | 714 | 5 | 8 | 1 |

数据在 [`config/estimates.json`](../config/estimates.json)，来源是 `reports/pilot/*/transplant.json`。

## 公式

```text
hours = base[tier]
      + files × 0.05
      + diff_lines/100 × 0.10
      + scenarios × 0.15
      + tests × 0.01

hours = hours × calibration_factor(1.05)
test_seconds = tests × 0.02
区间：T0/T2 ±35%，T1 ±60%，下限 0.2h
```

`base`：T0 0.2h、T1 0.5h、T2 1.0h。样本 <3 时置信度固定 `low`。

## 用法

```powershell
python scripts\estimate_change.py --tier T1 --files 2 --diff-lines 24 --scenarios 1 --tests 10
python scripts\estimate_change.py --tier T2 --files 12 --diff-lines 400 --scenarios 4 --tests 12
```

输出 JSON：`human_hours{expected,low,high}`、`test_seconds`、`baselines`、`confidence`。

脚手架 dry-run 也会附带一个默认估算（files=3、80 行、1 场景、4 测试），便于立项时先看量级。

## 解读

- **T1 基准**：SSOT 实测 1.0h、10 tests 0.125s；模型给 0.85h，落在区间内。
- **T2 基准**：AI novel 累计 3.5h（含两次 TDD、CI、Ruleset），模型给 3.3h 左右。
- **不要**把区间当承诺：样本只有 1 个/分级，真实项目按 `PILOT-PLAN.md` 回填后应更新本表。
- 门禁本身通常 <1s，成本主要在写规范、RED/GREEN 与评审，不在执行。

## 校准方法

1. 新试点完成后，把实际人工小时与测试秒数写入 `reports/pilot/<id>/metrics.json`；
2. 在 `config/estimates.json` 增加一条 `baseline`（`sample_size` +1）；
3. 若偏差 >50%，调整 `model` 的系数并在 CHANGELOG 说明；
4. 重跑 `python scripts\estimate_change.py` 与 43+ 项测试。

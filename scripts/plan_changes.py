# -*- coding: utf-8 -*-
"""CLI：批量估算 backlog。"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.plan import plan  # noqa: E402


def _markdown(result: dict) -> str:
    lines = [
        "# Backlog 估算",
        "",
        "| ID | 项目 | 分级 | 人工（h） | 区间 | 测试 | 测试耗时（s） |",
        "|---|---|---|---|---|---|---|",
    ]
    for item in result["items"]:
        hours = item["human_hours"]
        lines.append(
            f"| {item['id']} | {item['project']} | {item['tier']} | {hours['expected']} | "
            f"{hours['low']}–{hours['high']} | {item['inputs']['tests']} | {item['test_seconds']} |"
        )
    totals = result["totals"]
    lines += [
        "",
        f"**合计**：{totals['expected']}h（{totals['low']}–{totals['high']}h），测试 {totals['test_seconds']}s；"
        f"共 {result['count']} 项（T0 {result['by_tier']['T0']} / T1 {result['by_tier']['T1']} / T2 {result['by_tier']['T2']}）。",
        "",
        f"> {result['note']} 置信度：{result['confidence']}。",
    ]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Plan a backlog using pilot baselines.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--format", choices=["json", "md"], default="json")
    parser.add_argument("--out")
    args = parser.parse_args(argv)

    backlog = json.loads(Path(args.input).read_text(encoding="utf-8"))
    try:
        result = plan(backlog)
    except (KeyError, ValueError) as exc:
        print(f"invalid backlog: {exc}", file=sys.stderr)
        return 2
    text = _markdown(result) if args.format == "md" else json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"written: {args.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

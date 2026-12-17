# -*- coding: utf-8 -*-
"""CLI：构建/查询 CEM 轻量上下文索引。"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.context_index import build, search  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build or query the lightweight CEM context index.")
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--write", action="store_true", help="Write reports/context-index.json")
    parser.add_argument("--query", help="Keyword query")
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args(argv)

    index = build(Path(args.root))
    if args.write:
        out = Path(args.root) / "reports" / "context-index.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"written: {out}")
    if args.query:
        print(json.dumps(search(index, args.query, args.limit), ensure_ascii=False, indent=2))
    elif not args.write:
        print(json.dumps({"entries": len(index["entries"]), "kinds": sorted({e["kind"] for e in index["entries"]})}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

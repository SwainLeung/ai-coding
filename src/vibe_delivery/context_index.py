# -*- coding: utf-8 -*-
"""CEM 轻量上下文索引：把 spec/DDD/BDD/契约/证据/试点报告编成可检索文本。

不是向量 RAG；提供确定性的关键词检索，供规划阶段引用代码库上下文。
"""

from __future__ import annotations

import re
from pathlib import Path

PATTERNS = [
    ("spec", "examples/*/spec.json"),
    ("ddd", "examples/*/ddd.json"),
    ("feature", "examples/*/features/*.feature"),
    ("tasks", "examples/*/tasks.json"),
    ("trace", "examples/*/trace.json"),
    ("evidence", "examples/*/evidence/tdd.json"),
    ("oracle", "examples/*/oracle/*"),
    ("decision", "decisions/*.md"),
    ("doc", "docs/*.md"),
    ("pilot", "reports/pilot/*/transplant.json"),
    ("config", "config/*.json"),
]


def _excerpt(text: str, limit: int = 800) -> str:
    return re.sub(r"\s+", " ", text).strip()[:limit]


def build(root: Path) -> dict:
    root = root.resolve()
    entries: list[dict] = []
    for kind, pattern in PATTERNS:
        for path in sorted(root.glob(pattern)):
            if not path.is_file():
                continue
            if "binding" in path.name or "local" in path.name:
                continue
            try:
                text = path.read_text(encoding="utf-8-sig")
            except (UnicodeDecodeError, OSError):
                continue
            entries.append(
                {
                    "path": path.relative_to(root).as_posix(),
                    "kind": kind,
                    "chars": len(text),
                    "excerpt": _excerpt(text),
                }
            )
    entries.sort(key=lambda e: e["path"])
    return {"schema_version": "vibe-delivery-context-index@1.0.0", "entries": entries}


def search(index: dict, query: str, limit: int = 10) -> list[dict]:
    terms = [t.lower() for t in query.split() if t.strip()]
    if not terms:
        return []
    scored = []
    for entry in index.get("entries", []):
        haystack = (entry["path"] + " " + entry["excerpt"]).lower()
        score = sum(haystack.count(term) for term in terms)
        if score:
            scored.append({**entry, "score": score})
    scored.sort(key=lambda e: (-e["score"], e["path"]))
    return scored[: max(0, limit)]

# -*- coding: utf-8 -*-
"""blast radius 分级：从变更信号计算最小可接受分级。"""

from __future__ import annotations

from pathlib import Path

RANK = {"T0": 0, "T1": 1, "T2": 2}
DOC_SUFFIXES = {".md", ".txt", ".rst", ".adoc"}
CODE_SUFFIXES = {".py", ".js", ".ts", ".tsx", ".java", ".go", ".rb", ".php", ".sql", ".json", ".yml", ".yaml"}


def _is_doc_only(files: list[str]) -> bool:
    return bool(files) and all(Path(f).suffix.lower() in DOC_SUFFIXES for f in files)


def compute_tier(manifest: dict, tiers_cfg: dict) -> tuple[str, list[str]]:
    """返回 (计算分级, 依据列表)。声明分级低于计算结果即视为降级。"""
    reasons: list[str] = []
    files = [str(f) for f in manifest.get("files", [])]
    signals = set(manifest.get("signals", []))
    diff_lines = int(manifest.get("diff_lines", 0) or 0)
    tiers = {t["id"]: t for t in tiers_cfg["tiers"]}
    protected_paths = tiers_cfg.get("protected_paths", [])
    protected_signals = set(tiers_cfg.get("protected_signals", []))

    hit_signals = sorted(signals & protected_signals)
    if hit_signals:
        reasons.append(f"命中受保护信号 {hit_signals}")
    hit_paths = [f for f in files if any(f.startswith(p) for p in protected_paths)]
    if hit_paths:
        reasons.append(f"命中受保护路径 {hit_paths}")
    if reasons:
        return "T2", reasons

    t0, t1 = tiers["T0"], tiers["T1"]
    if diff_lines > t1["max_diff_lines"] or len(files) > t1["max_files"]:
        reasons.append(f"文件 {len(files)} 个 / 变更 {diff_lines} 行超出 T1 上限")
        return "T2", reasons
    if _is_doc_only(files) and len(files) <= t0["max_files"] and diff_lines <= t0["max_diff_lines"]:
        reasons.append("纯文档变更且在 T0 上限内")
        return "T0", reasons
    reasons.append(f"行为变更，落在 T1 上限内（文件 {len(files)} / 行 {diff_lines}）")
    return "T1", reasons


def is_downgrade(declared: str, computed: str) -> bool:
    return RANK.get(declared, -1) < RANK.get(computed, 2)

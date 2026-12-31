# -*- coding: utf-8 -*-
"""加载变更包并跑完 14 道门禁。"""

from __future__ import annotations

import ast
import copy
import hashlib
import json
import re
from pathlib import Path

from . import gates as G
from .constants import ROOT, load_json, sha256_file
from .models import worst_status
from .tiers import compute_tier

GATE_ORDER = [
    "G-META-01",
    "G-TIER-01",
    "G-SPEC-L1",
    "G-SPEC-L2",
    "G-SPEC-L3",
    "G-DDD-01",
    "G-BDD-01",
    "G-TDD-01",
    "G-TRACE-01",
    "G-ORACLE-01",
    "G-MUT-01",
    "G-COST-01",
    "G-COST-02",
    "G-REVIEW-01",
]

REQUIRED_LEVEL = {"T0": "L1", "T1": "L2", "T2": "L3"}
DEFAULT_CHANGE = "examples/CHG-2026-001-coupon"


def parse_scenarios(feature_dir: Path) -> list[dict]:
    scenarios: list[dict] = []
    for path in sorted(feature_dir.glob("*.feature")):
        tags: list[str] = []
        current = None
        for raw in path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if line.startswith("@"):
                tags = re.findall(r"@([\w:.-]+)", line)
                continue
            if line.startswith("场景") or line.startswith("Scenario"):
                current = {
                    "title": line.split(":", 1)[-1].strip(),
                    "file": path.as_posix().split("examples/")[-1],
                    "tags": list(tags),
                    "req": next((t.split(":", 1)[1] for t in tags if t.startswith("req:")), ""),
                    "tests": [t.split(":", 1)[1] for t in tags if t.startswith("test:")],
                    "has_given": False,
                    "has_when": False,
                    "has_then": False,
                    "steps": 0,
                }
                tags = []
                scenarios.append(current)
                continue
            if current is None:
                continue
            if line.startswith(("假如", "假设", "Given")):
                current["has_given"] = True
                current["steps"] += 1
            elif line.startswith(("当", "When")):
                current["has_when"] = True
                current["steps"] += 1
            elif line.startswith(("那么", "Then")):
                current["has_then"] = True
                current["steps"] += 1
    return scenarios


def parse_test_names(test_file: Path) -> list[str]:
    tree = ast.parse(test_file.read_text(encoding="utf-8"))
    return [
        node.name
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_")
    ]


def gate_costs_by_tier(gates_cfg: dict, tiers_cfg: dict) -> dict:
    costs = {g["id"]: int(g["cost_seconds"]) for g in gates_cfg["gates"]}
    return {
        t["id"]: sum(costs.get(g, 0) for g in t["required_gates"])
        for t in tiers_cfg["tiers"]
    }


def _optional_json(path: Path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else default


def _primary_test_file(package_dir: Path) -> Path | None:
    tests_dir = package_dir / "tests"
    if not tests_dir.is_dir():
        return None
    candidates = sorted(tests_dir.glob("test_*.py"))
    return candidates[0] if candidates else None


def load_context(root: Path = ROOT, change_dir: str = DEFAULT_CHANGE) -> dict:
    package_dir = root / change_dir
    manifest = load_json(package_dir / "manifest.json")
    test_file = _primary_test_file(package_dir)
    steps_path = package_dir / "features" / "steps.py"
    decisions = [
        json.loads(p.read_text(encoding="utf-8"))
        for p in sorted((root / "decisions").glob("*.json"))
    ]
    gates_cfg = load_json(root / "config" / "gates.json")
    tiers_cfg = load_json(root / "config" / "tiers.json")
    local_truth = package_dir / "oracle" / "truth-oracle.json"
    local_mutants = package_dir / "mutants.json"
    truth_cfg = _optional_json(local_truth, None) or load_json(root / "config" / "truth-oracle.json")
    mutation_cfg = _optional_json(local_mutants, None) or load_json(root / "config" / "mutation.json")
    ctx = {
        "root": root,
        "package_dir": package_dir,
        "change_dir": change_dir,
        "manifest": manifest,
        "manifest_sha256": sha256_file(package_dir / "manifest.json"),
        "spec": _optional_json(package_dir / "spec.json", {}),
        "ddd": _optional_json(package_dir / "ddd.json", {}),
        "tasks": _optional_json(package_dir / "tasks.json", {}),
        "trace": _optional_json(package_dir / "trace.json", {}),
        "tdd": _optional_json(package_dir / "evidence" / "tdd.json", {}),
        "decisions": decisions,
        "truth_cfg": truth_cfg,
        "mutation_cfg": mutation_cfg,
        "mutation_root": package_dir if local_mutants.is_file() else root,
        "policy": load_json(root / "config" / "policy.json"),
        "gates_cfg": gates_cfg,
        "tiers_cfg": tiers_cfg,
        "scenarios": parse_scenarios(package_dir / "features"),
        "test_names": parse_test_names(test_file) if test_file else [],
        "test_file_sha256": sha256_file(test_file) if test_file else "",
        "steps_source": steps_path.read_text(encoding="utf-8") if steps_path.is_file() else "",
        "gate_costs_by_tier": gate_costs_by_tier(gates_cfg, tiers_cfg),
    }
    ctx["computed_tier"], ctx["tier_reasons"] = compute_tier(manifest, tiers_cfg)
    ctx["required_spec_level"] = REQUIRED_LEVEL.get(manifest.get("declared_tier", "T2"), "L3")
    return ctx


GATE_FUNCS = {
    "G-META-01": G.gate_meta,
    "G-TIER-01": G.gate_tier,
    "G-SPEC-L1": G.gate_spec,
    "G-SPEC-L2": G.gate_spec_l2,
    "G-SPEC-L3": G.gate_spec_l3,
    "G-DDD-01": G.gate_ddd,
    "G-BDD-01": G.gate_bdd,
    "G-TDD-01": G.gate_tdd,
    "G-TRACE-01": G.gate_trace,
    "G-ORACLE-01": G.gate_oracle,
    "G-MUT-01": G.gate_mutation,
    "G-COST-01": G.gate_cost,
    "G-COST-02": G.gate_cost_value,
    "G-REVIEW-01": G.gate_review,
}


PHASE_GATES = {
    "spec": ["G-META-01", "G-TIER-01", "G-SPEC-L1", "G-SPEC-L2", "G-SPEC-L3", "G-DDD-01"],
    "test": [
        "G-META-01", "G-TIER-01", "G-SPEC-L1", "G-SPEC-L2", "G-SPEC-L3", "G-DDD-01",
        "G-BDD-01", "G-TDD-01", "G-TRACE-01",
    ],
    "verify": list(GATE_ORDER),
}


_CONTEXT_CACHE: dict[tuple[str, str], tuple[str, dict]] = {}


def package_fingerprint(root: Path, change_dir: str = DEFAULT_CHANGE) -> str:
    root = root.resolve()
    digest = hashlib.sha256()
    for base in (root / change_dir, root / "decisions", root / "config"):
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*")):
            if not path.is_file() or "__pycache__" in path.parts or path.suffix == ".pyc":
                continue
            digest.update(path.relative_to(root).as_posix().encode("utf-8"))
            digest.update(path.read_bytes())
    return digest.hexdigest()


def load_context_cached(root: Path = ROOT, change_dir: str = DEFAULT_CHANGE) -> dict:
    """进程内缓存 load_context；key 含 package/decisions/config 内容哈希，命中返回深拷贝。"""
    key = (str(Path(root).resolve()), change_dir)
    fingerprint = package_fingerprint(root, change_dir)
    hit = _CONTEXT_CACHE.get(key)
    if hit is not None and hit[0] == fingerprint:
        return copy.deepcopy(hit[1])
    ctx = load_context(root, change_dir)
    _CONTEXT_CACHE[key] = (fingerprint, copy.deepcopy(ctx))
    return ctx


def run_package(root: Path = ROOT, change_dir: str = DEFAULT_CHANGE, phases: list[str] | None = None) -> dict:
    ctx = load_context_cached(root, change_dir)
    allowed = None
    if phases:
        for phase in phases:
            if phase not in PHASE_GATES:
                raise ValueError(f"unknown phase: {phase}")
        allowed = set().union(*(PHASE_GATES[p] for p in phases))
    required = next(
        t["required_gates"] for t in ctx["tiers_cfg"]["tiers"] if t["id"] == ctx["manifest"]["declared_tier"]
    )
    results = []
    for gate_id in GATE_ORDER:
        if gate_id not in required or (allowed is not None and gate_id not in allowed):
            results.append(
                {
                    "gate_id": gate_id,
                    "layer": next(g["layer"] for g in ctx["gates_cfg"]["gates"] if g["id"] == gate_id),
                    "name": next(g["name"] for g in ctx["gates_cfg"]["gates"] if g["id"] == gate_id),
                    "status": "skip",
                    "cost_seconds": next(g["cost_seconds"] for g in ctx["gates_cfg"]["gates"] if g["id"] == gate_id),
                    "blocking": next(g["blocking"] for g in ctx["gates_cfg"]["gates"] if g["id"] == gate_id),
                    "detail": "该分级未启用",
                    "findings": [],
                }
            )
            continue
        results.append(GATE_FUNCS[gate_id](ctx).as_dict())

    findings = [f for r in results for f in r["findings"]]
    severity_rank = {"fail": 0, "warn": 1, "info": 2}
    risk_rank = {"高": 0, "中": 1, "低": 2}
    gate_rank = {gid: i for i, gid in enumerate(GATE_ORDER)}
    findings.sort(
        key=lambda f: (
            severity_rank.get(f["severity"], 3),
            risk_rank.get(f["risk"], 3),
            gate_rank.get(f["gate"], 99),
        )
    )
    statuses = [r["status"] for r in results if r["status"] != "skip"]
    mutation = ctx.get("mutation_run", {"score": 0.0, "killed": 0, "total": 0, "results": []})
    return {
        "change_id": ctx["manifest"]["id"],
        "title": ctx["manifest"]["title"],
        "owner": ctx["manifest"]["owner"],
        "declared_tier": ctx["manifest"]["declared_tier"],
        "computed_tier": ctx["computed_tier"],
        "tier_reasons": ctx["tier_reasons"],
        "spec_level": ctx["spec"]["level"],
        "context": ctx["ddd"].get("bounded_context", ""),
        "requirements": len(ctx["spec"].get("requirements", [])),
        "scenarios": len(ctx["scenarios"]),
        "tasks": len(ctx["tasks"].get("tasks", [])),
        "trace_coverage": ctx.get("trace_coverage", 0.0),
        "mutation": mutation,
        "status": worst_status(statuses),
        "gates": results,
        "findings": findings,
        "gate_costs": ctx["gate_costs_by_tier"],
        "files": len(ctx["manifest"].get("files", [])),
        "diff_lines": ctx["manifest"].get("diff_lines", 0),
        "ctx": ctx,
    }

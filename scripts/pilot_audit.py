# -*- coding: utf-8 -*-
"""只读试点评估：对一个真实仓库做画像、分级与门禁就绪度检查。

用法：
  python scripts/pilot_audit.py --root "D:\\AI novel" --id ai-novel

不修改目标仓库；结果写 reports/pilot/<id>/readiness.json|md。
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vibe_delivery.constants import load_json  # noqa: E402
from vibe_delivery.tiers import compute_tier  # noqa: E402

SIGNAL_PATTERNS = {
    "money": ("payment", "billing", "price", "refund", "invoice", "money", "coupon"),
    "auth": ("auth", "permission", "role", "token", "login", "credential"),
    "pii": ("pii", "privacy", "personal", "user_data"),
    "migration": ("migration", "migrate", "schema.sql", "alembic"),
    "api_contract": ("openapi", "swagger", "api-contract", "contract.json"),
}
ARTIFACTS = {
    "spec.json": "spec",
    "ddd.json": "ddd",
    "tasks.json": "tasks",
    "trace.json": "trace",
    "evidence/tdd.json": "tdd",
    "oracle": "oracle",
    "config/truth-oracle.json": "truth_registry",
    "features": "features",
    "decisions": "decisions",
}


def run(cmd: list[str], cwd: Path) -> tuple[int, str]:
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return proc.returncode, (proc.stdout or proc.stderr or "").strip()


def last_commit(root: Path) -> dict:
    code, out = run(["git", "show", "--numstat", "--format=%H%x09%an%x09%ad%x09%s", "--date=iso-strict", "HEAD"], root)
    if code != 0:
        return {"error": out}
    lines = out.splitlines()
    header = lines[0].split("\t")
    adds = dels = 0
    files = []
    for line in lines[1:]:
        parts = line.split("\t")
        if len(parts) != 3:
            continue
        added, deleted, path = parts
        if added.isdigit():
            adds += int(added)
        if deleted.isdigit():
            dels += int(deleted)
        files.append(path)
    return {
        "sha": header[0][:12] if header else "",
        "author": header[1] if len(header) > 1 else "",
        "date": header[2] if len(header) > 2 else "",
        "subject": header[3] if len(header) > 3 else "",
        "files": files,
        "files_changed": len(files),
        "insertions": adds,
        "deletions": dels,
    }


def detect_signals(files: list[str]) -> list[str]:
    joined = " ".join(files).lower()
    return [name for name, words in SIGNAL_PATTERNS.items() if any(w in joined for w in words)]


def count_tests(root: Path) -> dict:
    py = [p for p in root.rglob("test_*.py") if ".git" not in p.parts and "__pycache__" not in p.parts][:2000]
    js = [
        p
        for pattern in ("*.test.js", "*.test.ts", "*.spec.js", "*.spec.ts")
        for p in root.rglob(pattern)
        if ".git" not in p.parts and "node_modules" not in p.parts
    ][:2000]
    return {"python_test_files": len(py), "js_test_files": len(js), "python_samples": [str(p.relative_to(root)) for p in py[:5]]}


def status_freshness(root: Path) -> dict:
    status_path = root / "STATUS.json"
    if not status_path.is_file():
        return {"present": False}
    try:
        data = json.loads(status_path.read_text(encoding="utf-8"))
        generated = datetime.fromisoformat(data["generated_at"].replace("Z", "+00:00"))
        age_hours = round((datetime.now(timezone.utc) - generated).total_seconds() / 3600, 1)
        ttl = data.get("freshness_ttl_hours", 24)
        return {
            "present": True,
            "status": data.get("status"),
            "stage": data.get("stage"),
            "generated_at": data.get("generated_at"),
            "age_hours": age_hours,
            "ttl_hours": ttl,
            "fresh": age_hours <= ttl,
        }
    except (KeyError, ValueError) as exc:
        return {"present": True, "error": str(exc)}


def scan_change_packages(root: Path) -> list[dict]:
    """发现目标仓库内的采纳补丁（governance/changes/<id>/manifest.json）。"""
    base = root / "governance" / "changes"
    if not base.is_dir():
        return []
    packages = []
    for directory in sorted(base.iterdir()):
        manifest = directory / "manifest.json"
        if not manifest.is_file():
            continue
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        artifacts = {key: (directory / rel).exists() for rel, key in ARTIFACTS.items()}
        packages.append(
            {
                "path": str(directory.relative_to(root)),
                "id": data.get("id", directory.name),
                "tier": data.get("declared_tier"),
                "retrofit": bool(data.get("retrofit")),
                "artifacts_found": sum(1 for v in artifacts.values() if v),
                "artifacts_total": len(ARTIFACTS),
                "gaps": [k for k, v in artifacts.items() if not v],
            }
        )
    return packages


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read-only pilot readiness audit for a real repository.")
    parser.add_argument("--root", required=True)
    parser.add_argument("--id", required=True)
    parser.add_argument("--out", default=None)
    args = parser.parse_args(argv)

    target = Path(args.root).resolve()
    out_dir = Path(args.out) if args.out else ROOT / "reports" / "pilot" / args.id
    out_dir.mkdir(parents=True, exist_ok=True)

    code, branch = run(["git", "rev-parse", "--abbrev-ref", "HEAD"], target)
    code2, dirty = run(["git", "status", "--porcelain"], target)
    commit = last_commit(target)
    signals = detect_signals(commit.get("files", []))
    manifest = {
        "id": f"PILOT-{args.id}",
        "declared_tier": "T0",  # 故意声明最低档，检验计算分级是否升档
        "signals": signals,
        "files": [f for f in commit.get("files", []) if f.endswith((".py", ".js", ".ts", ".tsx", ".sql"))][:50],
        "diff_lines": commit.get("insertions", 0) + commit.get("deletions", 0),
    }
    tiers_cfg = load_json("config/tiers.json")
    computed, reasons = compute_tier(manifest, tiers_cfg)
    required = next(t["required_gates"] for t in tiers_cfg["tiers"] if t["id"] == computed)

    artifacts = {}
    for rel, key in ARTIFACTS.items():
        artifacts[key] = (target / rel).exists()
    found = sum(1 for v in artifacts.values() if v)

    tests = count_tests(target)
    governance = status_freshness(target)
    change_packages = scan_change_packages(target)
    readiness = {
        "schema_version": "vibe-delivery-pilot-readiness@1.0.0",
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "pilot_id": args.id,
        "target": str(target),
        "branch": branch if code == 0 else "unknown",
        "dirty": bool(dirty),
        "head": commit,
        "signals": signals,
        "computed_tier": computed,
        "tier_reasons": reasons,
        "required_gates": required,
        "required_gate_count": len(required),
        "artifacts": artifacts,
        "artifacts_found": found,
        "readiness_ratio": round(found / len(ARTIFACTS), 2),
        "governance": governance,
        "tests": tests,
        "change_packages": change_packages,
        "ci": (target / ".github" / "workflows").is_dir(),
        "docs": {
            "readme": (target / "README.md").is_file(),
            "agents": (target / "AGENTS.md").is_file(),
            "checklist": (target / "CHECKLIST.md").is_file(),
        },
        "verdict": "ready" if found == len(ARTIFACTS) else "not_ready",
    }

    (out_dir / "readiness.json").write_text(
        json.dumps(readiness, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    gaps = [k for k, v in artifacts.items() if not v]
    md = [
        f"# 试点就绪度 · {args.id}",
        "",
        f"- 目标：`{target}`",
        f"- HEAD：`{commit.get('sha')}` {commit.get('subject')}",
        f"- 变更规模：{commit.get('files_changed')} 文件 / +{commit.get('insertions')} / -{commit.get('deletions')}",
        f"- 计算分级：**{computed}**（{('；'.join(reasons))}）",
        f"- 需要门禁：{len(required)} 道",
        f"- 结构化产物：{found}/{len(ARTIFACTS)}（{readiness['readiness_ratio']:.0%}）",
        f"- 治理状态：{governance.get('status')} / 生成于 {governance.get('generated_at')}（{governance.get('age_hours')}h，TTL {governance.get('ttl_hours')}h，fresh={governance.get('fresh')}）",
        f"- 测试文件：Python {tests['python_test_files']} / JS {tests['js_test_files']}；CI：{readiness['ci']}",
        f"- 采纳补丁：{len(change_packages)} 个",
        "",
    ]
    for package in change_packages:
        md += [
            f"### {package['id']}（{'retrofit' if package['retrofit'] else 'standard'}，{package['tier']}）",
            "",
            f"- 产物：{package['artifacts_found']}/{package['artifacts_total']}",
            f"- 缺口：{'、'.join(package['gaps']) if package['gaps'] else '无'}",
            "",
        ]
    md += [
        "## 结论",
        "",
        (
            "目标仓库存在采纳补丁；仍需补 TDD/真值/变异证据才能通过完整 T2 门禁。"
            if change_packages
            else ("当前不具备直接接入 T2 门禁的条件；需先补规范、场景、追踪与真值证据。" if gaps else "可试点接入。")
        ),
        "",
    ]
    (out_dir / "readiness.md").write_text("\n".join(md), encoding="utf-8")

    print(json.dumps({k: readiness[k] for k in ("pilot_id", "computed_tier", "required_gate_count", "artifacts_found", "readiness_ratio", "verdict")}, ensure_ascii=False, indent=2))
    print(f"evidence: {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

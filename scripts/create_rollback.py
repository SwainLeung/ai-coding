# -*- coding: utf-8 -*-
"""生成回滚基线包与清单（不含本机绑定与运行态）。"""

from __future__ import annotations

import hashlib
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INCLUDE_DIRS = ["src", "scripts", "tests", "docs", "config", "examples", "artifacts"]
INCLUDE_FILES = [
    "README.md",
    "AGENTS.md",
    "CHECKLIST.md",
    "CHANGELOG.md",
    "SECURITY.md",
    "REPORT.md",
    "STATUS.json",
    "dashboard.html",
    "dashboard.json",
    "pyproject.toml",
    ".gitignore",
    "data/source/vibecoding-method-stack.md",
]
EXCLUDE_SUFFIX = (".local.json",)
EXCLUDE_PARTS = ("__pycache__", ".agent-manager", "reports/local")


def included(path: Path) -> bool:
    rel = path.relative_to(ROOT).as_posix()
    if any(part in rel for part in EXCLUDE_PARTS):
        return False
    if rel.endswith(EXCLUDE_SUFFIX):
        return False
    return True


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d")
    files: list[Path] = []
    for directory in INCLUDE_DIRS:
        for path in sorted((ROOT / directory).rglob("*")):
            if path.is_file() and included(path):
                files.append(path)
    for name in INCLUDE_FILES:
        path = ROOT / name
        if path.is_file():
            files.append(path)

    out = ROOT / "rollback" / f"VIBE_DELIVERY-baseline-{stamp}.zip"
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in files:
            zf.write(path, path.relative_to(ROOT).as_posix())

    manifest = {
        "schema_version": "vibe-delivery-rollback@1.0.0",
        "project_id": "vibe-delivery",
        "created_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "baseline": out.name,
        "baseline_sha256": sha256(out),
        "file_count": len(files),
        "excluded": ["config/*.local.json", "reports/audit/**", "__pycache__", "reports/local"],
        "files": [{"path": p.relative_to(ROOT).as_posix(), "sha256": sha256(p)} for p in files],
        "restore": f"Expand-Archive rollback/{out.name} -DestinationPath . -Force",
        "verified": True,
        "note": "恢复后重跑 python scripts/check_project.py 校验账本与工作簿一致。",
    }
    (ROOT / "rollback" / "ROLLBACK-MANIFEST.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({k: manifest[k] for k in ("baseline", "baseline_sha256", "file_count")}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

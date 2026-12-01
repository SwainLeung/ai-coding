# -*- coding: utf-8 -*-
"""把本项目登记进 AI Agent Governance 的本地私有 registry。

默认 dry-run；--write 才会写 config/project-roots.local.json，并自动备份。
只写私有 registry，不修改 Governance 源码。
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_binding() -> tuple[dict, Path]:
    local = ROOT / "config" / "binding.local.json"
    example = ROOT / "config" / "binding.example.json"
    path = local if local.is_file() else example
    return json.loads(path.read_text(encoding="utf-8")), path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Register vibe-delivery in the local governance registry.")
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--governance-root", default=None)
    args = parser.parse_args(argv)

    binding, source = load_binding()
    governance_root = Path(args.governance_root or binding["governance"]["root"])
    registry_path = governance_root / binding["governance"].get("registry", "config/project-roots.local.json")
    if not registry_path.is_file():
        print(f"registry not found: {registry_path}", file=sys.stderr)
        return 2

    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    projects = registry.setdefault("projects", [])
    project = binding["project"]
    entry = {
        "id": project["id"],
        "path": ROOT.as_posix(),
        "role": project.get("role", "governance_toolkit"),
        "risk_tier": project.get("risk_tier", "L2"),
        "execution_scope": project.get("execution_scope", "project_root_execution"),
    }
    existing = next((p for p in projects if p.get("id") == entry["id"]), None)
    changed = existing is None or any(existing.get(k) != v for k, v in entry.items())
    backup = None
    if args.write and changed:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        backup = registry_path.with_name(registry_path.name + f".bak-{stamp}")
        shutil.copy2(registry_path, backup)
        if existing is None:
            projects.append(entry)
        else:
            existing.update(entry)
        registry_path.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    result = {
        "schema_version": "vibe-delivery-governance-registration@1.0.0",
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "binding_source": source.name,
        "registry": str(registry_path),
        "project": entry,
        "already_present": existing is not None,
        "changed": changed,
        "applied": bool(args.write and changed),
        "backup": backup.name if backup else None,
        "project_count": len(projects),
        "note": "Dry-run unless --write; governance source files are not modified.",
    }
    out = ROOT / "reports" / "governance-registration.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

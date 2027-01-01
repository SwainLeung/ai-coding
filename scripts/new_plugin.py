# -*- coding: utf-8 -*-
"""Scaffold a local CLI plugin with SDD/DDD/BDD/TDD gates."""

from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "templates" / "local-plugin"


def _title(plugin_id: str) -> str:
    return " ".join(part.capitalize() for part in plugin_id.split("-"))


def generate(root: Path, plugin_id: str, name: str | None = None, description: str | None = None, *, write: bool = False) -> dict:
    if not re.match(r"^[a-z][a-z0-9-]*$", plugin_id):
        raise ValueError("plugin id must match ^[a-z][a-z0-9-]*$")
    root = root.resolve()
    target = root / "plugins" / plugin_id
    if target.exists():
        raise FileExistsError(f"plugin already exists: {target}")
    name = name or _title(plugin_id)
    description = description or f"Local deterministic plugin {name} for Agent handoff."
    replacements = {
        "{{plugin_id}}": plugin_id,
        "{{plugin_name}}": name,
        "{{description}}": description,
        "{{tool_name}}": plugin_id.replace("-", "_") + "_render",
    }
    planned = []
    for src in sorted(TEMPLATE.rglob("*.tmpl")):
        rel = src.relative_to(TEMPLATE)
        dest_rel = rel.with_name(rel.name[:-5]) if rel.name.endswith(".tmpl") else rel
        text = src.read_text(encoding="utf-8")
        for key, value in replacements.items():
            text = text.replace(key, value)
        planned.append({"path": str(target / dest_rel), "content": text})
    if write:
        for item in planned:
            path = Path(item["path"])
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(item["content"], encoding="utf-8")
    return {
        "ok": True,
        "kind": "local-cli",
        "plugin_id": plugin_id,
        "name": name,
        "target": str(target),
        "written": bool(write),
        "files": [Path(item["path"]).relative_to(target).as_posix() for item in planned],
        "next_steps": [
            f"Edit plugins/{plugin_id}/cli.py and replace build_artifact with your deterministic renderer.",
            f"Run: python scripts/local_plugin_check.py --plugin plugins/{plugin_id} --run",
            f"Add routes/tools to plugin.json; keep output_contract deterministic, site_plugin_required=false.",
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a local CLI plugin scaffold")
    parser.add_argument("--id", required=True)
    parser.add_argument("--name", default=None)
    parser.add_argument("--description", default=None)
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args(argv)
    try:
        result = generate(Path(args.root), args.id, args.name, args.description, write=args.write)
    except (ValueError, FileExistsError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# -*- coding: utf-8 -*-
"""P1 mechanism: verify script commands referenced by root Agent instructions exist."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = ("AGENTS.md", "README.md", ".cursorrules", ".windsurfrules", ".github/copilot-instructions.md")
PATTERN = re.compile(r"(?<![\w:])(scripts[\\/][A-Za-z0-9_./\\-]+\.py)")


def check(root: str | Path = ROOT) -> dict:
    root_path = Path(root).expanduser().resolve()
    references = []
    missing = []
    for name in FILES:
        path = root_path / name
        if not path.is_file():
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8-sig", errors="replace").splitlines(), 1):
            for match in PATTERN.finditer(line):
                rel = match.group(1).replace("\\", "/")
                exists = (root_path / rel).is_file()
                item = {"file": name, "line": number, "path": rel, "exists": exists, "text": line.strip()[:200]}
                references.append(item)
                if not exists:
                    missing.append(item)
    return {
        "schema_version": "vibe-delivery-agent-text-refs@1.0.0",
        "status": "pass" if not missing else "fail",
        "checked_files": [name for name in FILES if (root_path / name).is_file()],
        "references": references,
        "missing": missing,
        "note": "Checks only root Agent-facing files; historical docs and external tool paths are intentionally out of scope.",
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Check that scripts referenced by root Agent instructions exist")
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)
    report = check(args.root)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "checked_files": report["checked_files"], "references": len(report["references"]), "missing": report["missing"]}, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())

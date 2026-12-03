# -*- coding: utf-8 -*-
"""跨仓 SDD 联合检查：ai-coding 的 JSON 契约 + Ads 的 Spec Kit 风格产物。"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check_ai_coding() -> dict:
    examples = sorted((ROOT / "examples").glob("*/spec.json"))
    errors: list[str] = []
    for path in examples:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{path.name}: invalid json ({exc})")
            continue
        for key in ("intent", "acceptance"):
            if not data.get(key):
                errors.append(f"{path.parent.name}: spec.json missing {key}")
    return {"root": str(ROOT), "examples": len(examples), "errors": errors}


def _run(script: Path, cwd: Path) -> tuple[int, str]:
    result = subprocess.run(
        [sys.executable, str(script)],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    tail = (result.stdout or "") + (result.stderr or "")
    return result.returncode, tail.strip().splitlines()[-1] if tail.strip() else ""


def check_ads(root: Path) -> dict:
    scripts = root / "scripts"
    result = {"root": str(root), "sdd": None, "governance": None, "errors": []}
    for key, name in (("sdd", "sdd_check.py"), ("governance", "governance_selfcheck.py")):
        script = scripts / name
        if not script.is_file():
            result["errors"].append(f"{name} missing")
            result[key] = {"exit": None, "last": ""}
            continue
        code, last = _run(script, root)
        result[key] = {"exit": code, "last": last}
        if code != 0:
            result["errors"].append(f"{name} failed (exit {code})")
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Joint SDD check across ai-coding and Ads automation.")
    parser.add_argument("--ads-root", default=r"D:\Ads automation")
    args = parser.parse_args(argv)

    ai = check_ai_coding()
    ads_root = Path(args.ads_root)
    ads = check_ads(ads_root) if ads_root.is_dir() else {"root": str(ads_root), "errors": ["ads root not found"]}
    report = {"ai_coding": ai, "ads": ads, "ok": not ai["errors"] and not ads["errors"]}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

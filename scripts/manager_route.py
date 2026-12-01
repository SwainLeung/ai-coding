# -*- coding: utf-8 -*-
"""调用 AI Agent Manager 的只读 adapter prepare，记录控制面路由证据。"""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TASK = "gate audit layered SDD DDD BDD TDD delivery workbook"


def main() -> int:
    binding = json.loads((ROOT / "config" / "binding.local.json").read_text(encoding="utf-8"))
    manager_root = Path(binding["manager"]["root"])
    adapter = manager_root / binding["manager"]["adapter"]
    if not adapter.is_file():
        print(f"manager adapter not found: {adapter}", file=sys.stderr)
        return 2
    proc = subprocess.run(
        [sys.executable, str(adapter), "adapter", "prepare", "--task", TASK, "--structured"],
        cwd=manager_root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=180,
    )
    parsed = None
    text = (proc.stdout or "").strip()
    try:
        parsed = json.loads(text)
    except ValueError:
        start, end = text.find("{"), text.rfind("}")
        if start != -1 and end > start:
            try:
                parsed = json.loads(text[start : end + 1])
            except ValueError:
                parsed = None
    rules = (parsed or {}).get("active_rules") or []
    rule_ids = []
    for rule in rules:
        if isinstance(rule, dict):
            rule_ids.append(rule.get("rule_id", ""))
        elif isinstance(rule, str):
            rule_ids.append(rule)
    rule_ids = sorted(r for r in rule_ids if r)
    result = {
        "schema_version": "vibe-delivery-manager-route@1.0.0",
        "project_id": "vibe-delivery",
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "task": TASK,
        "adapter": str(adapter),
        "exit_code": proc.returncode,
        "decisions": (parsed or {}).get("decisions", []),
        "active_rule_ids": rule_ids,
        "status": "ok" if proc.returncode == 0 else "error",
        "raw_excerpt": (proc.stdout or proc.stderr or "")[:1200],
        "note": "read-only adapter prepare; traces/checkpoints stay in ignored .agent-manager/",
    }
    (ROOT / "reports" / "manager-route.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({k: result[k] for k in ("status", "exit_code", "task", "active_rule_ids")}, ensure_ascii=False, indent=2))
    return 0 if proc.returncode == 0 else proc.returncode


if __name__ == "__main__":
    raise SystemExit(main())

# -*- coding: utf-8 -*-
"""自查本项目是否符合 AI Agent Governance / AI Agent Manager 的契约。

只读：读取 registry、STATUS、账本、回滚清单，不写 Governance/Manager。
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def main() -> int:
    checks: list[dict] = []

    def check(cid: str, ok: bool, detail: str) -> None:
        checks.append({"id": cid, "status": "pass" if ok else "fail", "detail": detail})

    binding = load("config/binding.local.json")
    registry_path = Path(binding["governance"]["root"]) / binding["governance"]["registry"]
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    entry = next((p for p in registry.get("projects", []) if p.get("id") == "vibe-delivery"), None)
    check("X-001", entry is not None, "vibe-delivery 已在治理私有 registry 中")
    check(
        "X-002",
        bool(entry)
        and entry.get("risk_tier") == binding["project"]["risk_tier"]
        and entry.get("execution_scope") == binding["project"]["execution_scope"],
        f"registry 条目与 binding 一致：{entry}",
    )

    status = load("STATUS.json")
    try:
        import jsonschema

        schema = json.loads(
            (Path(binding["governance"]["root"]) / binding["governance"]["state_schema"]).read_text(encoding="utf-8")
        )
        jsonschema.validate(status, schema)
        check("X-003", True, "STATUS.json 通过 governed-project-state schema 校验")
    except ImportError:
        required = ["schema_version", "project_id", "stage", "status", "owner", "generated_at", "evidence", "next_action"]
        check("X-003", all(k in status for k in required), "STATUS.json 含最小必需字段（jsonschema 未安装）")
    except Exception as exc:  # noqa: BLE001
        check("X-003", False, f"schema 校验失败：{exc}")

    for name in ("README.md", "AGENTS.md", "CHECKLIST.md", "CHANGELOG.md", "SECURITY.md", "dashboard.html"):
        check(f"X-004-{name}", (ROOT / name).is_file(), f"{name} 存在")

    ledger = load("reports/audit/latest.json")
    check("X-005", status.get("run_id") == ledger.get("run_id"), "STATUS.run_id 与最新账本一致")
    missing_evidence = [p for p in status.get("evidence", []) if not (ROOT / p).exists()]
    check("X-006", not missing_evidence, f"证据路径可解析；缺失：{missing_evidence}")

    generated = datetime.fromisoformat(status["generated_at"].replace("Z", "+00:00"))
    age_hours = (datetime.now(timezone.utc) - generated).total_seconds() / 3600
    check("X-007", age_hours <= status["freshness_ttl_hours"], f"状态新鲜度 {age_hours:.1f}h ≤ {status['freshness_ttl_hours']}h")

    rb = load("rollback/ROLLBACK-MANIFEST.json")
    import hashlib

    zip_path = ROOT / "rollback" / rb["baseline"]
    digest = hashlib.sha256(zip_path.read_bytes()).hexdigest() if zip_path.is_file() else ""
    check("X-008", digest == rb["baseline_sha256"], "回滚包哈希与清单一致")

    startup = load("reports/evidence/startup-context.json")
    check("X-009", startup.get("status") == "ready", f"启动上下文 ready：{startup.get('run_id')}")
    route = load("reports/manager-route.json")
    check("X-010", route.get("status") == "ok", f"Manager 路由证据 ok：{route.get('task')}")

    failed = [c for c in checks if c["status"] == "fail"]
    result = {
        "schema_version": "vibe-delivery-governance-conformance@1.0.0",
        "project_id": "vibe-delivery",
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "status": "pass" if not failed else "fail",
        "checks": checks,
        "passed": len(checks) - len(failed),
        "failed": len(failed),
        "registry": str(registry_path),
        "ledger_run_id": ledger.get("run_id"),
    }
    (ROOT / "reports" / "governance-conformance.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({"status": result["status"], "passed": result["passed"], "failed": result["failed"]}, indent=2))
    for c in failed:
        print(f"  FAIL {c['id']}: {c['detail']}")
    return 0 if not failed else 2


if __name__ == "__main__":
    raise SystemExit(main())

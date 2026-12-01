# -*- coding: utf-8 -*-
"""检查/尝试为 main 启用 GitHub Ruleset（分支保护）。

默认 dry-run：只读取现状并写 reports/branch-protection.json。
--apply 才会真正创建 Ruleset；若账户计划不支持，记录原因而不是伪造成功。

用法：
  python scripts/branch_protection.py            # 检查
  python scripts/branch_protection.py --apply    # 创建（需要 Pro 或 public 仓库）
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECK_CONTEXT = "build / gates / tests"


def run(cmd: list[str], stdin: str | None = None) -> tuple[int, str]:
    proc = subprocess.run(cmd, input=stdin, capture_output=True, text=True, encoding="utf-8")
    return proc.returncode, (proc.stdout or proc.stderr).strip()


def repo_slug() -> str:
    code, out = run(["git", "remote", "get-url", "origin"])
    if code != 0:
        raise SystemExit("no origin remote; set one before running this script")
    url = out.strip().removesuffix(".git")
    if url.startswith("https://github.com/"):
        return url.removeprefix("https://github.com/")
    if url.startswith("git@github.com:"):
        return url.removeprefix("git@github.com:")
    raise SystemExit(f"unsupported remote url: {url}")


def ruleset_payload() -> dict:
    return {
        "name": "main-protection",
        "target": "branch",
        "enforcement": "active",
        "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
        "rules": [
            {"type": "deletion"},
            {"type": "non_fast_forward"},
            {
                "type": "pull_request",
                "parameters": {
                    "required_approving_review_count": 0,
                    "dismiss_stale_reviews_on_push": True,
                    "require_code_owner_review": False,
                    "require_last_push_approval": False,
                    "required_review_thread_resolution": False,
                },
            },
            {
                "type": "required_status_checks",
                "parameters": {
                    "strict_required_status_checks_policy": False,
                    "required_status_checks": [{"context": CHECK_CONTEXT}],
                },
            },
        ],
        "bypass_actors": [],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check or apply the main branch ruleset.")
    parser.add_argument("--apply", action="store_true", help="Actually create the ruleset")
    parser.add_argument("--repo", default=None, help="owner/repo (default: origin remote)")
    args = parser.parse_args(argv)

    slug = args.repo or repo_slug()
    payload = ruleset_payload()
    result: dict = {
        "schema_version": "vibe-delivery-branch-protection@1.0.0",
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "repo": slug,
        "target": "main",
        "check_context": CHECK_CONTEXT,
        "requested_rules": payload["rules"],
        "desired_payload": payload,
        "status": "unknown",
    }

    code, out = run(["gh", "api", f"repos/{slug}/rulesets"])
    if code != 0:
        result["status"] = "blocked"
        result["reason"] = out
        result["applied"] = False
        result["next_action"] = "升级 GitHub Pro 或改为 public 后重新运行 --apply"
    else:
        existing = json.loads(out or "[]")
        current = next((r for r in existing if r.get("name") == payload["name"]), None)
        if current:
            result["status"] = "active"
            result["ruleset_id"] = current.get("id")
            result["applied"] = False
            result["next_action"] = "已存在；如需变更规则，先在 GitHub 设置中编辑"
        elif not args.apply:
            result["status"] = "ready"
            result["applied"] = False
            result["next_action"] = "运行 python scripts/branch_protection.py --apply"
        else:
            code, out = run(
                ["gh", "api", "--method", "POST", f"repos/{slug}/rulesets", "--input", "-"],
                stdin=json.dumps(payload),
            )
            if code == 0:
                created = json.loads(out)
                result["status"] = "active"
                result["ruleset_id"] = created.get("id")
                result["applied"] = True
                result["next_action"] = "在 GitHub Settings → Rules 中确认，并用一次 PR 验证"
            else:
                result["status"] = "blocked"
                result["reason"] = out
                result["applied"] = False
                result["next_action"] = "升级 GitHub Pro 或改为 public 后重试"

    out_path = ROOT / "reports" / "branch-protection.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("repo", "target", "status", "applied")}, ensure_ascii=False, indent=2))
    if result.get("reason"):
        print(result["reason"])
    print(f"evidence: {out_path}")
    return 0 if result["status"] in ("active", "ready") else 2


if __name__ == "__main__":
    raise SystemExit(main())

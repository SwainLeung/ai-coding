# Change Policy — source map, self-review, approval, apply, verify

`src/vibe_delivery/change_policy.py` and `scripts/change_policy_check.py` implement a hash-bound state machine for code/workspace changes. It is self-contained in vibe-delivery and never imports from another repository.

## State machine

```text
local_map_missing
  → self_review_pending
  → approval_pending
  → approved_ready_to_apply
  → apply_blocked
  → verify_failed
  → verified
```

The stage is derived from artifact facts, not caller-declared claims.

## Required change manifest

```json
{
  "schema_version": "vibe-delivery-change-policy@1.0.0",
  "change_id": "CHG-...",
  "workspace": "vibe-delivery",
  "target": {"kind": "workspace", "id": "main", "reference": "workspace"},
  "source_map": {
    "source_path": "src/example.py", "source_hash": "...",
    "artifact_path": "dist/example.txt", "artifact_hash": "...",
    "target_id": "main"
  },
  "before_after": {
    "before_path": "...", "before_hash": "...",
    "after_path": "...", "after_hash": "...",
    "rollback": {"backup_path": "...", "restore_hash": "...", "strategy": "..."}
  },
  "self_review": {
    "status": "pass",
    "evidence": [
      {"gate": "tests", "path": "reports/.../tests.json", "status": "pass", "sha256": "..."}
    ],
    "bundle_hash": "..."
  },
  "approval": {
    "status": "approved", "approved": true,
    "approver": "owner", "approved_at": "...",
    "approved_source_hash": "...",
    "approved_artifact_hash": "...",
    "approved_review_bundle_hash": "...",
    "expires_at": "..."
  },
  "apply": {
    "status": "applied",
    "approved_source_hash": "...",
    "approved_artifact_hash": "...",
    "backup_path": "...",
    "readback_verified": true
  },
  "verify": {
    "status": "pass",
    "report_path": "...", "sha256": "...",
    "checks": {"tests_pass": true, "expected_output": true},
    "runtime_errors": 0,
    "compare_status": "improved"
  }
}
```

## Rules

1. Local source and generated artifact must be mapped with hashes before apply; no hand-editing a generated artifact as the source.
2. Before/after artifacts and rollback backup must exist and be hash-verified.
3. Self-review evidence must be hashed and bundled; approval binds source hash, artifact hash and review bundle hash. Changing any of them invalidates approval.
4. Apply requires matching approval hashes and a verified readback.
5. Post-apply verification must pass non-empty checks and have zero runtime errors; a regression blocks the change.
6. A write tool approval in `PluginHost` can also bind `args_sha256` / `approved_args_sha256` and an optional expiry. `--approve` without a matching hash is not enough when a hash is supplied; the ledger records the argument hash.

## CLI

```powershell
cd "D:\AI coding\vibe-delivery"
python scripts\change_policy_check.py --change path\to\CHANGE.json --root . --out reports\change-policy-check
```

Exit code `0` means the artifact chain is valid at `approved_ready_to_apply` or `verified`; non-zero means `blocked`.

Verification is adapter-based: web projects may use Playwright/HTTP checks, libraries/tests may use test/build/import checks. The policy requires evidence, not a specific tool.

# Agent Text Audit — Built-in vs Plugin Decision

## Decision

**Built-in core + CLI, not a local-cli plugin, for the first implementation.**

The agent-text inventory and ablation preregistration are governance capabilities of vibe-delivery itself. They must:

- run against this repository without installing a site plugin
- be usable against another repository via `--root <repo>`
- remain deterministic and read-only
- use no cross-repository imports or SaaS dependency

Therefore they live in:

```text
src/vibe_delivery/agent_text_audit.py
scripts/agent_text_audit.py
```

## Why not a plugin now

A local-cli plugin would be a reasonable **distribution wrapper** later if another repository needs to vendor the harness. But putting the first version in a plugin would:

- duplicate the core logic between repositories
- add manifest/signing/quality-gate overhead before the experiment is validated
- risk two audit implementations drifting apart

The reusable contract is the CLI invocation plus JSON schema; a later plugin can wrap the same CLI without changing the audit logic.

## Commands

```powershell
cd "D:\AI coding\vibe-delivery"
python scripts\agent_text_audit.py inventory --root . --out reports\agent-text-audit
python scripts\agent_text_audit.py preregister --root . --out reports\agent-text-audit
```

Other repositories can run the same script with `--root path\to\repository`.

## Boundary

- Inventory is heuristic; every statement is marked `review_required: true`.
- No document is deleted or rewritten by the tool.
- No gate/test/config is changed by the tool.
- Preregistration is frozen before the ablation runs; do not change the keep rule after seeing results.
- P0 is read-only. P1/P2 require separate approval after reviewing the inventory and preregistration.

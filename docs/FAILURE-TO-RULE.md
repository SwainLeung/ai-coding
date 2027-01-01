# Failure → Rule Proposals and Pattern Registry

A1/A2 are implemented as **proposal-only** tooling. They never edit `config/gates.json`, tests, lint/type config, skills or docs, and they never auto-approve a change.

## A1 — Failure → rule proposal

```powershell
cd "D:\AI coding\vibe-delivery"
python scripts\failure_to_rule.py propose `
  --input failures.json `
  --out reports\failure-rule-proposals `
  --registry reports\pattern-registry.json
```

Input is a list (or `{"failures": [...]}`) of records:

```json
{
  "id": "F-1",
  "change_id": "CHG-...",
  "gate": "G-TDD-01",
  "failure_class": "missing_red_test",
  "signal": "tests",
  "summary": "regression test missing before implementation",
  "evidence_ref": "reports/audit/.../ledger.json"
}
```

Rule:

- failures are grouped by explicit `pattern_signature` or `gate|failure_class|signal`
- one-offs do not become proposals
- repeated patterns (default count >=2) produce a deterministic proposal:
  - target suggestion: gate/test/lint/type/skill/docs
  - `requires_human_approval: true`
  - `auto_apply: false`
  - `status: proposal_only`
- a proposal is a suggestion only; a human must approve and implement it through the normal gate/test/change-policy process

## A2 — Pattern registry

```powershell
python scripts\failure_to_rule.py propose ... --registry reports\pattern-registry.json --write-registry
python scripts\failure_to_rule.py registry --registry reports\pattern-registry.json --markdown
```

Registry entries store:

- pattern signature
- count
- failure ids
- gates / failure classes / signals
- up to three compact examples
- status `observed` → `candidate` at threshold
- `requires_human_approval: true`, `auto_apply: false`

The registry is observational. It cannot adopt a rule; it only identifies candidate patterns.

## Boundary

- no automatic gate creation or modification
- no automatic test/lint/skill changes
- no transcript auto-ingestion (A6 deferred)
- no external connector dependency (A8 deferred)
- raw source content is not stored; records should reference evidence paths/hashes

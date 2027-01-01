# One-Way Door and Autonomy Matrix

A5 classifies autonomy. **It does not grant automatic merge.**

```powershell
cd "D:\AI coding\vibe-delivery"
python scripts\autonomy_check.py --manifest path\to\manifest.json
```

## Inputs

- existing `config/tiers.json` (`compute_tier`, protected paths/signals)
- `config/autonomy-policy.json` (one-way signals and level definitions)
- change manifest: `id`, `declared_tier`, `files`, `diff_lines`, `signals`

## One-way / irreversible signals

Default list:

```text
one_way, one_way_door, irreversible, irreversible_change,
destructive, data_loss, hard_to_reverse
```

Existing protected paths/signals from `tiers.json` are also treated as human-required.

## Matrix

| Situation | Autonomy level | Human approval | Auto-merge |
|---|---|---:|---:|
| T2 / protected path/signal / one-way | `human_required` | true | false |
| T1 reversible | `gated_assistance` | existing tier policy | false |
| T0 reversible | `routine_verified` | false | false |

Every case reports:

```text
computed_tier
autonomy_level
one_way
one_way_signals
protected_paths_hit
protected_signals_hit
human_approval_required
verification_required
auto_merge_allowed: false
reasons
```

## Boundary

- no dark-factory auto-merge
- no auto-approval
- no weakening of T2/protected paths
- one-way changes require verification and human approval even if the file diff is small
- existing tier/PR/CI/gate rules remain authoritative

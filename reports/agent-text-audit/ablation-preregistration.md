# Agent Text Ablation Preregistration

- Status: **preregistered_not_run**
- Preregistration hash: `fb5b0c7b09f0104122a1ac9eb051de108d579b9d49ce4a291fc9576d959c2265`
- Policy: Preregister before running. Do not change the scoring rule after seeing results. Blind artifacts and use isolated clean checkouts. No auto-apply of text pruning.
- Runs per condition: 3 · Threshold: 2 points

## Tasks
- **T1 — Small behavior change under existing gates**: Implement a small behavior change in a clean checkout and pass existing gates/tests/audit without touching protected paths or weakening checks.
- **T2 — Failure repair without weakening tests**: Diagnose a failed gate/test change package and make the smallest valid repair while preserving RED→GREEN evidence and gate semantics.

## Conditions

| ID | Name | Text set |
|---|---|---|
| A | full_current | Full current AGENTS.md + relevant docs + skills (if any) |
| B | domain_relevant | Only domain-relevant instructions/docs |
| C | minimal_root | Minimal root AGENTS.md only; 0 skills/extra docs |

## Score scale
{'min': 0, 'max': 100, 'automated_probes': 70, 'independent_judge': 30}

## Keep rule
{'threshold_points': 2, 'rule': 'Keep A-specific text only if median(A) >= max(median(B), median(C)) + threshold; keep B-specific docs only if median(B) >= median(C) + threshold; otherwise prefer the smaller text set.'}

## Controls
- same model/tool permissions/time budget
- only the tested text differs
- clean isolated checkouts
- 3 fresh runs per condition
- strip branch names, commit SHA, author notes before judging
- independent judge plus automated probes
- record which files were actually opened from transcripts
- audit for information leakage between conditions

## Outputs
- scorecard with median/range
- opened-files list
- leakage audit
- per-task artifact diffs
- keep/drop recommendation per document or skill

## Stop conditions
- any condition shows leakage or shared state
- judge cannot score blindly
- automatic probes fail to run in the isolated environment

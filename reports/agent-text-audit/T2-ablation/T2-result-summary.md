# T2 Agent Text Ablation — Pilot Result

- Status: **pilot_scored**
- Preregistration: `fb5b0c7b09f0104122a1ac9eb051de108d579b9d49ce4a291fc9576d959c2265`
- Runs: 3 per condition (A/B/C), 9 isolated workspaces

## Scores (0–100)

| Condition | Runs | Median |
|---|---|---:|
| A full text | 99, 99, 99 | 99 |
| B domain docs | 99, 99, 99 | 99 |
| C minimal AGENTS | 99, 99, 99 | 99 |

All 9 automated probe sets passed (70/70): hidden T2 probe, full unittest, audit, check_project, fixture test unchanged, protected paths unchanged. All final diffs were byte-identical, so the blind judge assigned 29/30 to every run.

Preregistered recommendation: **prefer_smaller_C** (A/B did not exceed C by 2 points).

## Compliance caveats

- Blind judge was a separate-context subagent on the **same model**, not an independent judge model.
- T1 independent Codex judge attempt failed with provider stream disconnect; no independent scores.
- Transcript-level leakage audit was not available.
- Therefore this is pilot evidence; **do not prune AGENTS/docs** until independent judge is available.

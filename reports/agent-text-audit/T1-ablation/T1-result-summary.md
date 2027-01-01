# T1 Agent Text Ablation — Pilot Result

- Status: **pilot_scored**
- Preregistration: `fb5b0c7b09f0104122a1ac9eb051de108d579b9d49ce4a291fc9576d959c2265`
- Runs: 3 per condition (A/B/C), 9 isolated workspaces

## Scores (0–100)

| Condition | Runs | Median |
|---|---|---:|
| A full text | 100, 99, 100 | 100 |
| B domain docs | 99, 100, 99 | 99 |
| C minimal AGENTS | 99, 99, 99 | 99 |

Automated probes (70/70) passed in every run: hidden probe, full unittest, audit, check_project, protected paths unchanged.

Preregistered rule (keep A only if A >= max(B,C)+2; else keep B if B >= C+2; else C): **prefer_smaller_C**. A-C median delta is 1 point, below the 2-point keep threshold.

## Compliance caveats

- Blind judge was a separate-context subagent on the **same model**, not an independent judge model.
- Transcript-level leakage audit was not available; isolation relied on workspace-path instructions and agent reports.
- Only T1 ran; T2 was not run.
- Therefore this is pilot evidence, **not a basis to globally delete AGENTS/docs**. No docs were pruned.
- Suggested next step: run T2 and/or use a genuinely independent judge model before final text pruning.

## Artifacts

- `final_scorecard.json` / `final_scorecard.md`
- `automated_scores.json`
- `judge_scores.json`
- `judge_mapping.json`
- `judge_bundle.json`

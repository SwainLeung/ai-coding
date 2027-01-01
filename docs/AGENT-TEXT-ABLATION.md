# Agent Text Ablation — Condition Materialization

P2 needs three isolated text conditions. The materializer creates fresh copies; it never changes the source checkout and does not run a model or judge.

```powershell
cd "D:\AI coding\vibe-delivery"

python scripts\agent_text_ablation.py prepare `
  --source "D:\AI coding\vibe-delivery" `
  --out "D:\ablation\T1\A" --condition A

python scripts\agent_text_ablation.py prepare `
  --source "D:\AI coding\vibe-delivery" `
  --out "D:\ablation\T1\B" --condition B

python scripts\agent_text_ablation.py prepare `
  --source "D:\AI coding\vibe-delivery" `
  --out "D:\ablation\T1\C" --condition C
```

Conditions:

- **A**: full copy of agent-facing text (AGENTS/README/docs/skills/rules as present)
- **B**: AGENTS.md plus selected domain docs (`docs/ARCHITECTURE.md`, `docs/GATE-POLICY.md`, `docs/METHOD-STACK.md`, `docs/CHANGE-POLICY.md` by default; override with `--domain-doc`); removes historical/extra docs and skills
- **C**: minimal AGENTS.md derived from `irreducible_judgment` lines only; removes all other root docs, docs/, skills/, .cursor/

Each copy writes `ablation-condition.json` outside the agent text with the removed/kept file list.

The source directory is compared by hash in tests and remains unchanged.

## Prepare the full 3×3 matrix

```powershell
python scripts\agent_text_ablation.py prepare-all `
  --source "D:\AI coding\vibe-delivery" `
  --out-base "D:\ablation\T1" --runs 3
```

This creates `A/run-1..3`, `B/run-1..3`, `C/run-1..3` and `ablations-workspaces.json` without touching the source.

## Aggregate blind scores

After the external runner and independent judge produce numeric scores in the preregistered 0–100 scale:

```json
{"T1":{"A":[82,84,83],"B":[80,81,80],"C":[78,79,78]}}
```

```powershell
python scripts\agent_text_ablation.py score `
  --prereg reports\agent-text-audit\ablation-preregistration.json `
  --scores scores.json `
  --out reports\agent-text-audit\scorecard
```

It validates exactly 3 runs per condition, computes median/range, applies the preregistered 2-point rule, and writes `ablation-scorecard.json/md`. It never invents scores and never edits agent text.

## What this does not do

- It does not run an Agent task.
- It does not score a run or choose a judge.
- It does not declare the ablation complete.

Run 3 fresh copies per condition (9 workspaces for T1), use the same model/tool/time budget, and score with automated probes + an independent judge according to `reports/agent-text-audit/ablation-preregistration.json`. Do not modify the preregistered keep rule after seeing results.

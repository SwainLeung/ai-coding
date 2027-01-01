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

## What this does not do

- It does not run an Agent task.
- It does not score a run or choose a judge.
- It does not declare the ablation complete.

Run 3 fresh copies per condition (9 workspaces for T1), use the same model/tool/time budget, and score with automated probes + an independent judge according to `reports/agent-text-audit/ablation-preregistration.json`. Do not modify the preregistered keep rule after seeing results.

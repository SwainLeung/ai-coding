# Agent Text Ablation Scorecard

- Status: **scored**
- Preregistration hash: `fb5b0c7b09f0104122a1ac9eb051de108d579b9d49ce4a291fc9576d959c2265`
- Threshold: 2 points · expected runs/condition: 3
- Policy: Scores must be entered manually from blind runs; this tool does not invent runs or decide edits automatically.

## T1 — recommendation: `prefer_smaller_C`
- Rule: keep A if A>=max(B,C)+2; else keep B if B>=C+2; else prefer C
- A: median=100.0 range=[99.0, 100.0] runs=3
- B: median=99.0 range=[99.0, 100.0] runs=3
- C: median=99.0 range=[99.0, 99.0] runs=3

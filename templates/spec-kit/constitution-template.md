# Project Constitution

Version: 1.0.0
Ratified: TODO-DATE
Last Amended: TODO-DATE

## Core Principles

### I. Safety Before Automation

Default to dry-run. Any external write (API, deployment, money, permissions) requires a separately reviewed executor and an explicit approval record.

### II. Single Source of Truth

Every artifact has one owner. Copies are references, never silent duplicates. Generated output is disposable; canonical inputs are reviewed.

### III. Specification Before Code

Non-trivial changes start with a specification: user stories, functional requirements, acceptance scenarios, then a plan and tasks. Code without a spec is a draft.

### IV. Evidence Over Assertion

Every behavior change carries RED→GREEN evidence with test hashes and a requirement→task→test trace. Self-reported completion is not evidence.

### V. Human Approval at Risk Boundaries

Money, permissions, migrations, and irreversible operations require explicit human approval. Automated agents may propose, not self-approve.

## Quality Gates

- Unit tests pass on the project's supported runtime.
- `scripts/sdd_check.py` passes for every `specs/<feature>/`.
- The project's own governance check (if any) passes.
- T2/high-risk changes additionally require oracle truth, mutation score ≥0.90, and a decision record.

## Governance

Amendments require a version bump, a rationale, and a review entry in the project changelog.

# Tasks: <Feature Name>

**Input**: [spec.md](spec.md) / [plan.md](plan.md)
**Status**: Draft

## Phase 1: Setup

- [ ] T001 Confirm constitution and `specs/<NNN-slug>/` exist.

## Phase 2: Test First (RED)

- [ ] T002 Add a failing test for FR-001.
- [ ] T003 Run the suite and record the RED output.

## Phase 3: Implementation (GREEN)

- [ ] T004 Implement FR-001/FR-002.
- [ ] T005 Re-run the suite and record GREEN with the same test hash.

## Phase 4: Governance

- [ ] T006 Update spec/plan/trace and TDD evidence.
- [ ] T007 Run `scripts/sdd_check.py` and the project governance check.

## Phase 5: Polish

- [ ] T008 Update changelog and open a PR.

## Dependencies

- T002 depends on T001.
- T004 depends on T003.
- T005 depends on T004.

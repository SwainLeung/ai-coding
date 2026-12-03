# Requirements Quality Checklist: <Feature Name>

**Purpose**: Reviewer-owned quality gate for `spec.md`; `[x]` means requirement quality was reviewed, not that code is complete.

## Completeness

- [ ] Every user story has an independent test.
- [ ] Every functional requirement is testable and unambiguous.
- [ ] Acceptance scenarios cover success, failure, and boundary cases.
- [ ] Edge cases are addressed.

## Clarity

- [ ] No `[NEEDS CLARIFICATION]` markers remain.
- [ ] Scope and non-goals are explicit.
- [ ] Success criteria are measurable.

## Consistency

- [ ] `plan.md` references the constitution and this spec.
- [ ] `tasks.md` maps to FR IDs and acceptance scenarios.
- [ ] Requirement IDs align with the project's governance package (if any).

## Risk

- [ ] No forbidden external write or unsafe default is introduced.
- [ ] Failure modes are explicit.
- [ ] Rollback path is documented.

# Implementation Plan: <Feature Name>

**Branch**: `<NNN-slug>` | **Date**: <DATE> | **Spec**: [spec.md](spec.md)

## Summary

<2–3 sentences: what changes and why>

## Technical Context

**Language/Version**: <e.g. Python 3.11+>
**Primary Dependencies**: <stdlib / packages>
**Storage**: <where data lives>
**Testing**: <command>
**Target Platform**: <local / CI>
**Project Type**: <CLI / service / library>
**Performance Goals**: <budget>
**Constraints**: <safety / no live write / compatibility>
**Scale/Scope**: <files / endpoints / users>

## Constitution Check

| Principle | Gate | Status |
|---|---|---|
| Safety Before Automation | <check> | PASS/FAIL |
| Single Source of Truth | <check> | PASS/FAIL |
| Specification Before Code | spec/plan/tasks exist | PASS |
| Evidence Over Assertion | RED→GREEN evidence planned | PASS |
| Human Approval at Risk Boundaries | <check> | PASS/FAIL |

## Project Structure

```text
specs/<NNN-slug>/
  spec.md
  plan.md
  tasks.md
  checklists/requirements.md
src/...
tests/...
```

## Phase 0: Research

- **Decision**: <choice> — **Rationale**: <why>.

## Phase 1: Design

- **Data model**: <changes or none>
- **Contract**: <inputs/outputs/errors>
- **Failure behavior**: <what happens on error>

## Complexity Tracking

<violations or "No violations">

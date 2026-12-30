---
name: tsqr-sprint-planning
description: Use when you plan or schedule TSQR sprints, or create, estimate or split TSQR issues.
---

# TSQR sprint planning

- One developer works in 2-week sprints with a capacity of **40 story points** per sprint. The measured speed in Sprints 9 and 10 was about 110 SP per sprint.
- No single issue may be larger than **5 SP**.
- Issue title prefixes: `[Story]`, `[Tech]`, `[Bug]`, `[Hotfix]`, `[Infra]`, `[Epic]`.
- Estimate in Fibonacci story points. Split every issue above 5 SP into sub-issues of 5 SP or less, named `{label} — {part} (Part of #{parent})`.
- Board statuses: Backlog → In progress → In review → Ready For QA → In QA → Done. The project board is GitHub project 4 of `lstbob`.
- Canonical issue definitions are in `tsqr-sdlc/issues/<repo>/`. Use `tsqr-sdlc/scripts/sprint` to schedule work. It is a dry run unless you add `--apply`.

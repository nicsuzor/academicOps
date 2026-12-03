---
status: "accepted"
date: 2026-12-03
decision-makers: ["framework-architect"]
---

# Audit Deletions as Well as Additions in Compliance Review

## Context and Problem Statement

Compliance review checked what a change added against the ask that authorised it, but not what it removed, so unrequested deletions passed. Low-risk bugfix and quick-fix paths also skipped independent review altogether. Concision passes stripped the public-law vocabulary (_ultra vires_, abdication, delegated authority) that carries the framework's authority rules, flattening instructions into bland prose. Furthermore, compliance review checked only the author's authority to edit a file rather than the _vires_ of what subordinate texts grant (recurring `#3672` in `#3846`), and the instruction-writing standard lacked an explicit single-route, halt-on-failure rule (`#3845`).

## Considered Options

- Review additions only, check author file-edit authority only, exempt low-risk changes, and treat all distinctive vocabulary as padding.
- Review the whole change against the ask, deletions included; test the _vires_ of every instruction the work writes or relies on (task acceptance criteria included); let the composed workflow size review rather than exempting classes of change; preserve authorial voice and public-law terms; require a single route per step in `craft`.
- Add mechanical hooks or linters to block unrequested deletions or fallback phrases in instruction text.

## Decision Outcome

Chosen option: the second, because a deletion the ask did not authorise breaches `do-one-thing` as surely as an unrequested addition, an _ultra vires_ instruction or conditional fallback breaches `fail-fast` and `halt-on-failure` regardless of the author's authority, and legal vocabulary carries meaning plainer words lose. Mechanical free-text blocking is excluded by `specs/enforcement/enforcement.md` and `judgment-non-delegable`.

Current state:

- The compliance review states the smallest remedy the ask needs before reading the work, then reads the whole change, deletions included; work that deletes what the ask did not touch is out of scope.
- Compliance review tests the _vires_ of every instruction the work writes or relies on, the task's own acceptance criteria included: any line purporting to authorise an axiom breach is `FAIL`, whatever authority the author had to make the change.
- No workflow exempts a class of change from review; the composed workflow sizes the review to the change's risk.
- The instruction-writing standard (`craft`) strips padding while keeping distinctive authorial voice and public-law vocabulary, and requires one route per step with halt-and-report on failure (no conditional alternate routes).

### Consequences

- Good, because unrequested removals and _ultra vires_ instructions or conditional fallbacks are caught in review without mechanical gates.
- Bad, because every change carries review cost, and reviewers must inspect the _vires_ of relied-upon instructions as well as the diff itself.

## History

- 2026-11-20: deletion audit added to the compliance review's first stage, low-risk review exemptions removed from the finish, code-task and quick-fix workflows, and authorial public-law voice protected in the writing standard (academicOps #3731). Effect not measured.
- 2026-11-28: review sizing moved to the composed workflow (academicOps #3779); the quick-fix workflow no longer exists. Effect not measured.
- 2026-12-03: _vires_ test added to compliance review (`wf-rbg`) and single-route/halt-on-failure standard added to `craft` (academicOps #3848, recurring #3672 in #3846, #3845). Effect not measured.

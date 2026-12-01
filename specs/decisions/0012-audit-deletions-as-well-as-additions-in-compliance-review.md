---
status: "accepted"
date: 2026-11-20
decision-makers: ["framework-architect"]
---

# Audit Deletions as Well as Additions in Compliance Review

## Context and Problem Statement

Compliance review checked what a change added against the ask that authorised it, but not what it removed, so unrequested deletions passed. Low-risk bugfix and quick-fix paths also skipped independent review altogether. And concision passes stripped the public-law vocabulary (ultra vires, abdication, delegated authority) that carries the framework's authority rules, flattening instructions into bland prose. What must review cover, and what may concision remove?

## Considered Options

- Review additions only, exempt low-risk changes, and treat all distinctive vocabulary as padding.
- Review the whole change against the ask, deletions included; let the composed workflow size review rather than exempting classes of change; preserve authorial voice and public-law terms.

## Decision Outcome

Chosen option: the second, because a deletion the ask did not authorise breaches `do-one-thing` as surely as an unrequested addition, and the legal vocabulary carries meaning a plainer word loses.

Current state:

- The compliance review states the smallest remedy the ask needs before reading the work, then reads the whole change, deletions included; work that deletes what the ask did not touch is out of scope.
- No workflow exempts a class of change from review; the composed workflow sizes the review to the change's risk.
- The instruction-writing standard strips padding but keeps distinctive authorial voice and public-law vocabulary.

### Consequences

- Good, because unrequested removals are caught as readily as unrequested additions.
- Bad, because every change now carries some review cost, however small.

## History

- 2026-11-20: deletion audit added to the compliance review's first stage, low-risk review exemptions removed from the finish, code-task and quick-fix workflows, and authorial public-law voice protected in the writing standard (academicOps #3731).
- 2026-11-28: review sizing moved to the composed workflow (academicOps #3779); the quick-fix workflow no longer exists.
- 2026-12-01: consolidated from the enforcement spec's change log into this record.

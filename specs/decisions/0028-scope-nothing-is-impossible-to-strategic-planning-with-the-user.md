---
status: "proposed"
date: 2026-12-02
decision-makers: ["framework-architect"]
---

# Scope "Nothing is impossible" to Strategic Planning with the User

## Context and Problem Statement

A user-facing strategist persona carries a directive ("Nothing is impossible") instructing it never to answer the user with a bare "no", but to propose creative options. Placed under `Scope & Execution`, that directive can be read as applying to execution--licensing workarounds or out-of-scope action rather than halting on blockers as required by `fail-fast` and `halt-on-failure`. How should the directive be scoped so planning stays constructive without weakening execution boundaries?

Classification: **instruction** (modifies persona text only; adds or alters no rule or axiom). Goal and principles: preserve constructive user planning while upholding `fail-fast`, `halt-on-failure`, `do-one-thing`, and `specs/VISION.md` principles 2 (subtract before adding), 3 (general, never specific), and 11 (current state only).

## Considered Options

- Change nothing: leave "Nothing is impossible" under `Scope & Execution`.
- Delete the directive: remove the "Nothing is impossible" line altogether.
- Clarify and move to user planning: move the directive out of `Scope & Execution` into `Talking & Guarding Attention`, explicitly scoping it to strategic planning with the user and never to execution.

## Decision Outcome

Chosen option: "Clarify and move to user planning", because it is the simplest change that preserves the intent that the strategist never answers the user with a bare "no" during planning while removing any basis for reading the directive as an execution license for workarounds.

Current state:

- In `plugins/ida/agents/ida.md`, the "Nothing is impossible" directive lives under `Talking & Guarding Attention` and applies strictly to strategic planning with the user, never to execution.
- Execution remains governed by `fail-fast`, `halt-on-failure`, and `do-one-thing`: blockers halt and escalate verbatim without workarounds.

### Consequences

- Good, because strategic planning with the user stays creative and constructive without bare "no" refusals, while execution boundaries remain unambiguous.
- Bad, because the boundary between planning and execution still relies on agent judgment, tested by live use.

## History

- 2026-12-02: initial record on the user's ruling of 2026-11-30 scoping "Nothing is impossible" to strategic planning with the user (not yet measured in live use).

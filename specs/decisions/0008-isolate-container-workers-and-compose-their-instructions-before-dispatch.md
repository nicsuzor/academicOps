---
status: "accepted"
date: 2026-11-24
decision-makers: ["framework-architect"]
---

# Isolate Container Workers and Compose Their Instructions Before Dispatch

## Context

Splitting background work across separate supervise, pull, and review sessions and giving workers direct knowledge-base access multiplied sessions, scattered task state, and exposed private credentials inside worker containers.

## Decision

Compose the workflow onto a single self-contained task body before dispatch and run container workers in isolation without knowledge-base or credential access ([polecat system](../polecat/polecat-system.md)):

- The composed workflow selects in-session vs. container execution; plugins hardcode no route.
- Container workers run on a throwaway clone with one baked, read-only plugin build, holding only allowlisted tokens (no PKB, trace-store, SSH agent, or client config access).
- Container workers create no tasks and mutate no task status, returning follow-up candidates in their final output for placement under [ADR-0025](0025-scope-tasks-to-one-session-and-route-task-creation.md).

Rejected: giving container workers live knowledge-base access to assemble workflows and mint tasks at runtime (violates `data-boundaries` and multiplies sessions).

## What would show it wrong

Container workers repeatedly stall on missing brief context that cannot be supplied before dispatch, or isolation leaks credentials or unplaced follow-up work.

## History

- 2026-11-24: Merged supervise into pull with pre-composed single-body briefs and container isolation (academicOps#3752).
- 2026-11-28: Moved route selection to composed workflows (academicOps#3779); aligned PKB-connected follow-up routing with [ADR-0025](0025-scope-tasks-to-one-session-and-route-task-creation.md) on 2026-12-02.

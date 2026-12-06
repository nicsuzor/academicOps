---
title: Writing specs
status: ready
---

# Writing specs

A spec states the design intent, shared contracts, and non-obvious invariants of one feature or subsystem in a single half-page document (~25–45 lines) that an agent or reviewer can read in one pass.

## What belongs in a spec

- **Intent and scope:** One short opening naming what the feature is for, who it serves, and its boundary.
- **Shared contracts:** External interfaces, payloads, protocols, and state transitions that cross a boundary (human/agent, client/server, plugin/runtime).
- **Non-obvious invariants and security boundaries:** Positive rules for authorization, idempotency, honest runtime delivery guarantees (never "zero loss" or "immediately" without a mechanism), and failure modes.
- **Open questions (drafts only):** Unsettled decisions; remove before marking `status: ready`, and never bake assumed answers into contracts.

## What stays out

- **Self-evident code and skill behavior:** Do not restate function signatures, file inventories, config tables, CLI flags, database schemas, or skill procedures already visible in source files.
- **Decision history and trade-offs:** Rejected options, debates, and rationale belong in [`specs/decisions/`](../decisions/INDEX.md).
- **Enforcement mechanics:** Gates, hooks, reminders, and review checks belong in [`specs/enforcement/enforcement.md`](../enforcement/enforcement.md).
- **Transient checklists and private data:** Migration plans belong in tasks/PRs; shipped specs contain no private domains, hostnames, personal names, or PKB IDs.

## Writing rules

- **One feature, one owner:** Never re-specify behavior owned by another spec.
- **People, not agents:** When framing user outcomes, the subject is always a human user, operator, or developer -- never an agent or internal component.
- **Observable criteria:** Any acceptance condition must be pass/fail from outside the system with concrete bounds where timing or limits matter.
- **Diagram only when it clarifies:** Add a Mermaid flowchart when a multi-actor flow is clearer visually than in prose; omit it for simple contracts.

---
status: "accepted"
date: 2026-12-02
decision-makers: ["user", "framework-architect"]
---

# Scope Tasks to One Session and Route Task Creation and Fact Filing Through the Custodian

## Context

Unbounded state-maintenance prompts, input guards worded as mandatory execution blockers, and follow-on child tasks parented under completed discovery/review tasks left single-session jobs stuck as `partial`. Separately, uncoordinated minting and filing created duplicate tasks and scattered durable facts across notes instead of updating one canonical note per subject.

## Decision

Tighten task-authoring, parenting, intake, and filing instructions at the lightest tier (`instructions`) without new hooks:

- **One-session bounded jobs:** Every task body, routine prompt, and subagent brief defines a single-session job with an achievable end, never ongoing state maintenance; input preconditions are worded as what to judge, and longer-term targets live on governing parents cut into session-sized tasks.
- **Same-session child rule:** A session-scoped task takes a child only when it cannot finish without that child in the same session; follow-on work goes under the governing parent linked to the result.
- **Custodian search-first and file-in-place boundary:** Intake searches open/closed tasks and targets before minting; PKB-connected agents route task creation through `pauli` (while universal skills name the custodian role / composed workflow and isolated containers return follow-up candidates in final output per [ADR-0008](0008-isolate-container-workers-and-compose-their-instructions-before-dispatch.md)). Agents offer only settled durable facts to the custodian, which files search-first into one note per subject and retires stale or conflicting content on sight.

Rejected: status quo (recurring `partial` holds and duplicate notes) and mechanical hooks blocking caller names or screening prompt phrasing (`judgment-non-delegable`).

## What would show it wrong

Observed sessions continue to author ongoing state-maintenance prompts, parent follow-on fixes under completed review tasks, bypass the custodian to mint duplicate tasks, or scatter settled facts across duplicate notes.

## History

- 2026-12-02: Proposed one-session scoping, same-session child rule, and custodian routing; absorbed search-first/file-in-place custodian discipline from former ADR-0009 (2026-11-16).
- 2026-12-06: Accepted after aligning isolated-worker follow-up reporting and custodian halt-on-unreachable rules.

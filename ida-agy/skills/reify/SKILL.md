---
name: reify
description: "Assemble workflows (`type: workflow`) into high-level ordered steps and bullet-point acceptance criteria for multi-step or structured in-session asks and placed task bodies (knowledge-base tasks or repository issues). Exclude single lookups or subject questions, specific directed actions, urgent in-session requests (except costly or irreversible runs, which are always composed), task placement, or expanding objectives."
---

# /reify -- Compose Dispatchable Workflow

The process for assembling modular workflows is designed to ensure safe and trustworthy agent execution. Failing to follow the approved workflow is an integrity violation that may have serious consequences for the user, even for routine tasks.

Follow the full composition procedure for every multi-step or structured ask, including in-session asks and placed tasks, unless an exception applies (execute directly).

These assembly rules apply to in-session asks and tracked tasks: select the fitting workflows and emit a concise list of high-level steps and bullet-point acceptance criteria. For in-session asks, follow or return them without writing to the task graph; for a tracked task, write the composed sections onto the task once it is placed.

**Exceptions**: No workflow is needed for:

- a direct question that involves absolutely no writes or edits and zero external communications beyond our private systems.
- A fully specified, straightforward request that the user worded as urgent for work supervised in-session. This exception does not apply to any more complex request, any prompt that involves some ambiguity, or any action that costs real money or cannot be undone. In these cases, composing the workflow _is_ the appropriate and expected procedure for achieving an urgent result.

## Composition Rules

- **Use the ask only to select workflows**: From a brief or a placed task, take what decides which workflows apply and where their stages start: the ask and its purpose (including any step, method, or check the user's own words ask for), the subject it concerns, who carries it out (this session or a dispatched worker), stages already complete with pointers to their committed artifacts, and the user's own approvals, exemptions, and limits quoted verbatim.
- **Workflows only, filtered by `type: workflow`**: List every workflow in the single configured workflow store, using a metadata filter strictly limited to `type: workflow` and paging until none are left (skipping cancelled ones and resolving `alias` where needed). Choose candidates from that full list rather than from a keyword search, so the same ask always chooses from the same set. Read matching candidate workflows in full before citing them.
- **Every step the workflows require, and only those**: Select the fewest workflows that cover the ask, each strictly where its own "When to include" applies to the ask and subject -- interactive workflows for in-session work, worker workflows for autonomous tasks. Include the orientation workflow first when its own "When to include" applies (agreed decisions or strategy govern the subject). Carry every step the selected workflows require for this ask; add none they do not. Review tasks promise only emitting their verdict (`PASS`, `REVISE`, or `FAIL`); the dispatcher routes any `REVISE` follow-on tasks.
- **Place stages where the workflows put them**: Order steps by each workflow's own triggers and preconditions. Stages the task already depends on, or records as done, are covered: leave them out and order only the remaining stages.
- **Mid-flight composition and upstream pointers**: When a task or ask targets a downstream stage or records unmet upstream stages, pair the parent backbone workflow with the leaf stage workflows so unmet upstream stages precede the requested stage up to the next unresolved fork (zero waiting tasks, post-fork placeholders, or retroactive closed stubs). Carry committed durable artifact pointers into `## Context` or `## Pointers`, adding to what is there.
- **High-level steps, zero micro-management**: Translate selected workflows into a short numbered list of high-level imperative steps (one concise line per step; name each workflow by its stored ID, and write a skill as `/name` when a selected workflow names it; never copy workflow prose).
- **Steps the executor can carry out**: Write steps and criteria the executor can perform and observe within its own session and privileges.
- **Uncovered work keeps one honest step**: Where no workflow is needed or none covers the ask or part of it, write that part as one step carrying the ask itself, marked as covered by no workflow, so a placed task still carries a step.
- **Honour the user's quoted words and open questions**: Carry a quoted user approval for a specific named action verbatim into `## Context` or the steps without adding an approval gate (covering that named action only). Carry a quoted user limit verbatim, and leave out or stop at any step it bars. If composition hits an unresolved question, write nothing incomplete and surface the question.
- **Compose once**: When a placed task already carries composed steps with `## Appendix: Sources`, keep them as already composed unless the task was reopened or its ask or acceptance changed since.

## Task Body Contract (Tracked Tasks)

Write these sections onto the placed task or issue:

- `## Acceptance`: keep the outcomes placement wrote intact, with any outcome a parent's acceptance requires, and add, as bullet points (`- ...`), the observable criteria the selected workflows require, bounded to executor deliverables.
- `## Instructions`: short numbered list of high-level steps from selected workflows (one concise line per step, no micro-management).
- `## Appendix: Sources`: one line listing only the workflows and skills that contributed a step, or stating that none was needed (`- Composed from: ...`).

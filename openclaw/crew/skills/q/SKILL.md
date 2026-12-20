---
name: q
description: Capture natural-language asks and situate them on the task graph as repo-scoped tasks under governing component or initiative parents, wire value-chain links on Strategic Value Carriers, and consolidate similar work. Use for strategic intake, task capture, and situating new asks. Exclude starting worker execution on queued tasks or expanding an objective into sub-objectives.
allowed-tools: [Skill, mcp__pkb__*, mcp__work__*, mcp__ops__*, mcp__home__*]
---

# /q -- Strategic Intake & Graph Placement

Situate natural-language asks on the task graph: parented, connected, and valued at intake. Answer in-turn questions and lookups directly without queueing tasks. Defer PKB schema, field, edge, and conversion mechanics to `pkb://guides/task-graph`, `pkb://guides/capture`, `pkb://workflows/*`, and `mem` server instructions.

## 1. Search and Consolidate

1. **Search existing graph**: Run intake and related-work search (`include_done: true`) with the verbatim ask and source identifiers before minting any task.
2. **Evaluate outcome**:
   - _Consolidate or resume_: Extend an open or in-progress task covering the topic or repository scope rather than creating a duplicate.
   - _Reopen or close_: Reopen a closed task only for the same deliverable (`queued` for directed work, or `ready` only when held at an external or explicit user-reserved boundary), replacing its `## Acceptance` so it carries one current acceptance list rather than leaving the old ticked list beside a new one. When the job has changed, mint a successor task under the governing parent (linked to the closed task) instead of reopening the old one. Mark tracking/work tasks `done` if the deliverable already shipped and the user is informed.
   - _Mint a new task_: Create one single-session task under its governing enduring component parent or multi-session initiative (creating/weighting a missing component parent first, or using the project's general infrastructure parent for minor tweaks). Attach follow-on work to the governing parent linked to the finding, never as a child of a session-sized task unless needed in the same session, and never mint a task that adds no concrete deliverable or decision.
   - _Status & groundwork_: Do groundwork first (PKB, live repo host, traces): set `queued` for ready agent work, `ready`/`inbox` for held/blocked items, and `review` (`assignee: "user"`) only after groundwork and a reasoned recommendation when an unapproved invariant boundary or explicit user-reserved hold remains.
3. **Workflow-directed delivery**: When channel reporting is required, add a dependent delivery task under the governing parent (`needs` on the repo task).
4. **Multi-stage chains & catch-up**: For multi-stage execution (`code-pr`, `human-decision`, `direct-mutation`), mint the chain via `polecat_dispatch_chain` on the `ops` portal so follow-up stages enroll in the SSE Role Reactor, and end the turn with zero polling loops. On subsequent turns or check-ins, catch up on settled outcomes via `pkb_feed` / `pkb feed` (`mcp__pkb__*`, advancing `since_seq` or filtering by `project` / `task_id`) and `pkb_list_tasks` / `list_tasks` (MCP portals prefix upstream tools with `pkb_*`; direct local mounts expose unprefixed names).

## 2. Multi-Repository Scoping

When an ask spans multiple repositories, create strictly one repo-scoped task per repo under the shared governing parent, sequenced via `needs`. Keep strategic valuation (`serves`) exclusively on the shared parent.

## 3. Authority, Risk, and Triage

- **Affordable loss**: Flag commitments whose prospective downside violates affordable loss as a priority ask for the user rather than admitting them.
- **User direction & relayed approvals**: User direction to perform, settle, or deliver work authorizes execution and route choices (`queued`) rather than held goals. When a caller relays explicit user approval quoting the user's words for a specific action, preserve the quote in `## Ask` and queue (`queued`) for that named action only. Keep competing options inside one scoping task or ADR until chosen, and model unknowns as `probe` blockers.
- **Headless intake (email, mobile capture)**: Read full message/thread bodies, attachments, and reachable links first (note unreachable boundaries plainly; never mint tasks to read a source). Discard `noise`; fold `reference`/FYI into existing notes/tasks; turn `opportunity` into a single `review` decision record with bold options and a `[Recommended]` rationale; queue `action`/commitments (`queued`) or prepared drafts. Leave uncertain captures untouched.

## 4. Task Body & Output

- **Title**: Concise verb-led imperative (e.g., `Implement X`).
- **Body**: Keep exact user words with message IDs in `## Ask`; restate terse asks faithfully without enlarging scope. Frame every task (and scheduled prompt) as one session's finishable job with its end stated, inspection guards worded as judgment criteria, durable/committed inputs only (never local `scratch`), and acceptance bounded to what the worker delivers before `done`.
- **Output**: Report each captured task's ID and title and the parent it sits under.

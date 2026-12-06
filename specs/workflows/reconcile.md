---
title: GH ↔ PKB Reconcile
type: spec
category: workflow
status: ready
tags: [spec, workflow, reconcile, github, pkb]
---

# GH ↔ PKB Reconcile

Architectural constraints for keeping the PKB task graph consistent with GitHub pull requests, releases, and worker outcomes. The operative procedure lives in [`wf-reconcile.md`](../../plugins/ida/skills/library/workflows/wf-reconcile.md) and is not restated here.

## Architectural constraints

- **One canonical owner**: `wf-reconcile` owns closure-loop reconciliation; other skills and workflows invoke it rather than duplicating reconciliation logic.
- **PKB MCP is the concurrency primitive**: authoritative state lives in PKB frontmatter, and every task mutation goes through PKB MCP.
- **No bespoke automation**: zero custom reconciliation scripts, libraries, cron entrypoints, or hooks. Agents reconcile directly using PKB MCP, `gh`, and native file tools.
- **Structured vs prose surfaces**: mechanical matching is permitted only on guaranteed-structured surfaces (frontmatter fields/URLs, GitHub API `closingIssuesReferences`); prose matching is always agent-read (`human-readability-first`).
- **Groundwork before user escalation**: nothing reaches the user without completed groundwork (settling unknowns from PKB, GitHub, and traces first, closing already-shipped deliverables, and queueing concrete next agent steps) and a reasoned recommendation on the record (`status: review`, `assignee: user` for the daily note's `## With you`). Reconcile never writes raw execution logs or mutation dumps to the daily note.
- **Failed-task ownership**: workers release `failed` without creating follow-up tasks; reconcile inspects failure evidence and decides next actions from the parent epic.

## Contexts and reverse-direction boundary

- **Forward reconcile contexts**: (1) a supervisor closing out dispatched tasks and PRs before reporting completion, and (2) scheduled or dispatched sweeps catching drift across non-terminal tasks and PRs.
- **Reverse direction belongs on the release path**: propagating PKB task completion back to external issue trackers runs on `/pull` and `/dump` at release time--never inside `wf-reconcile`--defaulting to comment-only (auto-closing issues only on framework-owned repositories when explicitly marked).

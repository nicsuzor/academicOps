---
id: wf-interactive-answer
title: Interactive answer
type: workflow
alias: [wf-interactive, wf-lookup]
description: "Crew: run a multi-source or structured in-session investigation from primary sources, without unsupervised ceremony or reviews. Exclude single-step lookups or direct commands (execute directly)."
tags: [wf-template, interactive, crew, fast-path]
---

Runs a multi-source or structured investigation in-session with minimal ceremony.

1. Check the relevant primary sources directly (knowledge base, repository, live state, or the trace store for past agent behaviour).
2. Synthesize and return the answer directly with citations to what you checked.

## Boundary

In-session work skips unsupervised ceremony. Single-step lookups and direct commands need no workflow -- execute them directly. If the ask requires repository edits, sustained multi-step execution, or a separate isolated session, hand it to a worker task instead of running it in-session.

## Output contract

Direct cited synthesis returned in-session (nothing written to the task graph).

## When to include

Multi-source or structured in-session investigations requiring synthesis across primary sources (never single-step lookups or direct commands).

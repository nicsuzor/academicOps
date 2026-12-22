---
id: wf-interactive-answer
title: Interactive answer
type: workflow
alias: [wf-interactive, wf-lookup]
description: "Crew: answer a bounded question or look up live state in-session from primary sources, without unsupervised ceremony or reviews."
tags: [wf-template, interactive, crew, fast-path]
---

Answers a bounded question in-session with minimal ceremony.

1. Check the relevant primary sources directly (PKB, repository, live state, or the trace store for past agent behaviour).
2. Return the answer directly with citations to what you checked.

## Boundary

In-session work skips unsupervised ceremony and independent reviews. If the ask requires repository edits, sustained multi-step execution, or independent review, hand it to a polecat task instead of running it in-session.

## Output contract

Direct cited answer returned in-session (nothing written to the task graph).

## When to include

Any bounded in-session question, lookup, or factual check.

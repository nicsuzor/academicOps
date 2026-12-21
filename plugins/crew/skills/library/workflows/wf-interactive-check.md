---
id: wf-interactive-check
title: Interactive check
type: template
alias: [wf-interactive-review]
description: "Crew: quick in-session check of a PR, warning, diff, or artifact against primary evidence, without multi-lens review ceremony."
tags: [wf-template, interactive, crew, check]
---

Gives a fast, grounded judgment on an artifact or warning in-session without multi-lens review theatre.

1. Inspect the artifact alongside the relevant live state or governing records.
2. Report what holds up, what does not, and any recommended next step, citing primary sources.

## Boundary

Do not run independent multi-lens reviews or make repository edits in-session. Any work that needs independent review, formal sign-off, or repository changes belongs in a polecat task.

## Output contract

Concise cited assessment returned in-session (nothing written to the task graph).

## When to include

In-session sanity checks, triage of a warning or PR, or quick artifact inspection where the user wants a direct read rather than a formal independent review.

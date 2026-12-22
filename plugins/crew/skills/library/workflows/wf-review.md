---
id: wf-review
title: Independent review
type: workflow
alias: [wf-dialectical-review, wf-rbg, wf-qa]
description: "Review: judge finished work against its commissioning ask, acceptance criteria, and applicable standards, returning PASS, REVISE, or FAIL with concrete evidence."
tags: [wf-template, workflow, review]
---

Single review procedure applied identically whether run via an in-session contextless subagent or in a separate isolated session; isolation mode is selected by the composer according to stakes.

## Brief

Provide a neutral brief carrying only:

- the commissioning ask and acceptance criteria;
- any applicable standards or rules;
- the artifact itself (branch and commit, diff, path, or rendered output).

Omit authoring scratchpads and parent conversation history.

## Procedure

1. Inspect the real artifact directly: the full diff including deletions for repository changes, and live rendered or executed output where user-facing or testable. Invoke the fitting review skill where applicable (`/qualitative-review` for user-facing quality and design intent; `/hearsay` for reasoning, attribution, and supplied rules).
2. Judge the artifact against the ask, acceptance criteria, and applicable standards, separating material defects from phrasing or layout preferences within reasonable authorial discretion.
3. Report each defect with concrete quoted evidence. Apply and commit unambiguous fixes in place (`fix(review): <description>`) only when running in a write-permitted isolated review session whose workflow explicitly authorizes editing; in-session review subagents are read-only and report findings without modifying the working tree.

## Output contract

Concrete cited observations and one verdict (`PASS`, `REVISE`, or `FAIL`), passed on verbatim to the destination the task specifies.

## When to include

Whenever a composed workflow calls for reviewing finished work (paired with either the in-session or isolated-session review mode according to stakes).

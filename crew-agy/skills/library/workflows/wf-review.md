---
id: wf-review
title: Independent review
type: workflow
alias: [wf-dialectical-review, wf-rbg]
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

1. Confirm exactly what is under review, then inspect the real artifact directly, as its reader or user meets it: the full diff including deletions for repository changes, and live rendered or executed output where user-facing or testable. Never judge from source or markup in place of the output, and never certify a view you did not inspect.
2. Judge the artifact against the ask, acceptance criteria, and applicable standards. For anything a person reads or uses, also judge whether it is genuinely good for that person and fulfils its design intent: identify who meets the work and in what context, apply any standard the user set, and otherwise judge against what is reasonable for that reader, medium, and purpose. Scale depth to stakes, from a brisk clarity check for internal working notes to full scrutiny of experience, hierarchy, tone, and cognitive ease for public or high-stakes work. Judge directly with quoted observations and plain reasons, never with scores, rubrics, checklists, or quotas. Separate material defects from phrasing or layout preferences within reasonable authorial discretion.
3. Report each defect with concrete quoted evidence. Apply and commit unambiguous fixes in place (`fix(review): <description>`) only when running in a write-permitted isolated review session whose workflow explicitly authorizes editing; in-session review subagents are read-only and report findings without modifying the working tree.

## Output contract

Concrete cited observations and one verdict, passed on verbatim to the destination the task specifies:

- `PASS`: meets the ask and is genuinely good for its user.
- `REVISE`: material defects in substance, experience, structure, tone, or presentation.
- `FAIL`: fails its purpose, overwhelms or misleads the user, or applies the wrong standard.

## When to include

Whenever a composed workflow calls for reviewing finished work (paired with either the in-session or isolated-session review mode according to stakes).

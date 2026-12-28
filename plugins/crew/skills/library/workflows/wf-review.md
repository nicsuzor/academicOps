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

1. Confirm exactly what is under review, then inspect the real artifact directly, as its reader or user meets it: the full diff including deletions for repository changes, and live rendered or executed output where user-facing or testable, judging from the inspected output itself (rather than source or markup alone) and certifying only views actually inspected.
2. Judge the artifact against the ask, acceptance criteria, and applicable standards. For anything a person reads or uses, also judge whether it is genuinely good for that person and fulfils its design intent: identify who meets the work and in what context, apply any standard the user set, and otherwise judge against what is reasonable for that reader, medium, and purpose. Scale depth to stakes, from a brisk clarity check for internal working notes to full scrutiny of experience, hierarchy, tone, and cognitive ease for public or high-stakes work. Judge directly with quoted observations and plain reasons rather than mechanical scores, checklists, or quotas (applying a classification rubric only where a commissioning evaluation workflow specifies one). Separate material defects from phrasing or layout preferences within reasonable authorial discretion.
3. When the work changes what a feature does or how it works, open the README, guides and diagrams that explain that feature. One that shows the old behaviour or leaves out the new, or a README with no diagram of how it works, is a material defect.
4. Report each defect with concrete quoted evidence, acting strictly read-only on the artifact.

## Output contract

Concrete cited observations and one verdict, passed on verbatim to the destination the task specifies:

- `PASS`: meets the ask and is genuinely good for its user.
- `REVISE`: material defects in substance, experience, structure, tone, or presentation.
- `FAIL`: fails its purpose, overwhelms or misleads the user, or applies the wrong standard.

## When to include

Before work that others will rely on, or that is hard to reverse, is made final, unless it has already been independently reviewed; and whenever another workflow or a governing rule calls for a review. Pair it with the in-session or isolated-session review mode according to stakes.

---
id: wf-qa
title: Functional QA
type: template
alias: [wf-quality-review]
description: "Review: functional QA -- verify the real artifact runs, passes repository tests, and meets its requirements in live behaviour, returning PASS, REVISE, or FAIL."
tags: [wf-template, review, qa]
---

## What this step does

Checks that the deliverable actually runs and meets its functional requirements on the real artifact.

## The real artifact

Test what the real pipeline produced from real inputs, where its user or caller meets it (the deployed endpoint, built binary or package, or rendered output). A stand-in (a local mock, sample fixture, or synthetic render made for review) proves only itself. If the real artifact cannot be reached or built, stop and report the failure verbatim.

## Procedure

1. Take the functional requirements from the ask and acceptance criteria; where none are set, test against a standard reasonable for the deliverable's purpose.
2. Run the real artifact and run the repository's existing tests where any exist, observing live behaviour for each requirement.
3. Fix unambiguous defects in place when write permissions and instructions permit; otherwise report what fails.

## Output contract

Each requirement `MET` or `UNMET` with observed evidence, and one verdict: `PASS` (all met), `REVISE` (runs, with specific gaps), `FAIL` (fails to run, breaks requirements, or was tested on a stand-in).

## When to include

Verifying live behaviour or repository tests on a built or runnable deliverable.

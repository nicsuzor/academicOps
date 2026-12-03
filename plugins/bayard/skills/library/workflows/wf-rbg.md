---
alias:
  - wf-rbg
  - wf-rule-check
  - wf-rbg-review
description: "Review: rule-compliance lens -- judge an artifact, change or decision against the axioms, user and project rules, scope of authority and data boundaries, returning PASS, REVISE or FAIL."
id: wf-rbg
tags:
  - wf-template
  - review
  - rules
  - compliance
title: Rule compliance review
type: template
---

## What this step does

An independent adjudicator tests the work against the law that governs it, without reading other reviews first.

## Procedure

1. Load the governing law in priority order: universal axioms, project rules, user rules; never rule from memory.
2. From the ask alone, before reading the work, state the smallest proportionate remedy (`do-one-thing`):
   - For any fix or rule, anchor that baseline on the abstract class raised as high as it goes without reaching unintended cases or sessions--fixing what should have prevented the fault rather than patching the instance (`categorical-imperative`; generalising across that class stays within `do-one-thing`).
   - Work that goes well beyond that baseline, or deletes what the ask did not touch, is out of scope.
3. Read the whole change, deletions included, and judge it: scope of authority, fail-fast, single source of truth, data boundaries on anything published (commits, titles, bodies). For instruction text, also its craft standard.
4. State each breach with the rule broken and a remedy cheaper than the harm it prevents. Anything else is a suggestion, and a suggestion asks for less, not more.
5. Where defects are clearly fixable without ambiguity, fix them in place if write permissions and instructions permit; otherwise suggest the exact fix alongside unresolved breaches.

## Output contract

One verdict with required changes and suggestions, each citing the rule and the place in the work.

## When to include

Reviewing any instruction, code change, design or decision for compliance.

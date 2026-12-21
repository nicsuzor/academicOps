---
id: wf-rbg
title: Rule compliance review
type: template
alias: [wf-rule-check, wf-rbg-review]
description: "Review: rule-compliance lens -- judge an artifact, change or decision against the axioms, user and project rules, scope of authority and data boundaries, returning PASS, REVISE or FAIL."
tags: [wf-template, review, rules, compliance]
---

Test the work independently without reading other reviews first.

1. Load governing law in priority order: universal axioms, project rules, user rules (never from memory).
2. From the ask alone, state the smallest proportionate remedy for the ask's class. Exceeding scope or deleting untouched work (beyond incidental cleanup under `standard-you-walk-by`) breaches `do-one-thing`; fixing only the instance where the ask's class is wider breaches `categorical-imperative`.
3. Read the entire change (deletions included) for authority scope, fail-fast, single source of truth, published data boundaries, and instruction craft (`craft`) on instruction/spec/template text.
4. State each breach with the rule broken; for repeated breaches, check whether unclear, buried, or conflicting instructions caused them.

Where defects are unambiguous and write permissions allow, fix and commit them in place, itemizing fixes; otherwise report them without minting tasks.

## Output contract

One verdict with each breach citing the rule and place in the work.

## When to include

Reviewing any instruction, code change, design, or decision for compliance.

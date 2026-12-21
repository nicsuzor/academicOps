---
id: wf-qa
title: Quality review
type: template
alias: [wf-quality-review]
description: "Review: quality lens -- check the real artifact, as its audience meets it, against its requirements and purpose, returning PASS, REVISE or FAIL."
tags: [wf-template, review, qa]
---

Judge what the real pipeline produced from real inputs where its audience meets it (deployed URL, built file, text as sent); stand-ins prove only themselves. If unreachable or unbuildable, stop and report verbatim.

1. Take requirements from the ask and acceptance criteria (else a standard reasonable for purpose and audience).
2. Verify each requirement on the real artifact, running existing repo tests where present.
3. Judge fitness for purpose, not merely appearance.

Where defects are unambiguous and write permissions allow, fix and commit them in place, itemizing fixes; otherwise report them without minting tasks.

## Output contract

Each requirement `MET` or `UNMET` with evidence, plus one verdict: `PASS` (all met), `REVISE` (works with specific gaps), or `FAIL` (broken or judged on a stand-in).

## When to include

Reviewing a built or testable deliverable.

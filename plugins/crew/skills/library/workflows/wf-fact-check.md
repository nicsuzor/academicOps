---
id: wf-fact-check
title: Fact check
type: template
description: "Review: check the factual, empirical and citation claims in a draft against their sources. Skip for pure judgement or style."
tags: [wf-template, qa]
---

Verify that citations resolve, numbers match their source, described behavior matches observations, and links resolve where stated.

## Output contract

Per claim: the claim, source, what it showed, and `PASS` or `FAIL` (contradicted or unverifiable counts as `FAIL`), plus checked/passed/failed counts. Where defects are unambiguous and write permissions allow, fix and commit them in place, itemizing fixes; otherwise report them without minting tasks. Keep working notes out of the artifact under review.

## When to include

Any artifact whose value rests on factual or citation claims.

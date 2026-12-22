---
id: wf-research
title: Research
type: workflow
alias: [wf-research-and-implement, wf-trace-decision, wf-channel-recover]
description: "Worker: find something out -- answer a question about a system, field or option set from primary evidence, with a recommendation where one is asked for."
tags: [wf-template, research]
---

1. State the question in the ask's own terms.
2. Look at what bears on it, and cite each finding to its source (path, command output, link, reference). For how or why an agent did something, or what was decided in a past conversation, the source is the trace store (`/phoenix`), never an agent's own account; cite session, trace and span ids.
3. Where options compete, compare them on what matters to the ask and recommend one with reasons.

## Output contract

The answer first, then only the evidence needed to check it, placed where the task names.

## When to include

Bounded factual, system, or literature questions and option comparisons (exclude empirical dataset pipelines and research workbooks).

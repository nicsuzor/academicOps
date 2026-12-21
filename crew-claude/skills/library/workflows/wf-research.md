---
description: "Worker: find something out -- answer a question about a system, field or option set from primary evidence, with a recommendation where one is asked for."
id: wf-research
alias: [wf-research-and-implement, wf-trace-decision, wf-channel-recover]
tags:
  - wf-template
  - research
title: Research
type: template
---

## What this step does

Answers a question from primary evidence: the code, data, docs, literature or outside sources the question turns on.

## Procedure

1. State the question in the ask's own terms.
2. Look at what bears on it, and cite each finding to its source (path, command output, link, reference). For how or why an agent did something, or what was decided in a past conversation, the source is the trace store (`/phoenix`), never an agent's own account; cite session, trace and span ids.
3. Where options compete, compare them on what matters to the ask and say which you recommend and why.

## Output contract

The answer first, then only the evidence needed to check it, placed where the task names.

## When to include

Bounded tasks whose job is to find something out and return answer-first curated evidence:

- **Include**: factual, system, or literature questions and option comparisons.
- **Exclude**: empirical dataset pipelines and research workbooks, where outputs expose pipeline logic, live indicators, and full data for researcher judgment rather than agent-curated conclusions.

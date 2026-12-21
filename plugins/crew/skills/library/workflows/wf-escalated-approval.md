---
id: wf-escalated-approval
title: Approval boundary
type: template
alias: [wf-approval]
description: "Worker: stop at a real approval boundary -- external audience, a merge no ruling covers, unbounded cost, an outside party's approval, or a hold the user reserved -- leaving the finished artifact on the record."
tags: [wf-template, approval]
---

## Procedure

1. Finish the artifact up to the boundary and place it in `## Output`.
2. Name the decision needed and recommend an answer in the report.
3. End `partial` with the decision in `reason`; mint no follow-up task.

## When to include

Only at an unapproved boundary listed above -- do not stop when the task or caller quotes explicit user approval for that specific named action (never wider or later ones). Never by task class (size, novelty, competing options), and never to hold a spec for approval before its build.

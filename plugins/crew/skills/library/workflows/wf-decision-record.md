---
id: wf-decision-record
title: Decision record
type: template
description: "Worker: any design or change to how a mechanism, policy or component behaves -- read its binding decision record before deciding and update it in place after."
tags: [wf-template, design, decision-record]
---

## Before deciding

1. Decide implementation and sequencing choices directly, recording reasons where work is tracked.
2. Read the subject's binding decision record (in repo or PKB; ask the delegator if none is named) and linked rules/constraints in full; otherwise read authoritative design sources and flag non-authoritative leads.
3. Compose compatible requirements and means into one coherent design before listing competing options for irreducible trade-offs only.
4. Quote the record's current position and prior attempts in proposals and review briefs, stating what evidence changed if repeating one.

## After deciding

5. Author or update records in MADR format (`# Title`, `## Context and Problem Statement`, `## Considered Options`, `## Decision Outcome`, optional `### Consequences`) as numbered kebab-case `NNNN-<slug>.md` without personal names, unless `.agents/rules/` specifies otherwise.
6. Rewrite changed decisions in place as current state, moving prior positions and triggering evidence to `## History`; update the decision index and affected specs in the same PR.

## Output contract

Updated decision record, index, and synchronized specs; report quotes the prior position and summarizes lines replaced, folded, or moved to history.

## When to include

Any design, spec, or behavior change to a mechanism, policy, or component, and any review of one.

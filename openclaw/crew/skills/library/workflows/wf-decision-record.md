---
description: "Worker: any design or change to how a mechanism, policy or component behaves -- read its decision record and carry it into the proposal and briefs before deciding; rewrite the record after, in the project's format."
id: wf-decision-record
tags:
  - wf-template
  - design
  - decision-record
title: Decision record
type: template
---

## What this step does

Makes a design decision start from what was already tried on its subject, and leaves the subject's single current-state record true afterwards. A subject is the mechanism, policy or component the decision changes, never the task.

## Before deciding

1. Decide implementation and sequencing choices (build order, branch stacking, wait order) directly, recording reasons where work is tracked rather than asking the user.
2. Find the subject's decision record in the repository or knowledge base (ask the delegator if no home is named), and read it in full together with its linked standing standards and constraints; where no record exists yet, read authoritative design sources, list findings, and mark non-authoritative leads.
3. Compose compatible requirements and available means into one coherent design before enumerating competing options, reserving separate options strictly for irreducible trade-offs.
4. Quote the record's current position and earlier attempts in the proposal and in every options or review brief; a proposal repeating an earlier attempt states what evidence changed since.

## After deciding

5. Author or update records in MADR format (`status`, `date`, `decision-makers`) using numbered kebab-case filenames (`NNNN-<slug>.md`) without personal names, unless repository rules specify another format or naming convention.
6. Rewrite changed decisions in place as current state (replacing and folding lines rather than appending), moving the prior position and the evidence that moved it to `## History`; update the decision index semantically in the same commit and synchronize any affected specifications whose contracts change in the same PR.

## Output contract

The decision record authored or rewritten in place with updated decision index (and affected specifications synchronized in the same PR); the report quotes the prior position and names lines replaced, folded, or moved to history, and proposals and briefs carry the current position and earlier attempts.

## When to include

Any design, specification, or change to how a mechanism, policy or component behaves, and any review of one.

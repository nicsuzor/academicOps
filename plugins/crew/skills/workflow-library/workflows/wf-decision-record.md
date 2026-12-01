---
description: "Worker: keep one subject's decision record true around a design decision -- read it and pass it on before deciding; rewrite it whole with the decision, its hypothesis, measure and review date after."
id: wf-decision-record
tags:
  - wf-template
  - design
  - decision-record
title: Decision record
type: template
---

## What this step does

Makes a design decision start from what was already tried on its subject, and leaves that subject's single current-state record true afterwards. A subject is the mechanism, policy or component the decision changes, never the task.

## Before deciding

1. Find the subject's decision record where the project's rules or workflows say records live; where they say nothing, it is a `## Decision record` section of the subject's spec.
2. Read it whole, and the immutable decision records it links to wherever they bear on the choice.
3. Where no record exists, search the knowledge store, specs, decision records and repository history for the subject, and list what you found in the proposal; step 5 then creates the record.
4. Carry the record's current position and every earlier attempt into the proposal, and into every brief to an agent asked for options or review.
5. A proposal that repeats something tried before states what evidence has changed since.

## After deciding

6. Rewrite the record whole, so a reader holding only it knows the current truth:
   - **Current position**: what holds now and why, in at most five lines.
   - **Tried**: one line per attempt -- date, change, measured effect, kept or removed, and a link to its immutable decision record; at most ten lines, the oldest folded into one summary line.
   - **Next review**: the hypothesis this decision tests, the one measure that tests it (cost and friction count alongside breaches), and the date to look again.
7. Replace lines rather than adding paragraphs, and fold a superseded line into its successor: git keeps every earlier version, so the record never becomes a log.
8. Cite evidence by date, commit or trace query.
9. At a review date, record the measured result (better, worse, unclear, or not measured) and rewrite the record again.

## Output contract

The subject's record rewritten in place; the proposal and any briefs carrying its current position and earlier attempts.

## When to include

Any design, specification, or change to how a mechanism, policy or component behaves, and any review of one.

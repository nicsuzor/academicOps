---
id: wf-decision-record
title: Decision record
type: workflow
description: "Worker: any design or change to how a mechanism, policy or component behaves -- read its decision record before deciding and rewrite it in place after."
tags: [wf-template, design, decision-record]
---

Starts a design decision from what was already decided and tried on its subject (keyed to the mechanism, policy or component), and leaves that subject's one record true afterwards.

1. Find the subject's decision record in the repository or knowledge base and read it in full with the standards it links. With no record, read the authoritative design sources. Where the repository that owns the subject has its own process for such a change, open it and follow it from its first step.
2. Make implementation and sequencing choices yourself. Combine compatible requirements into one design; offer separate options only for real trade-offs.
3. Quote the record's current position and earlier attempts in the proposal and in any brief; a proposal that repeats an earlier attempt says what evidence changed.
4. After deciding, rewrite the subject's decision record in place as the current decision (in an architectural decision record format, unless the repository sets another format), consolidating any overlapping or drifted decision records into concise current-state records rather than appending contradictory layers. Update the decision index and bring every spec the record governs into line in the same change.

## When to include

Any design, specification or change to how a mechanism, policy or component behaves, and any review of one.

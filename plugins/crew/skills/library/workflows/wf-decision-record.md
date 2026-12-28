---
id: wf-decision-record
title: Design decision
type: workflow
description: "Worker: a design choice between real alternatives, or a review of one -- start from what was already decided and tried on the subject, and leave its document true afterwards."
tags: [wf-template, design, decision-record]
---

Starts a design decision from what was already decided and tried on its subject, and leaves the document that covers that subject true afterwards.

1. Find what covers the subject in the repository or knowledge base (its spec, instruction or decision record) and read it in full with the standards it links. Where the repository that owns the subject has its own process for such a change, open it and follow it from its first step.
2. Make implementation and sequencing choices yourself. Combine compatible requirements into one design; offer separate options only for real trade-offs.
3. Quote the current position and earlier attempts in the proposal and in any brief; a proposal that repeats an earlier attempt says what evidence changed.
4. After deciding, update the document that covers the subject in place, and give the reasons in the commit message (or the task, where nothing is committed). Write or rewrite a decision record only when someone is likely to reopen the choice and will need the losing options or earlier attempts to do it well.

## When to include

A choice between real alternatives in how a mechanism, policy or component behaves, and any review of one.

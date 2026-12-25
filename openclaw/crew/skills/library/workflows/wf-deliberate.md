---
id: wf-deliberate
title: Deliberate on critical work
type: workflow
alias: [wf-critical]
description: "Planning: for critically important work, study the subject and what it serves, gather conflicting approaches, settle the strategy and then the detail, each reviewed and revised, and stop before implementation."
tags: [wf-template, design, strategy, critical]
---

1. **Study before solving.** Read everything about the subject and what it serves before considering any solution.
2. **Conflicting approaches.** Have fresh reviewers each argue for a different approach, including the scope baseline as one option.
3. **Strategy.** Reconcile those views into a plan at the highest level of abstraction, focused on strategic direction.
4. **Check strategic fit and review the strategy.** Check strategic fit (right question, knowledge-base truth, standing rules, delegated authority) during planning, then have the strategy independently reviewed and revise until it holds up.
5. **Detail.** Add detail to the reviewed strategy, then have the detailed plan independently reviewed and revise until it passes.
6. **Stop.** Implement nothing. File the reviewed plan and record the pending approval (per the delegated-authority rule, `exercise-authority`); create no waiting implementation task.

Assemble each review to suit what turns on the plan; this workflow does not say how the judgment is reached. Inside an Ida session, fresh reviewers are spawned through the coordinating twin (which checks each verdict on receipt) rather than directly by another subagent.

## Output contract

The reviewed strategy and detailed plan, filed with the pending approval recorded on it. Once approved, decomposed implementation tasks fold same-session, same-surface steps into checklists and pass one independent in-session review of the proposed task plan before creation (never as a tracked task itself; inside an Ida session, spawned through the coordinating twin).

## When to include

The user calls the work critical, or asks for it to be explored properly before any solution.

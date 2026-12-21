---
title: Framework and enforcement change
type: template
description: "Crew: carry a change to this repository or any agent-governing rule or mechanism from decision record through delivery/leakage check, pre-build alignment review, implementation, and full diff review."
tags: [framework, decision-record, enforcement, leakage]
---

# Framework and enforcement change

Carries one enforcement change to completion: any change to this repository, or to a rule, instruction, or mechanism governing framework agents on any surface. Repository merge rulings govern whether delivery uses a direct commit or pull request; every step leaves a durable mark on the PR (or task record).

## Risk sizing

A small, safe fix that changes no rule, axiom, or design decision (only restoring intended behaviour or clarifying existing wording) takes the short path: read `specs/VISION.md`, make the fix, and obtain one independent check confirming it is small, safe, and right. If it moves agent-facing text, also run Step 5. Every other change follows all steps below.

## Verdicts

- **PASS**: proceed to the next step.
- **REVISE**: fix findings and resubmit to a reviewer briefed with the prior verdict.
- **FAIL**: halt; build and merge nothing more and release `partial` with the verdict. Restart only from a record answering every reason the FAIL gave, reviewed by the original reviewer or one briefed with the FAIL.

A REVISE or FAIL stands until a reviewer briefed with it passes the revision; no later review or author clears it. Keep every verdict on the record.

## Before building

1. **Ground**: read `specs/VISION.md`, `plugins/crew/rules/`, and the subject's decision record. Name the goal and principles served; halt and report if they do not settle the change.
2. **Classify** by the heaviest applicable class:
   - _instruction or feature_: changes guidance or behaviour without changing a rule;
   - _rule_: adds, removes, or changes a rule or enforcement mechanism (including mandatory review gates);
   - _axiom_: adds, removes, or rewords a universal rule in `plugins/crew/rules/`.
3. **Decide in the record**: draft a MADR covering the problem class, goals/principles, options (always including "change nothing" and "clarify or cut existing text"), choice, costs, and falsification criteria. Open the PR with the record as its first commit.
4. **Rule or axiom**: apply `.agents/rules/enforcement-changes.md` inside the record (lightest kind first; cited class-wide failure pattern for anything heavier than instructions).
5. **Delivery and leakage**: for any change to agent-facing text or mechanisms, record:
   - _audience_: sessions the rule targets;
   - _delivery_: every path carrying the text into a session (startup files and imports, plugin builds/syncs, settings, hooks, templates, briefs), marked observed, read, or inferred;
   - _leakage_: every out-of-audience session reached and by what path, or "None";
   - _placement_: the location covering the audience with minimal leakage and why alternatives lose.
6. **Alignment review**: an independent reviewer judges ask scope, principle alignment, categorical generality, simplicity, non-duplication, classification, and delivery/leakage completeness. Post verdict on the PR; build nothing before PASS.

## Axiom changes

7. Universal rule changes additionally require: a cross-project failure pattern no clarified rule or workflow solves; general wording true across all projects; two independent reviewers who do not see each other's verdicts (one briefed to argue for leaving rules unchanged); and a PR holding only the record and rule text, stopping at `partial` until exact wording is approved by the user.

## Building and review

8. Build the smallest change chosen by the record, following the `craft` authoring standard for agent-facing text.
9. Update any affected delivery/enforcement documentation in the same PR.
10. **Full review**: an independent reviewer checks the final diff against the approved record, ask, principles, universal rules, `craft` standard, delivery/leakage check, and recorded steps.
11. **Merge**: nothing merges into any branch (including release branches) before the full review passes.

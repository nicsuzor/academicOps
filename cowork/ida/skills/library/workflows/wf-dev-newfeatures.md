---
id: wf-dev-newfeatures
title: Develop new features and reworks
type: workflow
description: "Crew: coordinate non-trivial feature builds and multi-view reworks on a model suited to the complexity of the work with parallel fan-out delegation -- inspect live state, run fresh-context plan review, align on a UI mockup before coding, and fan out disjoint implementation slices."
tags: [wf-template, workflow, universal, development, features]
---

Crew: build non-trivial features or multi-view reworks on a model suited to the complexity of the work with parallel fan-out delegation -- inspect live state, run fresh-context plan review, align on a UI mockup before coding, and fan out disjoint implementation slices.

## Coordination and fan-out

Run the lead session on a model suited to the complexity of the work and fan out independent read-only investigations, plan reviews, mockup generation, and disjoint implementation slices in parallel (picking a model suited to the complexity of each slice), while keeping synthesis, interface contracts, and final verification at the lead session.

## Stages

1. **Inspect live state and code.** Read the live system state, running UI or outputs, and current implementation directly before proposing changes; treat existing specs and docs as secondary to observed behaviour.
2. **Plan and independently review.** Draft a concrete implementation plan naming files, interfaces, verification checks, and edge cases. Send the plan to a fresh-context reviewer with no shared history, incorporate valid defects, and re-verify. If two review rounds fail to converge, stop and report the exact unresolved defect.
3. **Mock up UI changes before coding.** Whenever the work changes user-facing layout, navigation, or visual hierarchy, generate a visual mockup from the revised plan and confirm direction with the user before editing code. Skip for non-visual work.
4. **Implement via fan-out and verify.** Execute the approved plan, fanning out independent code or research slices across disjoint workers where parallel work speeds delivery cleanly. Verify live checks, tests, and builds against real outputs.

## Output contract

The verified change ready for delivery, observed check/test/build results, and any reserved decisions prepared with a clear recommendation.

## When to include

Non-trivial feature builds, multi-view UI reworks, or architectural changes that proceed straight through implementation. Exclude simple and uncontroversial work (covered by the generic execution backbone alone) and work the user labels critical or asks to explore properly before any solution.

---
description: "Planning: the stages of an academic output (paper, report, essay, talk, dataset) from question to finished draft. Used to decompose an initiative, not as one worker task."
id: wf-research-output
alias: [wf-research-project, wf-research-prove-readonly]
tags:
  - wf-template
  - composite
  - research
  - output
title: Research output
type: template
---

## What this step does

Orders the work toward an academic output so form and venue are chosen only once the evidence supports them. Each stage is a contract; the composing agent picks what fills it.

## Stages

1. **Direction**: the question or claim, the contribution sought, the discipline and the reader.
2. **Prior work**: the existing claims and open questions around it.
3. **Design**: the method or analytical frame, and any pilot it needs.
4. **External approvals** (only where one applies: ethics, data access, a collaborator's agreement): stages that depend on the approval wait until it is recorded; prepare the submission or request and carry on with non-dependent work.
5. **Evidence**: the data collection and analysis, or the conceptual development, to the design's standard. For empirical or computational work:
   - **Build and prove before collecting**: build the whole data path (storage, run config, collection, ingestion, transforms, analysis, report) and run it live on existing data plus a tiny live sample on the cheapest models, with no mocks or placeholders. Record the data-to-analysis contract (schemas, provenance keys, invariants, expected cost).
   - **Bounded-cost check**: if scaling collection crosses an unbounded-cost boundary (Exception 3 in `exercise-authority`) or a choice the user reserved (Exception 4), record the decision in the task body with scope, volume, expected cost and a recommendation (unassigned) for Ida to route, and carry on with non-gated work; otherwise proceed directly to collection.
   - **Collect**: small batch first, then scale in steps. Source datasets hold only intrinsic properties of the data and are immutable (never overwritten in place); duplicate primary ids stop the run.
   - Build the researcher's workbook stage by stage as each part is proven, and record each decision fork as a short MADR.
6. **Form and venue**: chosen from what the evidence supports.
7. **Draft**: the output in that form, saved where the task names.

Submitting, publishing or sending it to an external audience is a reserved action (Exception 1 in `exercise-authority`), not a stage here: prepare the package and write the decision record (unassigned) for Ida to route.

## Composition

Cut the chain into separate tasks only at a stage 4 approval, an unbounded-cost scaling boundary (Exception 3), or a choice the user reserved (Exception 4) -- each recorded as an unassigned decision for Ida to route while non-gated work continues. Return to an earlier stage when a later one changes what it rests on. Stages overlap and inform each other; workbook construction and drafting may run alongside prior work, design and evidence, with workbook updates leaving any existing draft untouched.

## When to include

An initiative producing an academic output.

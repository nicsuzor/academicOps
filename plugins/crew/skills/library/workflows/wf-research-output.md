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
4. **External approvals** (only where one applies: ethics, data access, a collaborator's agreement): the work stops at this point until the approval is recorded; later stages depend on it.
5. **Evidence**: the data collection and analysis, or the conceptual development, to the design's standard. For empirical or computational work:
   - **Build and prove before collecting**: build the whole data path (storage, run config, collection, ingestion, transforms, analysis, report) and run it live on existing data plus a tiny live sample on the cheapest models, with no mocks or placeholders. Record the data-to-analysis contract (schemas, provenance keys, invariants, expected cost).
   - **Sign-off**: once every part is live-proven, the user signs off the research design; collection waits on that sign-off.
   - **Collect**: small batch first, then scale in steps. Source datasets hold only intrinsic properties of the data and change only with the researcher's approval; duplicate primary ids stop the run.
   - Build the researcher's workbook stage by stage as each part is proven, and record each decision fork as a short MADR.
6. **Form and venue**: chosen from what the evidence supports.
7. **Draft**: the output in that form, saved where the task names.

Submitting, publishing or sending it to anyone outside is the author's act, not a stage here.

## Composition

Cut the chain into separate tasks only at a stage 4 approval, the stage 5 sign-off, or where the user has reserved a choice. Return to an earlier stage when a later one changes what it rests on. Stages overlap and inform each other; workbook construction and drafting may run alongside prior work, design and evidence, with workbook updates leaving any existing draft untouched.

## When to include

An initiative producing an academic output.

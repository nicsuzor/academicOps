---
id: wf-research-output
title: Research output
type: workflow
alias: [wf-research-project, wf-research-prove-readonly]
description: "Planning: the stages of an academic output (paper, report, essay, talk, dataset) from question to finished draft. Used to decompose an initiative, not as one worker task."
tags: [wf-template, composite, research, output]
---

Order work toward an academic output so form and venue follow evidence (each stage is a contract; the composer picks what fills it):

1. **Direction**: question/claim, contribution sought, discipline, and reader.
2. **Prior work**: existing claims and open questions.
3. **Design**: method or analytical frame, plus any pilot.
4. **External approvals** (ethics, data access, collaborator agreement, where applicable): stages that depend on one wait until it is recorded; prepare the request and carry on with non-dependent work.
5. **Evidence**: data collection and analysis, or conceptual development, to the design's standard. For empirical or computational work:
   - **Build and prove before collecting**: build the whole data path (storage, run config, collection, ingestion, transforms, analysis, report) and run it live on existing data plus a tiny live sample on the cheapest models, with no mocks or placeholders. Record the data-to-analysis contract (schemas, provenance keys, invariants, expected cost).
   - **Design sign-off**: once every part is live-proven, the research design is a choice reserved to the user (per the delegated-authority rule, `exercise-authority`): record it as a reserved action; collection waits on it.
   - **Bounded-cost check**: if scaling collection crosses an unbounded-reach/cost boundary or a choice reserved to the user (per the delegated-authority rule, `exercise-authority`), record it as a reserved action naming scope, volume and expected cost.
   - **Collect**: small batch first, then scale in steps. Source datasets hold only intrinsic properties of the data and are immutable (never overwritten in place); duplicate primary ids stop the run.
   - Build the researcher's workbook stage by stage as each part is proven, and record each decision fork as a short architectural decision record.
6. **Form and venue**: chosen from what the evidence supports.
7. **Draft**: output in that form, saved where the task names.

Submitting, publishing or sending it to an external audience is a reserved external-audience action (per the delegated-authority rule, `exercise-authority`), not a stage here: prepare the package and record it as a reserved action.

## Composition

Cut the chain into separate tasks only at a stage 4 approval, the design sign-off, an unbounded-cost scaling boundary, or another choice the user reserved, stopping task creation on the dependent branch at each unresolved gate (recording the reserved decision per the delegated-authority rule, `exercise-authority`, without pre-minting waiting or post-fork tasks), while non-gated work continues. Fold same-session, same-surface steps into one task's checklist, and obtain one independent in-session review of the decomposed task plan before creating tasks (never as a tracked task itself; inside an Ida session, spawned through the coordinating twin). Return to an earlier stage when a later one changes what it rests on. Stages overlap and inform each other; workbook construction and drafting may run alongside prior work, design and evidence, with workbook updates leaving any existing draft untouched.

## When to include

An initiative producing an academic output.

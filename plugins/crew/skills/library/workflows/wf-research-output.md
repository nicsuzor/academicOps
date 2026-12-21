---
id: wf-research-output
title: Research output
type: template
alias: [wf-research-project, wf-research-prove-readonly]
description: "Planning: the stages of an academic output (paper, report, essay, talk, dataset) from question to finished draft. Used to decompose an initiative, not as one worker task."
tags: [wf-template, composite, research, output]
---

Order work toward an academic output so form and venue follow evidence (each stage is a contract; the composer picks what fills it):

1. **Direction**: question/claim, contribution sought, discipline, and reader.
2. **Prior work**: existing claims and open questions.
3. **Design**: method or analytical frame, plus any pilot.
4. **External approvals** (ethics, data access, collaborator agreement, where applicable): stop until recorded; later stages depend on it.
5. **Evidence**: data collection and analysis, or conceptual development, to the design's standard. For empirical or computational work:
   - **Build and prove before collecting**: build the whole data path (storage, run config, collection, ingestion, transforms, analysis, report) and run it live on existing data plus a tiny live sample on the cheapest models, with no mocks or placeholders. Record the data-to-analysis contract (schemas, provenance keys, invariants, expected cost).
   - **Sign-off**: once every part is live-proven, the user signs off the research design; collection waits on that sign-off.
   - **Collect**: small batch first, then scale in steps. Source datasets hold only intrinsic properties of the data and change only with the researcher's approval; duplicate primary ids stop the run.
   - Build the researcher's workbook stage by stage as each part is proven, and record each decision fork as a short MADR.
6. **Form and venue**: chosen from what the evidence supports.
7. **Draft**: output in that form, saved where named (external submission/publishing stays the author's act).

Cut into separate tasks only at a stage 4 approval, the stage 5 sign-off, or a user-reserved choice. Return to an earlier stage when a later one changes what it rests on. Stages overlap and inform each other; workbook construction and drafting may run alongside prior work, design, and evidence, with workbook updates leaving any existing draft untouched.

## When to include

An initiative producing an academic output.

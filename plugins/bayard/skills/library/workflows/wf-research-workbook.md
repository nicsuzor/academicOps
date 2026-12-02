---
id: wf-research-workbook
alias:
  - wf-research-analysis-book
title: Research workbook
type: template
description: "Worker: build or extend the workbook at the start of a research book -- the academic's stage-by-stage methods beside collection logs, proofs and completeness and quality checks, plus exploratory analyses -- alongside the paper."
tags:
  - wf-template
  - research
  - workbook
---

## What this step does

Builds or extends the workbook at the start of a research book: what the academic uses, alongside the paper writing, to check that the work was done properly and to choose a direction. It is for the academic's eyes only and need not go into the paper.

## Obligations

- **Audience**: the researcher, checking and deciding. Write so they can verify each step and choose where to go next.
- **Order by pipeline stage**: one chapter (or page) per stage, in the order the work runs (for example sourcing, sampling, collection, ingestion, transformation, labelling or scoring, analysis). Each stage's methodology sits in its own chapter.
- **Each stage chapter holds, together**: the method as run (choices, parameters, config, the MADR for each fork); the collection or run logs and receipts; completeness checks (expected against received counts, coverage, missingness, drops and why); data-quality checks (validity, duplicates, distributions, provenance keys, test results); then the analyses that stage makes possible.
- **Evidence from the pipeline**: every number, table and figure reads computed outputs; check results render from the actual test runs, never restated by hand. A failed, skipped or missing check is shown as such.
- **Exploratory analyses**: examine the issues from more than one angle; for each, say what it shows and what it leaves open, and lay out the directions the evidence supports so the researcher can choose one.
- **Open items**: each chapter ends with what is unchecked or awaits the researcher's decision.
- **Placement**: a top-level part at the start of the book, marked as the workbook, for the academic. The rest of the book, including the paper, is unchanged by this step.

## Output

The rendered workbook at the task's named location, every chapter showing its checks passing or their failures.

## When to include

Empirical research projects, from the first build-and-proof pass for as long as the analysis is live.

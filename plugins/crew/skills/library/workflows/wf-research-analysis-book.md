---
id: wf-research-analysis-book
title: Research workbook
type: workflow
alias: [wf-keep-analysis-data]
description: "Worker: build or extend an empirical research project's stage-by-stage workbook as an analytical instrument -- live pipeline logic, data-quality checks, statistical indicators, and full inspectable data without agent interpretation."
tags: [wf-template, template, research, analysis, workbook]
---

Builds or extends the workbook at the start of a research book: an analytical instrument the researcher uses to examine each stage of the work and reach their own judgement. Keep updates scoped to the workbook itself, separate from any narrative of results or paper draft.

## Obligations

- **One chapter per pipeline stage**, in the order the work runs (sourcing, sampling, collection, ingestion, transformation, labelling or scoring, analysis). Each holds together: the method as run (query or code, parameters, config, the options and reason for each fork), run logs and receipts, completeness checks (expected against received, missingness, drops and their causes), data-quality checks, and the measures that stage supports.
- **Indicators, not interpretation**: present computed values with denominators, uncertainty and any declared threshold; limit prose to what each step does and how each measure is computed, leaving readings, takeaways, and interpretations of actual or possible results to the researcher.
- **Computed, never hand-typed**: every number, table, figure and check result renders from pipeline outputs and real test runs; failed, skipped or missing checks show as such. Duplicate primary ids fail the build.
- **Full data**: complete, inspectable tables with drill-down from aggregate to record, not curated highlights. Keep every existing check and measure visible when reorganising.
- **Exploratory views** from more than one angle, each with its method, without saying what it shows. Keep provisional groupings in derived layers separate from source datasets until the researcher adopts them.
- **Open items** close each chapter: what is unchecked, not computed, or a research-judgment fork left open, stated as fact.
- **Keep costly intermediate data**: when collection is slow, costly, rate-limited or hard to repeat, save the dataset in a queryable repository or knowledge-base location the task names (raw sources untouched) and record its path, format and scope.

## Output contract

The workbook chapters built or extended from live pipeline outputs and test runs, committed and pushed (or saved to the knowledge-base destination the task names).

## When to include

Empirical or computational research tasks building, extending or reorganising a pipeline workbook or exploratory views.

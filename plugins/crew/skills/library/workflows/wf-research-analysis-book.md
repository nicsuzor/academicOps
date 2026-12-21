---
description: "Worker: build or extend an empirical research project's stage-by-stage workbook as an analytical instrument -- live pipeline logic, data-quality checks, statistical indicators, and full inspectable data without agent interpretation."
id: wf-research-analysis-book
alias: [wf-keep-analysis-data]
tags: [wf-template, template, research, analysis, workbook]
title: Research workbook
type: template
---

## What this step does

Builds or extends the analytical-instrument workbook at the start of a research book (for the researcher, alongside and distinct from paper drafting) so a capable researcher can inspect each pipeline stage and reach their own judgment.

## Obligations

- **Audience and purpose**: write for a capable researcher using an analytical instrument, not a passive reader of a completed narrative.
- **Order by pipeline stage**: structure one chapter or page per stage in execution order (sourcing, sampling, collection, ingestion, transformation, labelling or scoring, analysis), keeping each stage's methodology in its own chapter.
- **Keep stage artifacts together**: in each stage chapter, present together:
  - executed logic and method as run (queries, code, parameters, config, and decision records for forks, traceable to source);
  - collection or run logs and receipts;
  - completeness checks (expected vs received counts, coverage, missingness, drops and technical causes);
  - data-quality checks (validity, duplicates, distributions, provenance keys, rendered test outputs);
  - the statistical measures and analyses that stage supports.
- **Indicators, not interpretation**:
  - report computed values with denominators, uncertainty, and declared thresholds that may flag a value without explaining, ranking, or interpreting it;
  - include zero agent verdicts, readings, takeaways, or conditional `if`/`else` logic pre-writing readings for possible results;
  - limit prose strictly to what a step does, how each measure is computed and what it means, and what is not yet checked or computed.
- **Computed from pipeline, never hand-typed**:
  - compute every number, status, table, figure, and test result live from pipeline outputs and actual test runs, showing failed, skipped, or missing checks explicitly;
  - fail hard on duplicate primary IDs across raw or staging tables rather than silently deduplicating or double-counting.
- **Full data and non-loss**:
  - render complete, inspectable tables (filterable where supported) with drill-down from aggregates to underlying records rather than curated highlights;
  - keep every existing check, log, and measure visible when reorganising or extending an existing workbook.
- **Exploratory views and source-dataset sanctity**:
  - offer views from multiple angles with their methods and statistical measures without saying what a view shows or which direction to take;
  - keep provisional exploratory groupings and categories strictly separate from source datasets, never joining them into source tables, schemas, or record exclusions without explicit researcher adoption.
- **Open items and placement**:
  - close each chapter with factual pipeline items still unchecked, uncomputed, or awaiting researcher decision, stated without advice;
  - place the workbook as a top-level part at the start of the book, leaving any paper draft unchanged.

## Keep costly intermediate data

When collection is slow, costly, rate-limited or hard to repeat, save the collected dataset in a queryable GitHub or PKB location the task names (raw sources untouched) and record its path, format and scope, so follow-up questions reuse it instead of collecting again.

## Output contract

Stage-by-stage workbook chapters built or extended at the start of the research book, populated from live pipeline outputs and test runs, with existing checks preserved, provisional groupings isolated from source datasets, and any paper draft untouched.

## When to include

Empirical or computational research tasks building, extending, or reorganising a pipeline workbook or exploratory views for researcher inspection.

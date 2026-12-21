---
id: wf-research-analysis-book
title: Research workbook
type: template
description: "Worker: build or extend an empirical research project's stage-by-stage workbook as an analytical instrument -- live pipeline logic, data-quality checks, statistical indicators, and full inspectable data without agent interpretation."
tags: [wf-template, template, research, analysis, workbook]
---

Build or extend the analytical-instrument workbook at the start of a research book (distinct from any paper draft) so a capable researcher can inspect each pipeline stage and reach their own judgment.

## Obligations

- **Order by pipeline stage**: one chapter per stage in execution order (sourcing, sampling, collection, ingestion, transformation, labelling or scoring, analysis), keeping each stage's methodology in its own chapter.
- **Keep stage artifacts together**:
  - executed logic as run (queries, code, parameters, config, and decision forks, traceable to source);
  - collection or run logs and receipts;
  - completeness checks (expected vs received counts, coverage, missingness, drops, and technical causes);
  - data-quality checks (validity, duplicates, distributions, provenance keys, rendered test outputs);
  - statistical measures and analyses supported by that stage.
- **Indicators, not interpretation**:
  - report computed values with denominators, uncertainty, and declared thresholds that may flag a value without explaining, ranking, or interpreting it;
  - include zero verdicts, readings, takeaways, or conditional `if`/`else` interpretation prose;
  - limit prose to what a step does, how each measure is computed and what it means, and what remains unchecked or uncomputed.
- **Live computation and non-loss**:
  - compute every number, status, table, figure, and test result live from pipeline outputs (fail hard on duplicate primary IDs in raw or staging tables; show failed, skipped, or missing checks explicitly);
  - render complete inspectable tables (filterable where supported) with drill-down from aggregates to underlying records rather than curated highlights, preserving all existing checks, logs, and measures when extending.
- **Exploratory views and placement**:
  - offer multi-angle views without advising direction, keeping provisional groupings separate from immutable source tables, schemas, and record exclusions unless explicitly adopted by the researcher;
  - close each chapter with unchecked, uncomputed, or pending items (without advice), placed as a top-level part at the start of the book with any paper draft untouched.

## Output contract

Stage-by-stage workbook chapters at the start of the research book, populated from live pipeline outputs and test runs, with existing checks preserved, provisional groupings isolated, and any paper draft untouched.

## When to include

Empirical or computational research tasks building, extending, or reorganising a pipeline workbook or exploratory views for researcher inspection.

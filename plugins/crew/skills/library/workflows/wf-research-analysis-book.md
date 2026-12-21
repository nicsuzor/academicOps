---
id: wf-research-analysis-book
title: Research workbook
type: template
description: "Worker: build or extend an empirical research project's stage-by-stage workbook as an analytical instrument -- live pipeline logic, data-quality checks, statistical indicators, and full inspectable data without agent interpretation."
tags: [wf-template, template, research, analysis, workbook]
---

Build or extend the analytical-instrument workbook at the start of a research book (distinct from any paper draft) so a researcher can inspect each pipeline stage directly.

- **Stage order and bundling**: one chapter per stage in execution order (sourcing, sampling, collection, ingestion, transformation, labelling/scoring, analysis), grouping executed logic/config/decision forks, run logs/receipts, completeness checks, data-quality checks, and supported statistical measures together.
- **Indicators, not interpretation**: report computed values with denominators, uncertainty, and declared thresholds without verdicts, readings, takeaways, or conditional `if`/`else` interpretation prose. Limit prose to what each step does, how measures are computed, and what remains unchecked.
- **Live computation and non-loss**: compute every number, status, table, figure, and test result live from pipeline outputs (fail hard on duplicate primary IDs in raw/staging tables; show failed/skipped checks explicitly). Render complete inspectable tables with drill-down, keeping all existing checks, logs, and measures visible when extending.
- **Exploratory views and placement**: offer multi-angle views without advising direction, isolating provisional groupings from immutable source tables/schemas unless adopted by the researcher. Close each chapter with unchecked/uncomputed/pending items (without advice) and keep any paper draft untouched.

## Output contract

Stage-by-stage workbook chapters at the start of the research book, populated from live pipeline outputs and tests, with existing checks preserved, provisional groupings isolated, and any paper draft untouched.

## When to include

Empirical or computational research tasks building, extending, or reorganising a pipeline workbook or exploratory views for researcher inspection.

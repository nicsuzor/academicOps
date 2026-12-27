---
title: Exploratory Analysis
type: note
category: instruction
permalink: analyst-chunk-exploratory-analysis
description: Pattern for building inspectable multi-angle exploratory views with live indicators and canonical paths.
---

# Exploratory Analysis

Exploratory analysis builds inspectable, multi-angle views of clean modelled data. For data quality issues (missing values, unexpected nulls, duplicate keys, join defects), isolate them with reusable investigation scripts in the project's analysis directory (default `analyses/` unless the project or composed workflow specifies otherwise).

## Multi-angle exploratory workflow

1. **Load modelled marts via canonical path and verify source parity**:
   ```python
   from pathlib import Path

   PROJECT_ROOT = Path(__file__).resolve().parent
   DB_PATH = (PROJECT_ROOT / "<transformation_layer>" / "data" / "<local_cache_db>").resolve()
   if not DB_PATH.is_file():
       raise FileNotFoundError(f"Canonical database not found at {DB_PATH}")
   # Open DB_PATH read-only with the project's database driver and load the target mart.
   ```
   Assert row-count, key, and ground-truth column parity against canonical sources before computing view indicators.
2. **Expose pipeline logic and live indicators**: Render executed code, queries, and parameters alongside live computed distributions and quality/statistical indicators (counts, denominators, missingness, uncertainty, and declared threshold flags without explaining, ranking, or interpreting values).
3. **Build multi-angle visualisations, models, and drill-down tables**: Present visualisations, models, and full inspectable tables from multiple angles with record-level drill-down from aggregates rather than curated highlights.
4. **Document steps and factual open items**: State only what each step computes, how each measure is computed and what it means, and factual open items (unchecked, uncomputed, or awaiting researcher decision). In interactive workflows, yield to the user on design forks; in headless workflows, proceed per the task contract.

## Discipline checklist

- Access data exclusively via modelled marts or staging models resolved by canonical absolute path; never query raw upstream sources or use cwd-relative strings.
- Verify canonical-source parity before rendering indicators, tables, or figures.
- Compute every number, status, table, and test output live from the pipeline, leaving takeaways, summaries of what a view shows, and direction rankings to the researcher.
- Place provisional exploratory groupings, taxonomies, and post-hoc categories in downstream analytical views only, promoting them into source datasets, schemas, or record exclusions only after explicit researcher adoption.
- Preserve existing checks, logs, and measures when extending or reorganising exploratory views.

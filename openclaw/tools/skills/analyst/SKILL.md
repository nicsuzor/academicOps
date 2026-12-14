---
name: analyst
description: Run academic research data analysis reproducibly -- research data immutability, canonical path resolution, source parity, layer separation, and statistical rigor. Use for empirical pipelines, modifying models/marts, data-quality testing, or analytical workbooks and documentation. Engine details in dbt, streamlit, and python-viz skills.
---

# Analyst

Core principles for reproducible empirical research pipelines. Pair with `dbt`, `streamlit`, or `python-viz` for engine-specific commands.

## Analytical-instrument workbooks

- **Inspectable instrument, never completed narrative**: Workbooks and analytical views let a capable researcher walk through collection, cleaning, and analysis in pipeline order and judge for themselves -- never present agent conclusions.
- **Expose pipeline state per stage**: Show logic as run (executed queries, code, parameters, config traceable to source), run logs/receipts, completeness and data-quality measures, and statistical measures.
- **Live computation only**: Compute every number, status, table, figure, and test output live (denominators, uncertainty, declared threshold flags without explaining, ranking, or interpreting; failed, skipped, or missing checks shown explicitly). Never write hand-typed numbers, manual status summaries, agent takeaways/verdicts, or conditional `if`/`else` prose pre-writing interpretations.
- **Strictly bounded prose**: State only what a step does, how each measure is computed and what it means, and factual open items (unchecked, uncomputed, or awaiting researcher decision).
- **Full data and preservation**: Show full inspectable data with record-level drill-down from aggregates rather than curated highlights, and preserve every existing check, log, and measure when extending or reorganising a workbook; keep substantive claims and narrative in the researcher's separate paper draft.

## Academic research floor

- **Data immutability**: Source datasets, ground-truth labels, and `records/` are immutable. Never alter or "fix" raw data to fit infrastructure; report gaps instead.
- **Source-dataset sanctity**: Source tables hold intrinsic properties only. Keep provisional exploratory categories, taxonomies, or post-hoc groupings out of source tables, schemas, and record exclusions unless explicitly adopted by the researcher.
- **Duplicate primary identifiers**: Halt and surface duplicate primary identifiers across raw and staging tables rather than silently deduplicating or double-counting.
- **Design integrity**: Research questions drive methods. Justify every model, variable, or exclusion by research design, not computational convenience.
- **Pilot before full scale**: Audit sample outputs across all conditions for face validity and edge cases before scaling execution.
- **Fail fast on quality**: Treat data quality anomalies as signals to investigate, not nuisances to smooth over.

## Canonical path resolution

Always resolve database, cache, and data connections from absolute project roots. Never use bare cwd-relative paths (`duckdb.connect("data/...")`).

```python
from pathlib import Path
import duckdb

PROJECT_ROOT = Path(__file__).resolve().parent
DB_PATH = (PROJECT_ROOT / "dbt" / "data" / "local_cache.duckdb").resolve()
if not DB_PATH.is_file():
    raise FileNotFoundError(f"Canonical database not found at {DB_PATH}")
conn = duckdb.connect(str(DB_PATH), read_only=True)
```

Keep `data/` completely separate from build output directories (`output/`, `_book/`, `_site/`).

### Troubleshooting "table does not exist"

1. Verify query used the absolute canonical path.
2. Check file size and timestamp (`ls -lh <canonical_path>`).
3. Scan for duplicate databases (`find . -name "*.duckdb"`) and remove them.
4. Verify the model was built into the target database (`dbt run --select <model>`).

## Source-derived parity

Before rendering indicators, tables, or figures from derived tables:

- Assert row counts and key parity between canonical sources (`records/*.yaml`, CSVs) and derived marts.
- Verify content equality on ground-truth columns. Halt on any divergence.

## Layer boundaries

| Layer | Allowed | Prohibited |
| - | - | - |
| **Transformation** (e.g. dbt) | Cleaning, joins, aggregations, business logic (`stg_*`, `int_*`, `fct_*`, `dim_*`). | Unversioned, ad-hoc execution. |
| **Presentation** (e.g. Streamlit, Quarto) | Reading pre-computed marts, exposing executed query/config provenance, rendering live indicators and test runs, widget/full-table filtering with record drill-down, rendering charts. | Inline aggregations (`SUM`), joins, `CASE WHEN` logic, metric calculations, hand-typed numbers or status summaries, curated highlight subsets hiding records, `if`/`else` conditional interpretation branches, agent takeaway narration. |

Never query unmodelled raw sources directly; promote staging models to marts for presentation.

## Testing and validation

- **Schema tests**: Column nullability, uniqueness, accepted values, and foreign keys.
- **Parity tests**: Assert derived tables match canonical source records verbatim with zero dropped keys.
- **Singular tests**: Multi-column assertions, date bounds, and domain logic.
- For LLM outputs: Test content-length minimums and section existence, not brittle error strings.

## Exploration and context discovery

- Read context first: `README.md`, `data/README.md`, and transformation models. See `references/context-discovery.md`.
- Explore clean patterns one step at a time; isolate data quality issues into reusable scripts in the project's analysis directory (default `analyses/`). See `instructions/exploratory-analysis.md`.
- Follow the documentation layout specified by the project and composed workflow (default in `instructions/research-documentation.md`).

## Statistical methodology

- **Pre-specify tests**: Align statistical tests to research questions before running models to prevent p-hacking.
- **Fix the unit of analysis**: When units are measured repeatedly or across crossed factors (runs, models, raters, criteria), do not treat each observation as independent. Fit on individual observations with random intercepts for each crossed factor and for the full combination, and report the link residual. See `references/unit-of-analysis.md` for the default specification and warning signs.
- **Anti-pattern -- "let me just aggregate first"**: Collapsing repeated measurements to a mean, mode, or proportion before fitting is a modelling decision, not data preparation. Before aggregating, state what variance is being discarded; flag any decomposition showing a warning sign in `references/unit-of-analysis.md`.
- **Verify assumptions**: Run `scripts/assumption_checks.py` (`comprehensive_assumption_check()` or components `check_normality`, `check_homogeneity_of_variance`, `check_linearity`, `detect_outliers`) and surface diagnostic statistics, denominators, threshold flags, and plots as neutral indicators without automated test-selection verdicts.
- **Complete statistical indicators**: Provide effect sizes, denominators, and uncertainty intervals in substantive units alongside test statistics and p-values; never bare p-values or agent verdicts.
- **Label exploratory passes**: Clearly distinguish confirmatory tests from exploratory subgroup analyses.
- **Halt on ambiguities**: Clarify unstated covariates, model parameters, or missing-data strategies before modelling (with the user in interactive workflows, or via task/handback escalation in headless workflows).

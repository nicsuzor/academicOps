---
name: dbt
description: dbt transformation layer for version-controlled, tested SQL models in staging, intermediate, and mart layers. Use when projects contain a dbt/ directory or require auditable metric and schema transformations.
---

# dbt -- Transformation Layer

Version-controlled transformation layer in staging, intermediate, and mart models.

## Usage Boundaries

- **Location**: Use when the repository contains a `dbt/` project directory (`models/`, `dbt_project.yml`).
- **Logic isolation**: Place all joins, metrics, aggregations, and `CASE` statements in tested dbt models (staging, intermediate, mart), keeping dashboards and presentation scripts display-only.
- **Canonical source parity**: When models derive from authoritative records (YAML, benchmark configs), author tests asserting exact parity against source records.
- **Canonical database paths**: Address local database files via project-root absolute paths, avoiding cwd-relative drift.

## Research Pipeline Integrity Layer

Define and run deterministic integrity tests across each output category.

### Output Categories and Required Property Tests

| Output category | Properties requiring tests | Testing mechanism | Example command |
| - | - | - | - |
| **Raw staging (`stg_*`)** | Primary key uniqueness, mandatory field non-nullability, source record count and key parity (zero dropped inputs). | dbt schema tests (`unique`, `not_null`), custom parity queries against raw sources. | `dbt test` |
| **Registries (`seeds/*`)** | Unique model/prompt identifier, non-null metadata, accepted categorical types, exact count parity against downstream marts (distinct registered entities == distinct mart entities). | dbt seed schema tests, singular cross-join parity tests. | `dbt test` |
| **Classification & scoring (`int_*`, `fct_*`)** | Complete input provenance (`record_id` foreign key to source traces, zero orphan predictions), mathematical score domain bounds (e.g. `score >= 0.0 and score <= 1.0`), valid classification categories, evaluation subset parameter fidelity. | `relationships` tests, range boundary tests, `accepted_values` tests. | `dbt test` |
| **Analytical marts (`fct_*`, `dim_*`)** | Non-empty result sets, dimensional/composite key uniqueness, category partition completeness (no missing slices), aggregate sum parity against unaggregated intermediate records. | dbt schema tests, singular reconciliation tests. | `dbt test` |
| **Presentation & exports (`data/export/*.parquet`, `manuscript/`)** | Logic isolation (reading exclusively from pre-computed marts with zero inline business logic or joins), Parquet export row count and schema parity. | Deterministic Python export script, manuscript compilation check. | `python <export_script>` |

### Deterministic Code Requirement

- Every check named in the integrity layer must execute as **deterministic code** (SQL constraints, singular SQL assertion queries returning 0 rows on pass, or deterministic Python assertions).
- **Deterministic validation only**: Evaluate data validity with exact SQL constraints, equality checks, and deterministic assertions rather than regex heuristics, keyword substring matching, or fuzzy string matching.
- **Researcher-authored gold standards**: Check qualitative outputs against researcher-authored gold standards using deterministic equality assertions, keeping language-model calls and LLM-as-a-judge scripts out of automated dbt integrity tests.

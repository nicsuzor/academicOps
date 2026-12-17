---
name: streamlit
description: Streamlit presentation layer for analyst dashboards. Use to display pre-computed research metrics and charts. Strictly display-only; no inline data transformations or joins.
---

# Streamlit -- Presentation Layer

Presentation dashboards for pre-computed research data.

## Boundaries

- **Display only**: Read mart models (`SELECT * FROM mart`), filter on existing columns, format values, and render visualizations.
- **No inline transformation**: Never execute aggregations (`GROUP BY`), table joins, or `CASE` business logic within dashboard scripts.

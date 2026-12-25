---
title: Research Project Documentation Structure
type: note
category: instruction
permalink: analyst-chunk-research-documentation
description: Required documentation hierarchy, prohibited ad-hoc files, and data/build separation.
---

# Research Project Documentation Structure

Adopt the project's documentation layout (using the default hierarchy below when none is established) so project context, methods, and evidence remain discoverable without ad-hoc document sprawl, overridden by whatever layout and destination the project and composed workflow specify.

## Directory hierarchy

```
project_root/
├── README.md               # Overview, research questions, quick start
├── METHODOLOGY.md          # Research design (see instructions/methodology-files.md)
├── methods/                # Technical implementation specs (instructions/methods-vs-methodology.md)
│   └── <method_name>.md
├── experiments/            # Exploratory analysis (instructions/experiment-logging.md)
│   └── YYYYMMDD-<description>/
├── data/                   # Local cache (gitignored, re-extractable)
│   └── README.md           # Provenance, schemas, refresh procedures, known caveats
├── <transformation_layer>/ # Versioned models (e.g., models/, schema.yml)
├── <presentation_layer>/   # Analytical workbooks, dashboards, researcher-authored manuscripts (e.g., manuscript/, dashboards/)
└── output/ or _book/       # Build artifacts only (gitignored, expendable)
```

Keep analytical workbooks distinct from researcher-authored manuscripts and dashboards within `<presentation_layer>/`:

- **Analytical workbooks**: Present stage-by-stage pipeline logic as run, run receipts, live completeness/quality/statistical indicators, full inspectable tables with record drill-down, and factual unchecked items. Zero agent narrative or takeaways; preserve all existing checks, logs, and measures on reorganisation.
- **Researcher-authored manuscripts and dashboards**: Keep substantive claims and paper narrative separate from workbook instrumentation, while dashboards respect presentation-layer boundaries.

Do not generate ad-hoc analysis reports, weekly summary markdowns, or temporary notes files. Place all durable context into the destination specified by the project and composed workflow (or the default structures above and code comments).

## Data directory separation (critical)

Never place data inside build output directories (`output/`, `_book/`, `_site/`, `dist/`). Build systems routinely purge output directories during rendering and will delete contained data.

- Keep raw and cached data strictly within `data/` or tracked by a data-versioning tool.
- Configure output directories explicitly in the project's build and transformation tool settings.

## Currency standard

Documentation reflects the actual current codebase. Never leave `TODO` or `TK` placeholders in committed research documentation. When code diverges from documentation, update documentation as directed by the composed workflow (for example, in the same commit).

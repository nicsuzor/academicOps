---
title: Experiment Logging Structure
type: note
category: instruction
permalink: analyst-chunk-experiment-logging
description: Organise, document, conclude, and retire exploratory experimental work in a research project.
---

# Experiment logging

Isolate exploratory work (testing approaches, validating measures, chasing anomalies) under the project's experiment directory (default `experiments/` unless the project and composed workflow specify another layout and destination) so future readers understand what was attempted, what measures and receipts were observed, and the technical disposition.

## Directory structure

Name each directory `experiments/YYYYMMDD-short-description/`:

```
experiments/YYYYMMDD-short-description/
├── README.md        # purpose, observed measures, disposition (required)
├── notebook.ipynb   # exploratory analysis
├── scripts/         # prototype scripts
├── data/            # isolated test inputs
└── outputs/         # intermediate charts and tables
```

## Experiment README template

Create at the start of each experiment and keep current:

```markdown
# Experiment: [short description]

**Date**: YYYY-MM-DD | **Status**: In progress | Completed | Abandoned | **Related issue**: [#]

## Purpose & Approach

[Question tested, hypotheses, and analytical techniques.]

## Observed Measures & Disposition

[Computed diagnostic indicators and run receipts traced to executed code/logs.
Mark disposition as integrated into <production path>, abandoned (<technical cause>),
or deferred -- without substantive research interpretation or takeaways.]
```

## Lifecycle and promotion

Conclude experiments by recording computed diagnostic indicators, run receipts, and technical disposition (without substantive research interpretation or takeaways):

- **Succeeded**: Promote durable code to the production homes specified by the project and composed workflow (by default `methods/`, transformation models, or presentation layer). Record the destination and run receipt in the experiment README and link from production docs.
- **Failed**: Document technical causes and observed failure indicators where the project and composed workflow specify to prevent repeated attempts.
- **Stale**: Move or archive unmaintained exploratory work per project and composed workflow conventions (default `experiments/_archive/`).

Keep production code tested and documented per `instructions/research-documentation.md`; retain only genuine prototypes and negative results in `experiments/`.

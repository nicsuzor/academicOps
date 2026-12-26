# tools

Domain research skills for academicOps covering empirical analysis, transformations, dashboards, plotting, document publishing, diagramming, argument mapping, peer review, telemetry querying, writing style, and project scaffolding.

## How it works

```mermaid
flowchart TD
    Caller(["User or Calling Agent"])
    Phoenix[("Arize Phoenix MCP")]
    PKB[("Knowledge-Base MCP Server")]
    Remote[("Google Drive (rclone) / Web")]
    Local["Local Toolchains and Raw Data"]

    subgraph S1["1. Session Start"]
        Harness["Claude Code / Antigravity"] -->|"Index skill descriptions (no hooks/MCP)"| Catalog["On-Demand Skill Catalog"]
    end

    subgraph S2["2. Voluntary Skill Load"]
        Catalog -.->|"Available on demand"| Agent["Agent Session"]
        Agent -.->|"Voluntary: load SKILL.md + refs"| Skill["Loaded Domain Skill"]
    end

    subgraph S3["3. Skill-Directed Calls"]
        Skill -.->|"phoenix: code-mode SQL/GraphQL"| Phoenix
        Skill -.->|"deep-research, new-project, diagram"| PKB
        Skill -.->|"deep-research rclone; peer-review docs"| Remote
        Skill -.->|"argdown, pkb-excalidraw, dbt, Python, pandoc"| Local
    end

    subgraph S4["4. Skill-Directed QA and Return"]
        Local -.->|"Instructed: visual, dbt, or parse QA"| Agent
    end

    Caller -->|"Deliver research or authoring ask"| Agent
    Agent -->|"Return verified artifact or findings"| Caller
```

Solid arrows (`-->`) mark mechanical harness indexing and turn handoff; dashed arrows (`-.->`) mark on-demand skill loading and instruction-directed external or local calls.

`tools` ships purely as on-demand skills with zero startup hooks or persistent session injection.

## What it provides

| Kind | Name | Purpose |
| - | - | - |
| Skill | `analyst` | Reproducible empirical research data pipelines and transformation/presentation separation. |
| Skill | `argument-map` | Builds reviewable plain Argdown maps, gap lists, and overview pages. |
| Skill | `craft` | Authoring standard and checklist for agent-facing instructions and workflow templates. |
| Skill | `dbt` | Version-controlled SQL transformations in staging, intermediate, and mart layers. |
| Skill | `deep-research` | Deep-research prompt authoring and structured capture with figure extraction. |
| Skill | `diagram` | Mermaid flowcharts/architecture diagrams and Excalidraw canvases with visual QA. |
| Skill | `madr` | Markdown Architectural Decision Records capturing context, options, and consequences. |
| Skill | `new-project` | End-to-end research project repository scaffolding with CI/CD and hygiene defaults. |
| Skill | `pdf` | Typeset academic and letter PDF rendering via Pandoc and WeasyPrint. |
| Skill | `peer-review` | Scheme-agnostic peer review for grant applications and academic manuscripts. |
| Skill | `phoenix` | Token-efficient Arize Phoenix SQL/GraphQL telemetry queries and session outlines. |
| Skill | `python-viz` | Statistical modelling and publication plotting (`matplotlib`, `seaborn`, `statsmodels`). |
| Skill | `streamlit` | Display-only metric and chart dashboard presentation layer. |
| Skill | `style` | Personal writing style guide extraction and iterative calibration from samples. |

## How it is configured

`tools` declares no hooks, no startup injection, and no `userConfig` fields, and carries no hardcoded defaults. Optional skill-level variables come from the host environment:

| Variable | Purpose |
| - | - |
| `ACA_DATA` | Base directory resolved by `pdf` when locating a default signature asset (`assets/signature.png` under `ACA_DATA`). |
| `PKB_REPO` | Optional `<owner>/<repo>` slug used by `argument-map`'s `skills/argument-map/scripts/render.py` when resolving a knowledge-base note ID via the GitHub CLI. |

## What it depends on

- **Optional domain toolchains (per skill invoked)**: Python analysis stack (`duckdb`, `pandas`, `scipy`, `matplotlib`, `seaborn`, `statsmodels`, `streamlit`, `pyyaml`), `dbt-core` adapters, `pandoc` + `weasyprint`, `@argdown/cli` + `pkb-excalidraw` (plus `gh` when resolving note IDs via `PKB_REPO`), `rclone`, and Phoenix MCP access when invoking `phoenix`.

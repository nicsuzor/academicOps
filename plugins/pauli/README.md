# bayard

Workflow composition and template management for academicOps: selects fitting workflow templates, returns ordered steps with required evidence, and maintains the universal template library.

## How it works

```mermaid
flowchart LR
    Trigger["Task ID or in-session ask"] --> Bayard["bayard agent"]
    Bayard -->|"Local .agents/templates/ first"| Resolve{"PKB connected?"}
    Resolve -->|"Yes: Project > PKB > Universal"| Select["Select fitting templates"]
    Resolve -->|"No: BAYARD_WORKFLOWS_DIR or workflows/"| Select
    Select -->|"Tracked task (/reify)"| WriteTask["Write ordered steps + evidence onto task"]
    Select -->|"In-session ask"| ReturnSteps["Return ordered steps + evidence (no graph write)"]
    Maint["Library maintenance (/library)"] --> Ops["list / view / new / edit / retire / seed"]
```

## What it provides

| Kind | Name | Purpose |
| - | - | - |
| Agent | `bayard` | Selects fitting workflow templates and returns ordered steps with evidence requirements, adding no unrequested steps or reviews. |
| Skill | `reify` | Composes and binds workflow templates onto tracked tasks or in-session briefs. |
| Skill | `library` | Lists, views, creates, edits, retires, and seeds universal workflow templates (`workflows/`). |

## How it is configured

- **`BAYARD_WORKFLOWS_DIR`** (environment variable, both clients): optional directory of workflow templates used when no PKB is connected. If unset, `bayard` uses the plugin's own `workflows/`. Nothing else is configured.

## What it depends on

- **PKB (`services` MCP)**: Used when connected to resolve Project and PKB `type: template` nodes, write reified tasks, and seed missing universal templates. Works without a PKB using local `.agents/templates/*.md`, then `BAYARD_WORKFLOWS_DIR` or `workflows/`.

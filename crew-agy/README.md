# crew

Core framework plugin providing the agent roster, universal axioms, workflow orchestration and review skills, PKB prompt grounding, and OpenTelemetry session tracing. Ida herself, and the claim check on every message, live in the [`ida`](../ida) plugin (Claude Code).

## How it works

```mermaid
flowchart TD
    SS["SessionStart"] --> META["Format session metadata, check OTel config, isolate env credentials, inject CORE.md and workspace .agents/CORE.md"]
    UPS["UserPromptSubmit / PreInvocation"] --> TR1["Start turn trace"]
    TR1 --> CHK{"Real top-level ida user prompt?"}
    CHK -- "Yes" --> PKB["Query PKB_MCP_URL and inject search results"]
    CHK -- "No" --> SKIP["Inject nothing"]
    PTU["PreToolUse"] --> TR2["Record tool start"]
    PST["PostToolUse"] --> TR3["Export tool span and surface telemetry errors"]
    STP["Stop"] --> TR4["Flush turn LLM/CHAIN spans and diagnostics"]
```

## What it provides

| Kind | Name | Purpose |
| - | - | - |
| Agent | `ida` | Antigravity only: user-facing coordinator. On Claude Code, Ida ships in the `ida` plugin. |
| Agent | `james` | Lead executor coordinating in-session work and dialectical reviews. |
| Agent | `pauli` | Knowledge base custodian, task creator, and strategy/rule reviewer. |
| Agent | `marsha` | Qualitative quality and excellence reviewer. |
| Agent | `bayard` | Workflow organiser selecting and composing workflow templates. |
| Agent | `worker` | Claude Code launcher for bounded jobs via headless `agy`, including edits inside one directory. |
| Agent | `headless-bare` | Antigravity headless worker profile, confined to its working directory and temporary directories. |
| Skill | `argdown-toulmin` | Single Chained Toulmin Argdown grammar for maps and handbacks. |
| Skill | `argument-audit` | Formal argument stress-test and gap audit in Chained Toulmin Argdown. |
| Skill | `argument-extraction` | Argument extraction and reconstruction in Chained Toulmin Argdown. |
| Rule | `rules/*.md` | Always-loaded universal rules passed directly to clients (and synced to `~/.claude/rules/` by `build/install.py`). |
| Skill | `axioms` | On-demand universal reference axioms (load via `crew:axioms`). |
| Skill | `decompose` | Expands an objective into an abstract sub-objective graph. |
| Skill | `dispatch` | Launches isolated worker containers on queued tasks. |
| Skill | `dump` | Session exit and handover protocol. |
| Skill | `library` | Workflow template management across PKB, user, and universal tiers. |
| Skill | `premise-check` | Hearsay rule for inter-agent messages: what a message carries to pass the check made as it is sent, and sending back what does not hold up. |
| Skill | `pull` | Claims a PKB task, executes to completion, and hands over via `dump`. |
| Skill | `q` | Captures natural-language asks onto the PKB task graph. |
| Skill | `reify` | Binds a task or in-session ask to its executor and composed workflow. |
| Skill | `remember` | Captures and consolidates durable knowledge in the PKB. |
| Skill | `strategic-review` | Multi-agent dialectical review coordinator across specialist lenses. |
| Skill | `strategize` | Graph-wide strategic reasoning and hypothesis structuring. |
| Skill | `verify` | Qualitative verification across live rendered outputs. |
| Hooks | `SessionStart`, `UserPromptSubmit`/`PreInvocation`, `PreToolUse`, `PostToolUse`, `PostToolUseFailure`, `SubagentStart`, `Stop`, `SubagentStop`, `StopFailure`, `PermissionRequest`, `PermissionDenied`, `Notification`, `PreCompact`, `PostCompact`, `SessionEnd` | Session initialization, PKB grounding, and OpenTelemetry span tracing. |
| Policy | `auto-mode` | Claude Code `autoMode` allow, soft-deny, and hard-deny classifier rules. |

## How it is configured

No endpoints, credentials, or operational paths have defaults in the shipped plugin; all values come from environment variables supplied by the host or session launcher.

| Variable | Purpose |
| - | - |
| `PKB_MCP_URL` | Required at `SessionStart` for startup metadata and `UserPromptSubmit` PKB grounding. |
| `PKB_MCP_TOOL_PREFIX` | Optional MCP tool-name prefix for PKB search calls. |
| `CF_ACCESS_CLIENT_ID`, `CF_ACCESS_CLIENT_SECRET` | Cloudflare Access service-token headers for PKB and OTLP HTTP endpoints. |
| `OTEL_EXPORTER_OTLP_ENDPOINT`, `OTEL_EXPORTER_OTLP_TRACES_ENDPOINT`, `BETA_TRACING_ENDPOINT`, `GENAI_ENGINE_TRACE_ENDPOINT` | OpenTelemetry / OTLP trace collector endpoint. |
| `OTEL_EXPORTER_OTLP_PROTOCOL`, `OTEL_EXPORTER_OTLP_TRACES_PROTOCOL`, `GENAI_ENGINE_TRACE_PROTOCOL` | OTLP transport protocol (`http/protobuf` or `grpc`). |
| `OTEL_SERVICE_NAME`, `PHOENIX_PROJECT_NAME` | Service and Phoenix project identifiers stamped onto exported spans. |
| `AOPS_TELEMETRY_FAILURE_MODE` | Controls unconfigured/failed telemetry handling (`block` refuses; otherwise warns). |
| `AOPS_TRACER_STATE_DIR`, `TRACER_STATE_DIR`, `AOPS_TRACER_DIR` | Override directory for per-session tracer state JSON files. |
| `AOPS_HOOK_LOG_PATH` | Optional JSONL path logging dispatched hook invocations. |
| `AOPS_SESSION_POINTER_DIR` | Override directory for per-session pointer delivery markers. |
| `AOPS_SESSION_ID`, `AOPS_AGENT_NAME`, `AOPS_SURFACE`, `AOPS_TASK_ID`, `AOPS_SESSIONS` | Session, agent role, surface, task, and session-config directory overrides. |
| `AOPS_GIT_CONFIG_GLOBAL`, `CLAUDE_ENV_FILE` | Shell environment file and git config path isolated into `CLAUDE_ENV_FILE` at `SessionStart`. |
| `AOPS_IMAGE_PLUGINS_VERSION`, `AOPS_IMAGE_STALE`, `AOPS_IMAGE_STALENESS_WARNING` | Baked container plugin version and staleness banner overrides. |
| `ANTIGRAVITY_APP_DATA_DIR` | Override Antigravity app-data directory for Gemini token extraction. |

## What it depends on

- **Python >= 3.11 and `uv`**: Executes all hook scripts.
- **PKB MCP server (`pkb`)**: Required at runtime for `SessionStart` metadata validation, prompt grounding, and PKB task/note skills (`q`, `pull`, `remember`, `decompose`).
- **OpenTelemetry collector / Arize Phoenix**: Receives exported session, tool, and LLM spans when configured.
- **Optional `ida-telegram` plugin**: Provides Telegram channel and Mini App integration on supported clients.

# ida

Core framework plugin providing the agent roster, universal axioms, workflow orchestration and review skills, hearsay verification gate, PKB prompt grounding, and OpenTelemetry session tracing.

## How it works

```mermaid
flowchart TD
    SS["SessionStart"] --> META["Format session metadata, check OTel config, isolate env credentials, inject CORE.md and workspace .agents/CORE.md"]
    UPS["UserPromptSubmit / PreInvocation"] --> TR1["Start turn trace"]
    TR1 --> PTR["Emit one-time premise-check pointer on agy"]
    PTR --> CHK{"User prompt or peer report?"}
    CHK -- "Real top-level ida user prompt" --> PKB["Query PKB_MCP_URL and inject search results"]
    CHK -- "Incoming peer / subagent / task report" --> ARM["Arm recipient hearsay gate and inject hearsay notice"]
    PTU["PreToolUse"] --> TR2["Record tool start"]
    TR2 --> GATE{"Hearsay gate armed for gated tool?"}
    GATE -- "Yes (HEARSAY_MODE=block)" --> DENY["Refuse dispatch/reply until verdict recorded"]
    GATE -- "No / HEARSAY_MODE=off" --> ALLOW["Proceed and record subagent dispatch"]
    PST["PostToolUse / PostToolBatch"] --> TR3["Export tool span, arm gate on handbacks/results, surface telemetry errors"]
    SUB["SubagentStart"] --> HON["Inject honesty format reminder and pending gate notice"]
    STP["Stop"] --> TR4["Flush turn LLM/CHAIN spans and diagnostics"]
    STP --> SGATE{"Hearsay gate armed?"}
    SGATE -- "Yes (HEARSAY_MODE=block)" --> BLK["Block stop until verdict recorded"]
    SGATE -- "No" --> DONE["Allow turn stop"]
```

## What it provides

| Kind | Name | Purpose |
| - | - | - |
| Agent | `ida` | Strategic user-facing coordinator directing subagents and reporting to the user. |
| Agent | `james` | Lead executor coordinating in-session work and dialectical reviews. |
| Agent | `pauli` | Knowledge base custodian, task creator, and strategy/rule reviewer. |
| Agent | `marsha` | Qualitative quality and excellence reviewer. |
| Agent | `bayard` | Workflow organiser selecting and composing workflow templates. |
| Agent | `worker` | Claude Code launcher for bounded read-only subtasks via headless `agy`. |
| Agent | `headless-bare` | Antigravity read-only headless worker profile. |
| Skill | `argdown-toulmin` | Single Chained Toulmin Argdown grammar for maps and handbacks. |
| Skill | `argument-audit` | Formal argument stress-test and gap audit in Chained Toulmin Argdown. |
| Skill | `argument-extraction` | Argument extraction and reconstruction in Chained Toulmin Argdown. |
| Skill | `axioms` | Universal inviolable axioms compiled into client rule channels. |
| Skill | `craft` | Authoring standard and quality checklist for agent instructions and workflows. |
| Skill | `decompose` | Expands an objective into an abstract sub-objective graph. |
| Skill | `dispatch` | Launches isolated worker containers on queued tasks. |
| Skill | `dump` | Session exit and handover protocol. |
| Skill | `learn` | Root-cause diagnosis of framework faults from Phoenix traces or CI runs. |
| Skill | `library` | Workflow template management across PKB, user, and universal tiers. |
| Skill | `premise-check` | Hearsay rule and closed-record judicial review for inter-agent messages. |
| Skill | `pull` | Claims a PKB task, executes to completion, and hands over via `dump`. |
| Skill | `q` | Captures natural-language asks onto the PKB task graph. |
| Skill | `reify` | Binds a task or in-session ask to its executor and composed workflow. |
| Skill | `remember` | Captures and consolidates durable knowledge in the PKB. |
| Skill | `strategic-review` | Multi-agent dialectical review coordinator across specialist lenses. |
| Skill | `strategize` | Graph-wide strategic reasoning and hypothesis structuring. |
| Skill | `verify` | Qualitative verification across live rendered outputs. |
| Hooks | `SessionStart`, `UserPromptSubmit`/`PreInvocation`, `PreToolUse`, `PostToolUse`, `PostToolUseFailure`, `PostToolBatch`, `SubagentStart`, `Stop`, `SubagentStop`, `StopFailure`, `PermissionRequest`, `PermissionDenied`, `Notification`, `PreCompact`, `PostCompact`, `SessionEnd` | Session initialization, PKB grounding, hearsay arm/gate lifecycle, and OpenTelemetry span tracing. |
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
| `HEARSAY_MODE` | Controls hearsay gate behavior (`block` default, `warn`, or `off`). |
| `AOPS_HEARSAY_DIR` | Override directory for hearsay gate state and judged text files. |
| `AOPS_SESSION_POINTER_DIR` | Override directory for per-session pointer delivery markers. |
| `HEARSAY_OVERRIDE`, `AOP_FORCE`, `AOP_OVERRIDE` | Emergency override flags permitting gated actions while counting override spans. |
| `AOPS_SESSION_ID`, `AOPS_AGENT_NAME`, `AOPS_SURFACE`, `AOPS_TASK_ID`, `AOPS_SESSIONS` | Session, agent role, surface, task, and session-config directory overrides. |
| `AOPS_GIT_CONFIG_GLOBAL`, `CLAUDE_ENV_FILE` | Shell environment file and git config path isolated into `CLAUDE_ENV_FILE` at `SessionStart`. |
| `AOPS_IMAGE_PLUGINS_VERSION`, `AOPS_IMAGE_STALE`, `AOPS_IMAGE_STALENESS_WARNING` | Baked container plugin version and staleness banner overrides. |
| `ANTIGRAVITY_APP_DATA_DIR` | Override Antigravity app-data directory for Gemini token extraction. |

## What it depends on

- **Python >= 3.11 and `uv`**: Executes all hook dispatchers and verdict recording scripts.
- **PKB / `services` MCP server**: Required at runtime for `SessionStart` metadata validation, prompt grounding, and PKB task/note skills (`q`, `pull`, `remember`, `decompose`).
- **OpenTelemetry collector / Arize Phoenix**: Receives exported session, tool, LLM, and hearsay verdict spans when configured.
- **Optional `ida-telegram` plugin**: Provides Telegram channel and Mini App integration on supported clients.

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

## Hook Requirements (v1.18.0 vs Option A)

"Option A" refers to the proposed consolidated 3-plugin state on `refactor/slim` (ADR-0032, `specs/decisions/0032-consolidate-core-framework-and-thin-instruction-layer.md`), where `crew`, `aops-debug`, `sara`, and `tools` hooks are removed or merged into `ida`.

| Hook / Handler | Current state (v1.18.0) | Proposed state (Option A) | Code trace |
| - | - | - | - |
| **Shared dispatcher** (`lib/hooks/dispatch.py`) | Python >= 3.11 stdlib only via `uv run --project`; stdin JSON + `<client> <event>` args; env vars (`CLAUDE_CODE_IS_COWORK`, `CLAUDE_CODE_ENTRYPOINT`, `AOPS_HOOK_LOG_PATH`, `CLAUDE_CODE_SESSION_ID`/`CLAUDE_SESSION_ID`/`ANTIGRAVITY_CONVERSATION_ID`, `CLAUDE_AGENT_NAME`/`AGY_AGENT_NAME`/`AOPS_AGENT_NAME`, `COPE_EVALUATOR_OTEL_TRACE_PATH`, `AOPS_TRACER_STATE_DIR`/`TRACER_STATE_DIR`/`AOPS_TRACER_DIR`); `/proc/<pid>/*` for agy `--agent`; `<tracer_state_dir>/<session_id>.json` and agy `transcript*.jsonl`. | Unchanged in Option A. | `lib/hooks/dispatch.py:9-21,183-269,388-558,641-768,861-863` |
| **Shared OTel tracer** (`lib/hooks/claude_code_tracer.py`) | Python >= 3.11, `pyyaml`, `opentelemetry-{api,sdk,exporter-otlp-proto-http,exporter-otlp-proto-grpc}`, optional `requests`; `git` binary; `$AOPS_SESSIONS/polecat.yaml`, `<tracer_state_dir>/<session_id>.json` & `.lock`, `~/.claude/projects/.../<session_id>.jsonl`; OTel/CF Access/GitHub/proxy env vars. Used by `crew`, `aops-debug`, and `ida` (`hearsay_verdict`). | Consolidated in `ida` only; code unchanged. | `lib/hooks/claude_code_tracer.py:63-71,215-224,367-488,725-892,1130-1242,1415-1496,1879-1978,2672-2694` |
| **`SessionStart` (metadata, `CORE.md`, credential isolation, session ID, workspace `CORE.md`)** | Split across `crew` (`PKB_MCP_URL` required, `CLAUDE_ENV_FILE`, `AOPS_GIT_CONFIG_GLOBAL`/`GIT_CONFIG_*`, OTel endpoint & `AOPS_TELEMETRY_FAILURE_MODE`, staleness vars, `CORE.md`, `plugin.json`, `<cwd>/.agents/CORE.md`), `ida` (`CORE.md`, `$CLAUDE_ENV_FILE` `AOPS_SESSION_ID`, `<session_pointer_dir>/*.ida.delivered`, `<tracer_state_dir>/<session_id>.json`), `sara` & `tools` (`CORE.md` only), and `aops-debug` (`CORE.md` + debug JSONL + OTel span). | Consolidated in `ida` (`_isolate_credentials` before `_export_session_id`); `crew`, `sara`, `tools`, and `aops-debug` removed. | v1.18.0: `plugins/crew/hooks/handlers.py:656-864`, `plugins/ida/hooks/handlers.py:71-163`, `plugins/{sara,tools}/hooks/handlers.py:11-20`, `plugins/aops-debug/hooks/handlers.py:72-107`; Option A: `plugins/ida/hooks/handlers.py:834-911` |
| **`UserPromptSubmit` / `PreInvocation` (`search_the_pkb`)** | In `crew`: `PKB_MCP_URL` (HTTP POST MCP `tools/call` `<prefix>search`, 5s timeout), `PKB_MCP_TOOL_PREFIX`, `CF_ACCESS_CLIENT_ID`/`CF_ACCESS_CLIENT_SECRET`, `TRACEPARENT`, `<tracer_state_dir>/<session_id>.json`. | Moved to `ida`, adding `/ida:pull` to slash-command exclusions. | v1.18.0: `plugins/crew/hooks/handlers.py:348-646`; Option A: `plugins/ida/hooks/handlers.py:237,1119-1152` |
| **Hearsay gate & premise-check (`UserPromptSubmit`, `PreToolUse`, `PostToolUse`, `PostToolBatch`, `SubagentStart`, `Stop`, `SubagentStop`)** | In `ida`: Python stdlib + optional `claude_code_tracer` (required on verdict); `HEARSAY_MODE` (default `"block"`), `AOPS_HEARSAY_DIR`, `AOPS_SESSION_ID`, `CLAUDE_ENV_FILE`, `HEARSAY_OVERRIDE`/`AOP_FORCE`/`AOP_OVERRIDE`, tracer state dir; `hooks/messages/*.md`, `<hearsay_dir>/*.json` & `.lock` & `untraced_verdicts.jsonl`, `subagents/agent-*.meta.json`; formats `uv run --project ... verdict.py`. | Unchanged in Option A (`hearsay_gate.py` & `hearsay_verdict.py` zero diff). | v1.18.0: `plugins/ida/hooks/handlers.py:191-246`; Option A: `plugins/ida/hooks/handlers.py:827-831,1148-1204`; `plugins/ida/hooks/hearsay_gate.py`, `plugins/ida/hooks/hearsay_verdict.py` |
| **Telemetry diagnostics (`PostToolUse`, `PostToolUseFailure`, `Stop`)** | In `crew`: `<tracer_state_dir>/<session_id>.json` (`telemetry_error`), `AOPS_TELEMETRY_FAILURE_MODE`, session ID env vars. | Moved to `ida`. | v1.18.0: `plugins/crew/hooks/handlers.py:964-1025`; Option A: `plugins/ida/hooks/handlers.py:1166-1198` |
| **`agy` tracer & token extractor (`agy_tracer.py`, `token_extractor.py`)** | In `crew`: `claude_code_tracer`, `ANTIGRAVITY_APP_DATA_DIR` / `conversations/<session_id>.db` SQLite (`gen_metadata`, `steps`), `transcript.jsonl`, `subagents/agent-*.meta.json`, `USER`/`USERNAME`, `CLAUDE_PROJECT_DIR`. | Moved verbatim to `plugins/ida/hooks/`. | v1.18.0: `plugins/crew/hooks/agy_tracer.py:31-49,84-97,521,645-661`, `plugins/crew/hooks/token_extractor.py:123-153`; Option A: `plugins/ida/hooks/agy_tracer.py`, `plugins/ida/hooks/token_extractor.py` |
| **Claude-only lifecycle tracing (`PostToolUseFailure`, `StopFailure`, `PermissionRequest`, `PermissionDenied`, `Notification`, `PreCompact`, `PostCompact`, `SessionEnd`)** | In `crew`: `claude_code_tracer` (+ `telemetry_diagnostic_handler` on `PostToolUseFailure`). | Moved to `ida`. | v1.18.0: `plugins/crew/manifest/hooks.json:50-152`; Option A: `plugins/ida/manifest/hooks.json:50-172`, `plugins/ida/hooks/handlers.py:1174-1239` |
| **Channel `SessionStart` (`ida-telegram` `session-start.js`)** | Node.js ESM (`node:fs`, `node:path`, `node:url`), zero npm packages/env vars/services, reads `../CORE.md`, registered in both `manifest/hooks.json` and duplicate `hooks/hooks.json`. | Duplicate `hooks/hooks.json` deleted; `manifest/hooks.json` & `session-start.js` unchanged, scoped to `clients = ["claude"]` in `build/marketplace.toml`. | `plugins/ida-telegram/hooks/session-start.js:1-20`, `plugins/ida-telegram/manifest/hooks.json`, `build/marketplace.toml` |
| **Removed plugin hooks (`aops-debug`, `sara`, `tools`)** | `aops-debug` (33 Claude, 6 agy events -> `<tmp>/aops_debug_hooks_*.jsonl`, OTel debug span, `CORE.md`), `sara` (`SessionStart` -> `CORE.md`), `tools` (`SessionStart` -> `CORE.md`). | All removed (`tools` is hookless). | v1.18.0: `plugins/aops-debug/hooks/handlers.py`, `plugins/sara/hooks/handlers.py`, `plugins/tools/hooks/handlers.py` |

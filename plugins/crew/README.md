# crew

Core framework plugin providing the agent roster, universal axioms, workflow orchestration and review skills, PKB prompt grounding, and OpenTelemetry session tracing. Ida herself, and the claim check on every message, live in the [`ida`](../ida) plugin.

## How it works

```mermaid
flowchart TD
    User(["User or Channel"])
    Env[("CLAUDE_ENV_FILE and Bot GH")]
    PKB[("PKB MCP (PKB_MCP_URL)")]
    OTel[("OTLP / Arize Phoenix")]

    subgraph S1["1. Session Start"]
        Harness["Claude Code / Antigravity"] -->|"Load rules/*.md (from ~/.claude/rules/ on Claude Code, + auto-mode.json)"| Session["Agent Session"]
        Harness -->|"Run SessionStart"| SS["SessionStart Hook"]
        SS -->|"Isolate env + bot GH hosts.yml"| Env
        SS -->|"Inject metadata, warnings; CORE.md on Ida/crew sessions"| Session
    end

    subgraph S2["2. Inbound Prompt"]
        UPS["UserPromptSubmit / PreInvocation"] -->|"Start trace + pass prompt"| Session
    end

    subgraph S3["3. Delegation and Tool Hooks"]
        Session -.->|"Instructed: delegate (explicit model)"| Sub["Crew (pauli, bayard, james)"]
        Sub -.->|"Handback or send back (peer hand-offs return to the briefing coordinator)"| Session
        Sub -.->|"Optional (james): crew:worker (<5m job)"| Bare["Sandboxed headless-bare agy"]
        THooks["Pre/PostToolUse, Subagent, Permission Hooks"] -->|"Warn or block on OTel error"| Session
    end

    subgraph S4["4. Check, Stop and Exit"]
        Session -->|"End turn or session"| StopH["Stop, Compact, SessionEnd Hooks"]
    end

    User -->|"Submit prompt"| UPS
    UPS -->|"Interactive session: up to 6 searches, one per paragraph or list item of the user's own words"| PKB
    PKB -->|"Inject results, no-match lines and failure notices,<br/>then a pointer: start a new job from its workflow"| Session
    Session -.->|"Instructed: read pkb:// instructions"| PKB
    Sub -.->|"Voluntary: task and note CRUD"| PKB
    Session -->|"Tool or subagent event"| THooks
    Sub -->|"Tool or subagent event"| THooks
    THooks -->|"Export spans"| OTel
    Session -.->|"Optional (/dump): save handover"| PKB
    StopH -->|"Flush turn and session spans"| OTel
    Session -->|"Deliver reply"| User
```

Solid arrows (`-->`) mark mechanical client, hook, or MCP server actions; dashed arrows (`-.->`) mark instruction-directed or optional agent calls.

### How a session takes on work

```mermaid
flowchart TD
    Msg(["Your message, with what the<br/>knowledge base holds on it"]) --> Kind{"What is it?"}
    Kind -->|"a question, one directed action,<br/>or urgent work you are supervising"| Direct["Answer or do it directly"]
    Kind -->|"a job"| Compose["Ask the workflow organiser (bayard) for<br/>steps and acceptance criteria"]
    Kind -->|"a job that arrives with its steps"| Place
    Compose --> Place{"Do the steps need a tracked task,<br/>or can't it all be done here?"}
    Place -->|"yes"| Task["Place the task, write its steps<br/>onto it, dispatch it"]
    Place -->|"no"| Work["Do the work in this session"]
    Work --> Met{"Every criterion met?"}
    Met -->|"not yet"| Work
    Met -->|"yes, or one can't be met here"| Check["Claim check on the reply"]
    Task --> Check
    Direct --> Check
    Check -->|"faults found: fix, then send again"| Check
    Check -->|"passed"| Reply(["Reply. For a job: how each criterion was met,<br/>which wasn't and why, or what was dispatched"])
```

A costly or irreversible run is always a job, however specific or urgent. These steps are instructions, not a gate: they come from the startup text in `CORE.md`, and the lookup hook points back to it after the results of each search. When Ida runs the session, her twin takes these steps.

## What it provides

| Kind | Name | Purpose |
| - | - | - |
| Agent | `james` | Lead executor coordinating in-session work and independent reviews (returning peer crew hand-offs to a briefing agent that says it coordinates the other crew agents). |
| Agent | `pauli` | Knowledge base custodian, task placement across PKB and GitHub Issues, and planning strategic-fit checker. |
| Agent | `bayard` | Workflow organiser selecting and composing workflow templates. |
| Agent | `worker` | Claude Code launcher for bounded jobs via headless `agy`, including edits inside one directory. |
| Agent | `headless-bare` | Antigravity headless worker profile, confined to its working directory and temporary directories. |
| Skill | `argdown-toulmin` | How to write arguments, handbacks and verdicts in plain Argdown. |
| Skill | `hearsay` | Check an argument on its face: restate, check with fresh checkers, return the checked conclusion or what is wrong. |
| Skill | `argument-audit` | Formal argument stress-test and gap audit in plain Argdown. |
| Skill | `argument-extraction` | Argument extraction in plain Argdown and descriptive structural maps. |
| Rule | `rules/**/*.md` | Universal rules bucketed by `autoMode` tier, flattened to `rules/*.md` for clients and compiled into `auto-mode.json` for Claude Code. `agy` loads them with the plugin; on Claude Code they load only once copied to `~/.claude/rules/`. |
| Skill | `decompose` | Expands an objective into an abstract sub-objective graph. |
| Skill | `dump` | Session exit and handover protocol. |
| Skill | `library` | Workflow template management in the configured workflow store (`universal` and `personal` namespaces). |
| Skill | `pull` | Claims a PKB task, executes to completion, and hands over via `dump`. |
| Skill | `q` | Captures natural-language asks onto the PKB task graph or repository GitHub Issues with pre-mint plan review. |
| Skill | `reify` | Composes workflows into high-level steps and acceptance criteria for an in-session ask or a tracked task. |
| Skill | `strategize` | Strategic and design-choice reasoning, hypothesis structuring, and trade-off synthesis. |
| Hooks | `SessionStart`, `UserPromptSubmit`/`PreInvocation`, `PreToolUse`, `PostToolUse`, `PostToolUseFailure`, `SubagentStart`, `Stop`, `SubagentStop`, `StopFailure`, `PermissionRequest`, `PermissionDenied`, `Notification`, `PreCompact`, `PostCompact`, `SessionEnd` | Session initialization, PKB grounding, and OpenTelemetry span tracing. |
| Policy | `auto-mode` | Claude Code `autoMode` allow, soft-deny, and hard-deny classifier rules. |

## How it is configured

No endpoints, credentials, or operational paths have defaults in the shipped plugin. Each setting is read from one variable, with no alternative name.

On local Claude Code, `PKB_MCP_URL`, `CF_ACCESS_CLIENT_ID`, `CF_ACCESS_CLIENT_SECRET`, `GENAI_ENGINE_TRACE_ENDPOINT` and `GENAI_ENGINE_TRACE_PROTOCOL` are also plugin settings of the same name in lower case; saving one sets the variable for this plugin's hooks. Set each in one place: the plugin's settings, or the environment where a client has no plugin settings (such as Claude Code cloud, `agy` and CI). If both hold different values, neither is used and `SessionStart` names the variable.

| Variable | Purpose |
| - | - |
| `PKB_MCP_URL` | `UserPromptSubmit` PKB grounding; unset turns grounding off (the session's PKB connector is unaffected). |
| `PKB_MCP_TOOL_PREFIX` | Optional MCP tool-name prefix for PKB search calls (defaults to `pkb_`; empty value applies only on non-HTTPS direct routes). |
| `CF_ACCESS_CLIENT_ID`, `CF_ACCESS_CLIENT_SECRET` | Cloudflare Access service-token headers for PKB and OTLP HTTP endpoints. |
| `GENAI_ENGINE_TRACE_ENDPOINT` | Full OTLP traces URL for the hooks, used exactly as given. Required for tracing. |
| `GENAI_ENGINE_TRACE_PROTOCOL` | OTLP transport for the hooks (`http/protobuf` or `grpc`). Required for tracing. |
| `OTEL_SERVICE_NAME`, `PHOENIX_PROJECT_NAME` | Service and Phoenix project identifiers stamped onto exported spans. |
| `AOPS_TELEMETRY_FAILURE_MODE` | Controls unconfigured/failed telemetry handling (`block` refuses; otherwise warns). |
| `AOPS_TRACER_STATE_DIR` | Override directory for per-session tracer state JSON files. |
| `AOPS_HOOK_LOG_PATH` | Optional JSONL path logging dispatched hook invocations. |
| `AOPS_SESSION_POINTER_DIR` | Override directory for per-session pointer delivery markers. |
| `AOPS_SESSION_ID`, `AOPS_AGENT_NAME`, `AOPS_SURFACE`, `AOPS_TASK_ID`, `AOPS_SESSIONS` | Session, agent role, surface, task, and session-config directory overrides. |
| `AOPS_BOT_GH_TOKEN` | Bot GitHub token written at `SessionStart` to a mode-`0600` `hosts.yml` inside a mode-`0700` `GH_CONFIG_DIR` (never into `CLAUDE_ENV_FILE`), with empty token exports and `GIT_CONFIG_COUNT` delegating GitHub HTTPS `git` auth to `gh auth git-credential`. |
| `AOPS_GIT_CONFIG_GLOBAL`, `CLAUDE_ENV_FILE` | Shell environment file and git config path isolated into `CLAUDE_ENV_FILE` at `SessionStart`. |
| `AOPS_IMAGE_PLUGINS_VERSION`, `AOPS_IMAGE_STALE`, `AOPS_IMAGE_STALENESS_WARNING` | Baked container plugin version and staleness banner overrides. |
| `ANTIGRAVITY_APP_DATA_DIR` | Override Antigravity app-data directory for Gemini token extraction. |

## What it depends on

- **Python >= 3.11 and `uv`**: Executes all hook scripts.
- **PKB MCP server (`pkb`)**: Used at runtime for prompt grounding (`SessionStart` only reports whether it is configured), and PKB task/note skills (`q`, `pull`, `decompose`).
- **OpenTelemetry collector / Arize Phoenix**: Receives exported session, tool, and LLM spans when configured.

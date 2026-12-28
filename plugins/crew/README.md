# crew

The core plugin of the framework. It does five things:

- **Supplies helper agents** that run work, keep the knowledge base (the PKB) and choose workflows.
- **Tells each session how to work**, through startup instructions and a set of universal rules.
- **Looks up your messages in the knowledge base** before the agent sees them, and hands it the results.
- **Ships skills and workflow templates** for planning, tracking, checking and reviewing work.
- **Records each session** as OpenTelemetry traces.

Ida, the agent you talk to, and her claim checks are in the [`ida`](../ida) plugin. The optional check on messages as they go out is in [`ida-hooks`](../ida-hooks).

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
        SS -->|"Inject metadata, warnings, repo .agents/CORE.md; crew CORE.md if a user talks to the session"| Session
    end

    subgraph S2["2. Inbound Prompt"]
        UPS["UserPromptSubmit / PreInvocation"] -->|"Start trace + pass prompt"| Session
    end

    subgraph S3["3. Delegation and Tool Hooks"]
        Session -.->|"Instructed: delegate (explicit model)"| Sub["Crew (pauli, bayard, james)"]
        Sub -.->|"Handback or send back (peer hand-offs return to the briefing coordinator)"| Session
        Sub -.->|"Optional (james): crew:worker (<5m job)"| Bare["Sandboxed headless-bare agy"]
        Session -.->|"Instructed: before a costly or irreversible run"| Pre["Pre-flight fact check (wf-preflight)"]
        THooks["Pre/PostToolUse, Subagent, Permission Hooks"] -->|"After a tool call: warn or block on OTel error"| Session
    end

    subgraph S4["4. Check, Stop and Exit"]
        Session -->|"End turn or session"| StopH["Stop, Compact, SessionEnd Hooks"]
        StopH -->|"Stop: warn or block on OTel error"| Session
    end

    User -->|"Submit prompt"| UPS
    UPS -->|"Interactive session: up to 6 searches, one per paragraph or list item of the user's own words"| PKB
    PKB -->|"Inject results, no-match lines and failure notices"| Session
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

### What a session is told at the start

Every session gets a line of facts about itself (session, time, host, directory, knowledge base, plugin version, tracing), a warning for anything switched off or out of date, and the repository's own `.agents/CORE.md` if it has one.

Sessions a user talks to also get this plugin's [`CORE.md`](CORE.md). Those are Ida, sessions running under no agent name, and `crew`-role containers; other named agents and unattended workers don't get it. It tells the session to:

- hand back a conclusion with its justification and sources, and say what was not done;
- send a defective report back to its author;
- get the steps for a multi-step coordinator or recurring job from `bayard`;
- run the pre-flight fact check before anything costly or irreversible, even when the user directed it or called it urgent;
- follow the framework's change guide before changing the framework itself;
- choose a model explicitly for every subagent.

These are instructions; no hook enforces them.

### What happens to each message

In the same sessions, the prompt hook searches the knowledge base for the user's own words and adds what it finds. It searches each paragraph or list item separately, up to 6 searches a turn, and says when one matched nothing or failed. Each search returns up to 5 results and gives up after 10 seconds. A failed search never stops the turn.

It does not search automated wake-ups, messages from other agents, a slash command with no arguments, or `/pull`. The full contract is in [`specs/agents/prompt-hydration.md`](../../specs/agents/prompt-hydration.md).

## What it provides

### Agents

| Agent | What it does |
| - | - |
| `james` | Does or coordinates work that must finish in this session, and runs independent reviews. |
| `pauli` | Keeps the knowledge base, answers from it, and decides where each task goes: the knowledge base or a repository's GitHub Issues. |
| `bayard` | Picks the workflows a job needs and turns them into steps and acceptance criteria. |
| `worker` | Hands one job of under five minutes to a headless `agy` and returns its answer. No shell commands, commits or knowledge base access for the job. Claude Code only. |
| `headless-bare` | The `agy` profile that `worker` runs, confined to its working directory and temporary directories. `agy` only. |

The build puts the rule to check every incoming brief at the top of these agents' instructions, except `bayard`, which has its own version, and `headless-bare` on `agy`.

### Skills

| Skill | What it does |
| - | - |
| `q` | Puts a request on the right tracker, after searching for duplicates and reviewing the plan. |
| `pull` | Claims a knowledge-base task, does it, and hands over with `dump`. |
| `dump` | Ends a session: saves work, records lasting facts, releases tasks and writes the handover. |
| `decompose` | Breaks one objective into a graph of smaller outcomes, decisions and unknowns. |
| `strategize` | Thinks through direction and design trade-offs, without starting the work. |
| `reify` | Composes workflows into steps and acceptance criteria. Used by `bayard`. |
| `library` | Lists, writes, edits and retires workflows. Used by `bayard`. |
| `hearsay` | Checks whether an argument's conclusion follows and its claims say where they come from. It does not check whether the facts are true. |
| `argdown-toulmin` | How to write arguments, handbacks and verdicts in plain Argdown (a text format for arguments). |
| `argument-extraction` | Reconstructs the argument a text makes, or maps its aims, method, theory and contribution. |
| `argument-audit` | Stress-tests an argument for gaps, hidden assumptions and overclaiming. |

### Workflow templates

These are the starting text for the `universal` workflows. A deployment loads them into its workflow store, and agents read only the store, so editing a file here changes nothing until the store is updated too. They are in [`skills/library/workflows/`](skills/library/workflows/).

| For | Templates |
| - | - |
| Working with the user in session | `wf-coordinator`, `wf-interactive-answer`, `wf-interactive-check`, `wf-interactive-plan` |
| Planning and handing over work | `wf-deliberate`, `wf-delegate`, `wf-dispatch`, `wf-research-output` |
| Doing the work | `wf-orient`, `wf-carry-out`, `wf-decision-record`, `wf-research`, `wf-research-analysis-book`, `wf-preflight`, `wf-deliver` |
| Reviewing | `wf-review`, `wf-review-in-session`, `wf-review-isolated`, `wf-empirical-review` |
| Keeping the task graph true | `wf-reconcile` |

### Rules

The universal rules are in [`rules/`](rules/), one file each. `agy` loads them with the plugin; on Claude Code they load only once copied to `~/.claude/rules/`.

The folder a rule sits in sets how Claude Code's auto mode, which screens tool calls, treats it:

| Folder | In auto mode | Rules |
| - | - | - |
| `hard_deny` | Always blocked | `evidence-immutable` |
| `soft_deny` | Blocked unless the user asked for that action | `costly-ops-approval`, `data-boundaries`, `no-random-search` |
| `allow` | Allowed | `exercise-authority` |
| `environment` | Background for its decisions | `categorical-imperative`, `cite-sources`, `delay-decisions`, `durable-capture`, `excellence`, `explanations-not-reasons`, `full-observability`, `glossaries`, `honest-epistemics`, `human-readability-first`, `judgment-non-delegable`, `mcp-instructions`, `no-over-engineering`, `proportionate`, `reasons`, `single-source-of-truth`, `standard-you-walk-by` |
| `none` | Not used | `check-before-retrying-writes`, `closure`, `do-one-thing`, `halt-on-failure` |

The build compiles all but `none`, plus the entries in [`manifest/auto-mode.json`](manifest/auto-mode.json) (including a block on sending email), into `auto-mode.json`. Claude Code does not read that file from a plugin: it takes effect once linked into its managed settings ([details](../../specs/enforcement/auto-mode-classifier.md)).

### Hooks

| When | Claude Code event | `agy` event | What it does |
| - | - | - | - |
| Session starts | `SessionStart` | `SessionStart` | Injects the startup text above and isolates credentials. |
| Message arrives | `UserPromptSubmit` | `PreInvocation` | Starts the turn's trace and searches the knowledge base. |
| Tool runs | `PreToolUse`, `PostToolUse`, `PostToolUseFailure` | `PreToolUse`, `PostToolUse` | Traces the call. Afterwards, reports a failed trace export once. |
| Turn ends | `Stop`, `StopFailure` | `Stop` | Sends the turn's trace. `Stop` also reports a failed trace export. |
| Subagent starts or stops | `SubagentStart`, `SubagentStop` | None | Traces it. |
| Permission, notification, compaction, session end | `PermissionRequest`, `PermissionDenied`, `Notification`, `PreCompact`, `PostCompact`, `SessionEnd` | None | Traces it. |

`otel_headers_helper.py`, shipped beside the hooks, supplies request headers for Claude Code's own trace export ([setup](../../INSTALL.md#tracing-crew)).

The hooks never judge what an agent does. They block only when `AOPS_TELEMETRY_FAILURE_MODE` is `block` and tracing is unconfigured or failing. The rule-checking hooks in `cope_hooks_disabled/` ship with the plugin but are not connected to any event.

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
| `AOPS_HOOK_EMIT_LLM_SPANS` | `1` makes the hooks record model calls even when Claude Code's own tracing appears to be on. |
| `AOPS_TELEMETRY_FAILURE_MODE` | Controls unconfigured/failed telemetry handling (`block` refuses; otherwise warns). |
| `AOPS_TRACER_STATE_DIR` | Override directory for per-session tracer state JSON files. |
| `AOPS_HOOK_LOG_PATH` | Optional JSONL path logging dispatched hook invocations. |
| `AOPS_SESSION_POINTER_DIR` | Override directory for per-session pointer delivery markers. |
| `AOPS_SESSION_ID`, `AOPS_AGENT_NAME`, `AOPS_SURFACE`, `AOPS_TASK_ID`, `AOPS_SESSIONS` | Session, agent role, surface, task, and session-config directory overrides. |
| `AOPS_BOT_GH_TOKEN` | Bot GitHub token written at `SessionStart` to a mode-`0600` `hosts.yml` inside a mode-`0700` `GH_CONFIG_DIR` (never into `CLAUDE_ENV_FILE`), with empty token exports and `GIT_CONFIG_COUNT` delegating GitHub HTTPS `git` auth to `gh auth git-credential`. |
| `AOPS_GIT_CONFIG_GLOBAL` | Git config file the session uses in place of the user's own, unless `GIT_CONFIG_GLOBAL` is already set. |
| `CLAUDE_ENV_FILE` | Set by Claude Code, never by hand: the file through which `SessionStart` passes these settings to the agent's shell. |
| `POLECAT_ROLE`, `AOPS_POLECAT_CONTAINER`, `POLECAT_TARGET_TASK`, `POLECAT_TASK` | Set for container runs. Any role but `crew` turns off this plugin's `CORE.md` and the knowledge base search. Without a role, so does a container or task marker (including `AOPS_TASK_ID`), except in a session running as Ida. |
| `AOPS_IMAGE_PLUGINS_VERSION`, `AOPS_IMAGE_STALE`, `AOPS_IMAGE_STALENESS_WARNING` | Baked container plugin version and staleness banner overrides. |
| `ANTIGRAVITY_APP_DATA_DIR` | Override Antigravity app-data directory for Gemini token extraction. |

[`INSTALL.md`](../../INSTALL.md) lists every setting by surface, including Claude Code's own tracing settings.

## What it depends on

- **Python >= 3.11 and `uv`**: Executes all hook scripts.
- **PKB MCP server (`pkb`)**: Used at runtime for prompt grounding (`SessionStart` only reports whether it is configured), and PKB task/note skills (`q`, `pull`, `decompose`).
- **OpenTelemetry collector / Arize Phoenix**: Receives exported session, tool, and LLM spans when configured.
- **Antigravity (`agy`)**: Needed on the same machine for the `worker` agent.
- **GitHub CLI (`gh`)**: Needed for GitHub access when `AOPS_BOT_GH_TOKEN` is set.

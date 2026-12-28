# crew

The core plugin. It supplies the helper agents that do the work, the workflows and rules they follow, a knowledge base (PKB) lookup on each message you send, and a trace of every session that has tracing set up.

- **Agents** find records, choose workflows, do the work and review it.
- **Workflows** say what steps a kind of work needs and what counts as finished.
- **Rules and startup instructions** tell every session how to behave. They are instructions, except where Claude Code's auto mode uses them to allow or deny a tool call.
- **Hooks** look up your words in the knowledge base, isolate credentials and record traces. They run by themselves.

Ida, the agent who talks to you, is in the [`ida`](../ida) plugin. The optional [`ida-hooks`](../ida-hooks) plugin checks replies before they reach you.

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
        SS -->|"Inject metadata, warnings; CORE.md in sessions a user talks to"| Session
    end

    subgraph S2["2. Inbound Prompt"]
        UPS["UserPromptSubmit / PreInvocation"] -->|"Start trace + pass prompt"| Session
    end

    subgraph S3["3. Delegation and Tool Hooks"]
        Session -.->|"Instructed: delegate (explicit model)"| Sub["Crew (pauli, bayard, james)"]
        Sub -.->|"Handback or send back (peer hand-offs return to the briefing coordinator)"| Session
        Sub -.->|"Optional (james): crew:worker (<5m job)"| Bare["Sandboxed headless-bare agy"]
        THooks["Pre/PostToolUse, Subagent, Permission Hooks"] -->|"After a tool call: report a failed trace export"| Session
    end

    subgraph S4["4. Check, Stop and Exit"]
        Session -->|"End turn or session"| StopH["Stop, Compact, SessionEnd Hooks"]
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

## What it provides

### Agents

| Agent | What it does |
| - | - |
| `james` | Does or coordinates work in the current session, runs reviews, and sends repository work to container workers. |
| `pauli` | Keeps the knowledge base: finds records, and decides where each task goes, in the knowledge base or a repository's GitHub Issues. |
| `bayard` | Chooses the workflows a job needs and turns them into steps and acceptance criteria. Does none of the work itself. |
| `worker` | Hands one job of under five minutes to a separate Antigravity (`agy`) process, such as web research or edits inside one directory. Claude Code only. |
| `headless-bare` | The profile that process runs under, confined to its working directory and temporary directories. Antigravity only. |

When an agent says it coordinates the others, as Ida's twin does, they hand work back to it instead of to each other.

### Startup instructions

[`CORE.md`](CORE.md) is added at the start of each session a user talks to: Ida, a crew container, or a session with no named agent. It is left out for other named agents and for unattended workers. It tells the session to:

- hand back a conclusion with its sources, and name anything not done;
- send a report that doesn't hold up back to its author;
- get the steps for multi-step coordinating or recurring work from `bayard`;
- check the important facts before a run that costs real money or can't be undone, or before making the files it works from;
- follow the framework's own change guide when the job is to change academicOps;
- choose a model for every helper agent explicitly.

Every session also gets a line of session details, and the project's own `.agents/CORE.md` if it has one.

### Skills

| Skill | What it does |
| - | - |
| `q` | Turns a request into a task under the right parent, checking for duplicates first. A plan of several tasks is reviewed before any is created. |
| `decompose` | Breaks one objective into the outcomes, decisions and unknowns it depends on. |
| `strategize` | Thinks through direction and design trade-offs, then stops without acting. |
| `reify` | Builds a job's steps and acceptance criteria from workflows. Used by `bayard`. |
| `library` | Lists, writes, edits and retires workflows. Used by `bayard`. |
| `pull` | Claims a knowledge base task, does it, and hands over with `dump`. |
| `dump` | Ends a session: saves work, records lasting facts, releases tasks and writes a handover. |
| `hearsay` | Checks whether an argument's conclusion follows and its claims name their sources. It does not check whether the facts are true. |
| `argdown-toulmin` | How to write an argument in Argdown, a plain-text format for claims and the reasons for them. |
| `argument-extraction` | Sets out the argument a text makes, or maps its aims, methods, theory and contribution. |
| `argument-audit` | Looks for gaps, hidden assumptions and unanswered rival explanations in an argument. |

### Workflows

These ship as [seed files](skills/library/workflows). A deployment loads them into its workflow store, and agents read only the store, which can also hold your personal workflows.

| Stage | Workflows |
| - | - |
| Plan | `wf-deliberate` (critical work, before any solution), `wf-delegate` (hand work over as a goal and criteria), `wf-research-output` (stages of a paper, report or talk) |
| Work with you in session | `wf-coordinator` (route a request), `wf-interactive-answer`, `wf-interactive-check`, `wf-interactive-plan` |
| Do the work | `wf-orient` (find agreed decisions first), `wf-carry-out`, `wf-research`, `wf-research-analysis-book` (data workbooks), `wf-decision-record`, `wf-preflight` (confirm each important fact at its source before a costly or irreversible run) |
| Review | `wf-review`, with `wf-review-in-session` for routine work or `wf-review-isolated` for high stakes; `wf-empirical-review` (performance, from real traces) |
| Finish and keep track | `wf-deliver`, `wf-dispatch` (send tasks to container workers), `wf-reconcile` (bring the task list back in line with what happened) |

### Rules

The [rules](rules) are the framework's universal axioms. The build puts them all in one `rules/` folder for each client; `agy` loads them with the plugin, but on Claude Code they load only once copied to `~/.claude/rules/` ([how](../../INSTALL.md#from-the-release-channel)). Their source folder decides what Claude Code's auto mode, which allows or denies tool calls, does with them:

| Folder | In auto mode | Covers |
| - | - | - |
| `hard_deny` | Always blocked | Changing research data or evaluation evidence in place |
| `soft_deny` | Blocked without your approval | Costly or bulk operations, sharing data outside, searching the whole filesystem |
| `allow` | Allowed | Acting within the authority you gave |
| `environment` | Background for its decisions | Sources, honesty about evidence, judgment, proportion, readability and similar standards |
| `none` | Not used | Doing only what was asked, stopping when a check says no, checking before repeating a write |

[`manifest/auto-mode.json`](manifest/auto-mode.json) adds entries of its own, including a ban on sending email. The build combines both into `auto-mode.json`. Claude Code does not read auto-mode rules from a plugin, so that file has to be linked into its managed settings ([details](../../specs/enforcement/auto-mode-classifier.md)).

### Hooks

| When | What happens |
| - | - |
| Session starts (`SessionStart`) | Adds the startup instructions above, isolates credentials, and warns if the knowledge base lookup or tracing is off, or if a setting has two different values. |
| You send a message (`UserPromptSubmit`; `PreInvocation` on Antigravity) | Searches the knowledge base for your words and adds the results. A failed search is reported and the turn carries on. Automated messages, helper agents and unattended workers are not searched ([details](../../specs/agents/prompt-hydration.md)). |
| A tool runs (`PreToolUse`, `PostToolUse`, `PostToolUseFailure`) | Records the call. Reports a failed trace export after the call. |
| A turn ends (`Stop`) | Sends the turn's trace and reports a failed export. |
| Other events (`SubagentStart`, `SubagentStop`, `StopFailure`, `PermissionRequest`, `PermissionDenied`, `Notification`, `PreCompact`, `PostCompact`, `SessionEnd`) | Recorded only. |

Antigravity has only `SessionStart`, `PreInvocation`, `PreToolUse`, `PostToolUse` and `Stop`. The rule-checking hooks in `cope_hooks_disabled/` are not connected to anything. `otel_headers_helper.py` is not a hook: it supplies request headers for Claude Code's own trace export ([setup](../../INSTALL.md#tracing-crew)).

## How it is configured

No endpoints, credentials, or operational paths have defaults in the shipped plugin. Each setting is read from one variable, with no alternative name.

On local Claude Code, `PKB_MCP_URL`, `CF_ACCESS_CLIENT_ID`, `CF_ACCESS_CLIENT_SECRET`, `GENAI_ENGINE_TRACE_ENDPOINT` and `GENAI_ENGINE_TRACE_PROTOCOL` are also plugin settings of the same name in lower case; saving one sets the variable for this plugin's hooks. Set each in one place: the plugin's settings, or the environment where a client has no plugin settings (such as Claude Code cloud, `agy` and CI). If both hold different values, neither is used and `SessionStart` names the variable.

The main settings are below; [`INSTALL.md`](../../INSTALL.md#environment-variables-by-surface) lists the rest and says which surfaces need each.

| Variable | Purpose |
| - | - |
| `PKB_MCP_URL` | `UserPromptSubmit` PKB grounding; unset turns grounding off (the session's PKB connector is unaffected). |
| `PKB_MCP_TOOL_PREFIX` | Optional MCP tool-name prefix for PKB search calls (defaults to `pkb_`; empty value applies only on non-HTTPS direct routes). |
| `CF_ACCESS_CLIENT_ID`, `CF_ACCESS_CLIENT_SECRET` | Cloudflare Access service-token headers for PKB and OTLP HTTP endpoints. |
| `GENAI_ENGINE_TRACE_ENDPOINT` | Full OTLP traces URL for the hooks, used exactly as given. Required for tracing. |
| `GENAI_ENGINE_TRACE_PROTOCOL` | OTLP transport for the hooks (`http/protobuf` or `grpc`). Required for tracing. |
| `OTEL_SERVICE_NAME`, `PHOENIX_PROJECT_NAME` | Service and Phoenix project identifiers stamped onto exported spans. |
| `AOPS_TELEMETRY_FAILURE_MODE` | Controls unconfigured/failed telemetry handling (`block` refuses; otherwise warns). |
| `AOPS_HOOK_EMIT_LLM_SPANS` | `1` makes the hooks record model calls even when Claude Code's own tracing is on. |
| `AOPS_TRACER_STATE_DIR` | Override directory for per-session tracer state JSON files. |
| `AOPS_HOOK_LOG_PATH` | Optional JSONL path logging dispatched hook invocations. |
| `AOPS_SESSION_POINTER_DIR` | Override directory for per-session pointer delivery markers. |
| `AOPS_SESSION_ID`, `AOPS_AGENT_NAME`, `AOPS_SURFACE`, `AOPS_TASK_ID`, `AOPS_SESSIONS` | Session, agent role, surface, task, and session-config directory overrides. Setting `AOPS_TASK_ID` marks a session as a task worker, which turns off `CORE.md` and the knowledge base lookup, except for Ida and crew containers. |
| `AOPS_BOT_GH_TOKEN` | Bot GitHub token written at `SessionStart` to a mode-`0600` `hosts.yml` inside a mode-`0700` `GH_CONFIG_DIR` (never into `CLAUDE_ENV_FILE`), with empty token exports and `GIT_CONFIG_COUNT` delegating GitHub HTTPS `git` auth to `gh auth git-credential`. |
| `AOPS_GIT_CONFIG_GLOBAL`, `CLAUDE_ENV_FILE` | Shell environment file and git config path isolated into `CLAUDE_ENV_FILE` at `SessionStart`. |
| `AOPS_IMAGE_PLUGINS_VERSION`, `AOPS_IMAGE_STALE`, `AOPS_IMAGE_STALENESS_WARNING` | Baked container plugin version and staleness banner overrides. |
| `ANTIGRAVITY_APP_DATA_DIR` | Override Antigravity app-data directory for Gemini token extraction. |

## What it depends on

- **Python >= 3.11 and `uv`**: Executes all hook scripts.
- **PKB MCP server (`pkb`)**: Used for the lookup on each message, for tasks and notes, and in deployments that keep their workflow store there.
- **Antigravity CLI (`agy`)**: Needed only by the `worker` agent.
- **Argdown CLI (`argdown`)**: Needed to check standalone Argdown files and extracted arguments.
- **OpenTelemetry collector / Arize Phoenix**: Receives exported session, tool, and LLM spans when configured.

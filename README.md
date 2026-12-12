# academicOps

You can delegate execution to AI without delegating judgment.

The framework's goals and the design principles every change is judged against are in [`specs/VISION.md`](specs/VISION.md).

## What academicOps is

> In some ways it's middleware, but what it really is, is a principled, integrated approach to unpacking a highly opinionated view of what academic integrity requires, and operationalising that in a distributed workflow.

Academics are going to use AI to improve their productivity. The longer-term bet behind academicOps is that judgement remains the stumbling block: academic integrity requires accountability and trust in your processes, and that trust is not there yet, least of all where several tools from different vendors are used together in novel configurations with little way to verify or validate across them. academicOps is the layer above those tools. It can incorporate commercial offerings, and it facilitates, and sometimes replicates, the expert strategic judgement that anyone using them needs. It is not a production line for more outputs: it builds the modular blocks that let a changing research strategy run across many projects.

academicOps is a streamlined suite of three plugins (`crew`, `tools`, `ida-telegram`) for Claude Code and Antigravity built around **4 core pillars** and **session telemetry**:

1. **Prompt Situation (`crew`):** Intercepts incoming prompts and grounds them in strategic history from the PKB.
2. **Workflow Composition (`crew`):** Selects appropriate risk-matched review and QA assurance levels for the task (`reify`, `library`).
3. **Containerized Execution & Dispatch (`crew`):** Dispatches tasks to safe, isolated Docker containers (`polecat`) via `dispatch`, writing results back to the PKB task record, committing changes, and pushing.
4. **Dual-Layer Rule Enforcement (`crew`):** Runs a turn-by-turn local model evaluator on tool calls, advisory only; plus a stop check that withholds the stop once per chain, directing the agent to verify rule compliance (`axioms/` + project + local rules) and present checkable evidence before handing back. Both hooks are currently disabled; their sources sit unwired in `plugins/crew/cope_hooks_disabled/`.

## How It Works

```mermaid
flowchart TD
    U([User Prompt]) --> P1["<b>1. Ground & Situate</b><br/>(crew / UserPromptSubmit)<br/>Grounds prompt in PKB history"]
    P1 --> P2["<b>2. Compose Workflow</b><br/>(crew / reify)<br/>Selects risk-matched QA assurance depth"]
    P2 --> P3["<b>3. Dispatch & Containerize</b><br/>(crew / dispatch)<br/>Runs isolated in Docker container,<br/>updates PKB, commits & pushes"]
    
    subgraph Enforcement["<b>4. Dual-Layer Rule Enforcement</b>"]
        E1["<b>Layer 1: Turn-by-Turn COPE</b><br/>(crew / PreToolUse)<br/>Parallel local model checks tool calls -- advisory"]
        E2["<b>Layer 2: Stop Check</b><br/>(crew / Stop & SubagentStop)<br/>Blocks once per chain -- run the<br/>rule check and show the evidence"]
    end

    P3 -.-> E1
    P3 --> E2
    E2 --> F([Task Handover & Completion])

    subgraph Tracing["<b>Telemetry & Tracing (c)</b>"]
        OTEL["<b>OpenTelemetry Collector</b><br/>Session/Container Traces → installer's OTLP collector"]
    end

    P1 -.-> OTEL
    P3 -.-> OTEL
    Enforcement -.-> OTEL
```

## Master Hook Lifecycle Matrix

Every hook across the plugins is deterministic, lightweight, and single-purpose. The table below details when each hook fires, which plugin owns it, what context it requires, what payload it injects, and **WHY** it exists:

| Plugin | Event | Client | What it does | Why |
| :- | :- | :- | :- | :- |
| `crew` | `SessionStart` | Both | Injects session metadata, the premise-check pointer, `crew`'s `CORE.md`, and the workspace `.agents/CORE.md`; isolates credentials into `CLAUDE_ENV_FILE`. | Every agent starts knowing where it is, what the shared rules are, and how reports are checked. |
| `crew` | `UserPromptSubmit` (agy: `PreInvocation`) | Both | Searches the PKB with the user's prompt on top-level `ida` sessions ([INSTALL.md](INSTALL.md#prompt-hydration-credentials)), and arms the recipient's hearsay gate when a report from another agent arrives. | **Pillar 1 (Situation):** grounds each user prompt in what is already known, and flags second-hand claims on arrival. |
| `crew` | `PostToolUse`, `SubagentStop` | Both (`SubagentStop`: Claude Code) | Arms the recipient's hearsay gate when a report from another agent arrives, and surfaces telemetry diagnostics. | A report is second-hand until it is checked. |
| `crew` | `PreToolUse`, `Stop` | Both | Holds the recipient's next dispatch, message, or stop until it records a verdict on an armed report. | Unchecked claims cannot be relayed onward. |
| `crew` | `SubagentStart` | Claude Code | Reminds the starting subagent to report honestly. | Binds the worker before it writes its report. |
| `crew` | Other lifecycle events (`PreToolUse`, `PostToolUse`, `PostToolUseFailure`, `Stop`, `SubagentStop`, `StopFailure`, `PermissionRequest`, `PermissionDenied`, `Notification`, `PreCompact`, `PostCompact`, `SessionEnd`) | Both (agy: `PreInvocation`, `PreToolUse`, `PostToolUse`, `Stop`) | Emits OpenTelemetry spans (`claude_code_tracer` on Claude Code, `agy_tracer` on agy) alongside verdict spans. | Traces interactive sessions live. |
| `ida-telegram` | `SessionStart` | Claude Code (and OpenClaw) | Injects the plugin's `CORE.md`. | Tells agents in Telegram sessions how to use the channel tools and `ask_user`. |

## The hearsay rule (`crew`)

Agents check each other's reports the way a court treats evidence, not the way an auditor re-does the work. The check is formal: does the report give a basis for believing its claim, and are its grounds sufficient for its conclusion? It never re-investigates whether the facts are true. That distinction is why the feature is called the hearsay rule. It is a qualitative, non-mechanical assessment of logical validity and sufficiency, not a substantive review.

- **First-hand testimony is trusted.** When an agent reports something it did itself, it was there: it saw the result and would know if it got an error. `[wrote task]: I wrote results to note xyz123.` passes in one line. The checker asks whether writing those results was _sufficient_ for the claim, and never puts the agent to proof of whether it double-checked. Agents are not adversarial witnesses. Demanding proof of their own acts is quality-assurance theatre, and it breeds a compliance culture.
- **Hearsay must name its source.** An agent relaying a report cannot simply say "the results were written to note xyz123". That gives no basis for belief, so it is rejected. The relay says who made the claim and where: "all three components were reported written to notes xyz123 and xyz124 by subagents a and b", with a pointer to the handback holding the first-hand assertion.
- **Accepted findings are not reopened.** A middle-layer agent that has checked its subagents' reports can say "I received assurance that subagents recorded the information on notes xyz123 and xyz124" without forwarding every handback below it. Having several layers of agents does not mean each reviewer re-opens the verdicts below it. As in an appeal court, the accepted record of fact stands unless there is clear evidence of procedural error.
- **The report upward gives the basis, not the procedure.** A middle-layer agent's report gives only the grounds for its final answer. It leaves out how it reviewed, amended or rejected each subagent's claims along the way. That record stays with its verdicts on those subagents' reports.
- **Tools don't testify.** Only agents form conclusions, so only agents are subject to the hearsay rule. No one asks how a tool knows what it did. That gives the chain of proof a natural end point: the agent that ran the tool and saw its result.

The `crew` hooks enforce the procedure, not the judgment. When a report from another agent arrives, they hold the recipient's next dispatch, message or stop until it records a verdict with reasons (`PASS`, `AMENDED`, `REVISE` or `FAIL`), and every verdict is exported as a trace span. How to write Argdown (for both standalone maps and shallower inter-agent handbacks, retiring the separate handback dialect) is defined once in [`argdown-toulmin`](plugins/crew/skills/argdown-toulmin/SKILL.md); the hearsay rule and how to review are in [`premise-check`](plugins/crew/skills/premise-check/SKILL.md).

## Telemetry & OTEL Tracing Architecture

academicOps pairs collector-routed native Claude Code OpenTelemetry (`http/protobuf` + `otelHeadersHelper`) with correlated hook and verdict tracing (`lib/hooks/claude_code_tracer.py`, `lib/hooks/otel_headers_helper.py`):

- **Collector & Auth:** Sessions, Polecat containers, and CI runs (`scripts/ci_otel_hooks.py`) send OTLP traces, logs, and metrics to the base collector URL in `OTEL_EXPORTER_OTLP_ENDPOINT` (or `GENAI_ENGINE_TRACE_ENDPOINT` for hooks/subprocesses). `otelHeadersHelper` supplies `openinference-project-name` and `CF-Access-Client-*` dynamically from runtime env without static secrets on disk.
- **Correlation & Single-Emitter Deduplication:** Native spans/logs, hook spans, `hydrate`, verdicts, MCP calls, and Bash subprocesses join end-to-end via `TRACEPARENT` (`CLAUDE_CODE_PROPAGATE_TRACEPARENT=1`), `session.id`, `ccr.session.id`, `prompt.id`, `tool_use_id`/`gen_ai.tool.call.id`, `agent_id`, `mcp_server.{name,source}`/`mcp_tool.name`, and `task.id`. Hook-synthesized `LLM` spans are suppressed when native Claude Code tracing is active so cost views never double-count.
- **Core Native Variables:**
  - `CLAUDE_CODE_ENABLE_TELEMETRY=1`, `CLAUDE_CODE_ENHANCED_TELEMETRY_BETA=1`
  - `OTEL_TRACES_EXPORTER=otlp`, `OTEL_LOGS_EXPORTER=otlp`, `OTEL_METRICS_EXPORTER=otlp`
  - `OTEL_EXPORTER_OTLP_ENDPOINT=https://otel-collector.example.com`
  - `OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf`
  - `CLAUDE_CODE_PROPAGATE_TRACEPARENT=1`, `OTEL_RESOURCE_INCLUDE_HOST=1`
  - `OTEL_RESOURCE_ATTRIBUTES=openinference.project.name=academicOps,project.name=academicOps`

## The Plugins

Install what you need -- plugins are separately installable and loosely coupled:

| Plugin | Owns |
| - | - |
| `crew` | Core framework plugin: `ida`, `bayard`, `james`, `pauli`, `marsha`, `worker`, and `headless-bare`; the universal [`axioms`](plugins/crew/skills/axioms/SKILL.md); workflow orchestration and working skills (`q`, `decompose`, `strategize`, `reify`, `library`, `dispatch`, `pull`, `dump`, `remember`, `verify`, `strategic-review`, `argument-extraction`, `argument-audit`); [`argdown-toulmin`](plugins/crew/skills/argdown-toulmin/SKILL.md) and [`premise-check`](plugins/crew/skills/premise-check/SKILL.md); session setup, PKB prompt grounding, OTel tracing, and the hearsay gate. |
| `tools` | Hookless domain research skills (`analyst`, `argument-map`, `craft`, `dbt`, `deep-research`, `diagram`, `madr`, `new-project`, `pdf`, `peer-review`, `phoenix`, `python-viz`, `streamlit`, `style`). |
| `ida-telegram` | Ida's Telegram channel and Mini App plugin (Claude Code and OpenClaw). |

## Install

```bash
claude mcp add --transport http --scope user services <your PKB MCP endpoint>
claude plugin marketplace add nicsuzor/academicOps
claude plugin install crew@academicOps
claude plugin install tools@academicOps
```

`ida-telegram` installs the same way as `crew`, with no `--config`.

Requirements: Claude Code (or Antigravity), and Docker if you want polecat's containerised workers.

## Where work runs

Work is done in the session or sent to a polecat. There is no third route.

| Surface | When it is picked | What it does |
| :- | :- | :- |
| **In-session** | Anything the conversation needs back inline | Runs in this session. Bounded subtasks go to cheap subagents; reading and editing run on the fast model tier. |
| **Polecat container** | Work that runs, measures, tests, or builds on its own time | Totally disposable Docker container, headless, running one baked read-only plugin build with worker-scoped credentials and no host or interactive-container mounts (such as `scratch` folders), seeded with the full reified task as its prompt via `crew`'s `dispatch` skill. |

Nothing written inside a polecat persists on exit except what it saves to GitHub or the PKB; nothing waits on it.

## Developing academicOps itself

Setup, checks, and the pull-request process are in [`CONTRIBUTING.md`](CONTRIBUTING.md).

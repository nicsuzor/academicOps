# academicOps

You can hand work to AI agents without handing over your judgment.

academicOps is a set of plugins for [Claude Code](https://docs.anthropic.com/en/docs/agents-and-tools/claude-code/overview) and Antigravity, built for academic work. It gives a team of AI agents a shared memory, a small set of rules, and a habit of checking each other's claims before anything reaches you. The goals, design principles, and full list of what the framework comprises are in [`specs/VISION.md`](specs/VISION.md); all specifications and decision records are indexed in [`specs/README.md`](specs/README.md) (with the order of authority and where workflows, specs, and docs live in [`specs/meta/doc-taxonomy.md`](specs/meta/doc-taxonomy.md)).

## What it does

- **Remembers.** Agents keep tasks and notes in a personal knowledge base, a private store of your notes and tasks that every session can search. When you ask something, the framework first looks up what is already known.
- **Delegates.** One agent, Ida, talks to you. She passes each request to helper agents, which follow a written workflow suited to the job.
- **Checks before it speaks.** By instruction (plus optional outbound enforcement via the standalone [`ida-hooks`](plugins/ida-hooks/README.md) plugin), replies pass the claim-checking service on their face for logical sufficiency, named sources, and rule compliance, while Ida checks coverage against what you asked. An agent may report what it did itself; anything it heard from another agent has to name its source.
- **Leaves a trail.** Sessions can be traced with OpenTelemetry, an open standard for recording what software did, so you can see afterwards how an answer was produced.

## How a reply is checked

Agents reach two outside services. Both are yours to run, and both addresses come from your own settings: nothing is built in.

- The **knowledge base server** holds tasks and notes. Agents use it through the Model Context Protocol (MCP), a standard way for an AI agent to call outside tools.
- The **claim-checking service** checks whether the claims in a draft reply are supported. It can be reached two ways: as an MCP tool that an agent calls, or directly over HTTP by the optional `ida-hooks` plugin.

```mermaid
flowchart TD
    User(["You"])
    Face["Face Ida (talks to you)"]
    Twin["Ida's twin (delegates & summarizes)"]
    Helpers["Helper agents (hand-offs via the twin)"]
    KB[("Knowledge base server")]
    Checker["Claim-checking service"]
    Hooks["Optional ida-hooks (PreToolUse / Stop)"]

    User -->|"asks a question"| Face
    Face -->|"assertion + verbatim request (+ hydrated KB)"| Twin
    Twin -->|"verify_claims(assertion + request)"| Checker
    Twin -->|"locks goal, delegates (routes hand-offs via twin)"| Helpers
    Helpers -->|"report back with sources"| Twin
    Twin <-->|"MCP: named-record reads"| KB
    Helpers <-->|"MCP: search and save tasks and notes"| KB
    Twin -->|"on receipt: verify_claims(verbatim report)"| Checker
    Twin -->|"Summary + Argument"| Face
    Face -->|"on receipt: verify_claims"| Checker
    Face -->|"outbound reply or send tool"| Hooks
    Hooks -->|"HTTP POST /adjudicate"| Checker
    Checker -->|"result, or reasons to revise"| Face
    Face -->|"verbatim Summary + own handle"| User
```

With the `ida` plugin, every reply passes two Idas, and each checks what she receives. Face Ida tells her twin what you want and attaches your exact words. The twin checks one against the other, hands the work to helper agents, and checks each report that comes back. She returns a short **Summary** and the **Argument** behind it. Face Ida checks both and passes the Summary on word for word, or sends it back.

If the claim check can't run, you still get the answer, plainly marked unchecked. Without the `ida` plugin, the agent you are talking to checks its own reply before sending it. All of this is by instruction. The [`ida` README](plugins/ida/README.md) has more.

| Checkpoint | Where it runs | What happens |
| :- | :- | :- |
| Face Ida hands the ask to her twin | The `ida` plugin | The twin checks it against your exact words before any work starts, and sends back a mismatch. |
| A helper agent reports back | The `ida` plugin | The twin checks each report before relying on it, and returns a weak one to its author. |
| The twin returns her Summary and Argument | The `ida` plugin | Face Ida checks both, then relays the Summary, fixes an obvious slip, or sends it back. |
| A user-facing reply or channel send tool is about to go out | The optional `ida-hooks` plugin (`Claude Code`, `agy`, `Cowork`) | When enabled with `HEARSAY_URL` set, `PreToolUse` (on known prose send tools, including `send_rich_message`) and root `Stop` post the outbound prose to `/adjudicate` first and block/refuse once on gaps or objections. |

The optional `ida-hooks` plugin reads the `HEARSAY_URL` environment variable (`SessionStart` warns visibly when unset). Neither `ida` nor `ida-telegram` reads `HEARSAY_URL`: Ida and her twin reach the service through the hearsay MCP server.

Agents hand back a conclusion and its justification and send a weak report back to its author rather than re-checking its facts. The check procedure is in [`hearsay`](plugins/crew/skills/hearsay/SKILL.md), the Argdown form is in [`argdown-toulmin`](plugins/crew/skills/argdown-toulmin/SKILL.md), and the full contract is in [`specs/enforcement/evidence-contract.md`](specs/enforcement/evidence-contract.md).

## The plugins

Each plugin installs on its own.

| Plugin | What it gives you |
| :- | :- |
| [`ida`](plugins/ida/README.md) | Ida (`ida`), the agent you talk to. She never answers directly: she sends her twin an assertion and your verbatim request, checks the twin's Summary and Argument on receipt with the claim-checking service, and relays the Summary verbatim or sends it back. Also your accommodations (`/rewrite`), which every main Claude Code session with the plugin follows when it writes to you, Ida or not, and `/nope` to redo an untrusted or hard-to-follow answer through a checked worker. |
| [`ida-hooks`](plugins/ida-hooks/README.md) | Optional, independently toggleable outbound claim-check hooks (`SessionStart`, `PreToolUse` on known prose send tools, and root `Stop`) calling `POST ${HEARSAY_URL}/adjudicate`. |
| [`crew`](plugins/crew/README.md) | Ida's helper agents (`james`, `pauli`, `bayard`), headless worker profiles (`worker`, `headless-bare`), universal axioms (`plugins/crew/rules/`), workflow orchestration skills and seed workflow templates (loaded into the knowledge base), knowledge base lookups on each prompt, and tracing. |
| [`tools`](plugins/tools/README.md) | On-demand skills for research tasks: data analysis, argument mapping, diagrams, peer review, PDF typesetting, and more. |
| [`ida-telegram`](plugins/ida-telegram/README.md) | Talk to Ida from Telegram, with the `telegram-ida` sender agent and a small web dashboard. Claude Code only. |
| [`telegram-group-channel`](plugins/telegram-group-channel/README.md) | Pushes events from a shared Telegram group into a local Claude Code session. Claude Code only. |

## Install

You need Claude Code or Antigravity. Docker is needed only if you want agents to run long jobs in throwaway containers.

```bash
# 1. Tell Claude Code where your knowledge base server is (must be named `pkb`):
claude mcp add --transport http --scope user pkb <your knowledge base server address>

# 2. Download the built plugins from the latest release and unpack them:
mkdir -p ~/academicOps-release && cd ~/academicOps-release
gh release download --repo nicsuzor/academicOps --pattern '*-claude.tar.gz'
for archive in *-claude.tar.gz; do tar -xzf "$archive"; done

# 3. Start Claude Code with the plugins you want:
claude --plugin-dir ~/academicOps-release/ida-claude --plugin-dir ~/academicOps-release/crew-claude --plugin-dir ~/academicOps-release/tools-claude --agent ida:ida
```

Every setting, including `HEARSAY_URL` and the tracing options, is listed in [`INSTALL.md`](INSTALL.md) (beta releases and `setup-ai-tools.sh` are the standard install path). For surfaces that do not load plugins (such as web or hosted chat clients), use the paste-ready instructions in [`SURFACE-INIT.md`](SURFACE-INIT.md).

## Where work runs

| Place | Used for | What it is |
| :- | :- | :- |
| In the conversation | Anything you need an answer to now | Ida and her helper agents, working in your current session. |
| In a container | Work that builds, tests, or measures on its own time | A throwaway polecat Docker container that runs one task. Nothing in it survives unless it is pushed to GitHub, saved through authorized PKB updates, or captured by the launcher's run record and session log. |

Dispatch boundaries, task placement (PKB vs GitHub Issues), and reconciliation are specified in [`specs/enforcement/task-contract.md`](specs/enforcement/task-contract.md) and [`specs/polecat/polecat-system.md`](specs/polecat/polecat-system.md).

## Tracing coverage

Which surfaces send OpenTelemetry traces to the trace store, and which should. _Works now_ is what the live trace store held for 27 December 2026 (UTC); _should it_ follows [`specs/observability/observability.md`](specs/observability/observability.md).

We don't routinely trace unattended sessions. Their tasks provide the oversight: we check at the boundaries, on what goes in (acceptance criteria) and what comes out (the hand-over, the pull request and the exit record), rather than watching each step. Bare polecat workers therefore run no plugins. Their transcripts are saved, so a run can still be looked into afterwards.

| Surface | Works now? | Can it? | Should it? | Gap |
| :- | :- | :- | :- | :- |
| Claude Code on your own machine (terminal and desktop Code tab) | Partly | Yes | Yes | Model calls, tools, tokens and cost arrive. Turn records, which carry the final reply, arrived for only some sessions. |
| Claude Code in the cloud (web, mobile, project threads) | Partly | Yes | Yes | Turns and tools arrive. Model calls, tokens and cost have been seen from headless cloud runs (28 December), not yet from a web, mobile or project session. |
| Antigravity (`agy`), interactive | Yes | Yes | Yes | None found. |
| Polecat crew containers | Yes | Yes | Yes | None found. They load plugins, so their unattended runs are traced too. |
| Polecat bare workers | No, exit record only | Yes | No | None, by design: they run no plugins, and we check their tasks at the boundaries. `agy` and Claude transcripts are saved to the sessions folder every 30 seconds and at exit. |
| Framework MCP servers | Partly | Yes | Yes | Calls arrive, but some servers' spans carry no `session.id`, so they can't be matched to the session that called them. |
| GitHub Actions (`claude.yml`) | Worked when last run (7 October 2026) | Yes | Yes | A real job's session reached the trace store then. No agent job has succeeded since, so later tracing changes are untested there. |
| Telegram channel | Not seen | Yes, through the Claude Code session that carries it | Yes | No Telegram-labelled spans found; untested. |
| Claude Cowork | Not seen | Yes, through the `crew` hooks | Yes | The hooks used to skip Cowork. That skip is gone, but no Cowork session has been confirmed since. |
| OpenClaw | Not seen | Yes, through its own [`diagnostics-otel`](https://docs.openclaw.ai/gateway/opentelemetry) plugin | Yes, if used | Untested. Whether it runs the `crew` hooks is unconfirmed. |
| claude.ai chat (web, desktop, mobile) | No | No | No | It loads no plugins or hooks. Anthropic's [own export](https://claude.com/docs/cowork/monitoring) sends events, not traces, and is for Team and Enterprise plans. Calls it makes to the framework MCP servers are still recorded by those servers. |

Setup for each surface is in [`INSTALL.md`](INSTALL.md#tracing-crew).

## Contributing

The source lives on the `dev` branch (`main` carries only the built distribution). Each release builds the plugins and attaches them to a [GitHub Release](https://github.com/nicsuzor/academicOps/releases). Setup, checks, and the pull request process are in [`CONTRIBUTING.md`](CONTRIBUTING.md); agent rules for working in this repository start at [`AGENTS.md`](AGENTS.md) and [`.agents/CORE.md`](.agents/CORE.md).

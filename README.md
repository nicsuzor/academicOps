# academicOps

You can hand work to AI agents without handing over your judgment.

academicOps is a set of plugins for [Claude Code](https://docs.anthropic.com/en/docs/agents-and-tools/claude-code/overview) and Antigravity, built for academic work. It gives a team of AI agents a shared memory, a small set of rules, and a habit of checking each other's claims before anything reaches you. The goals, design principles, and full list of what the framework comprises are in [`specs/VISION.md`](specs/VISION.md); all specifications and decision records are indexed in [`specs/README.md`](specs/README.md) (with the order of authority and where workflows, specs, and docs live in [`specs/meta/doc-taxonomy.md`](specs/meta/doc-taxonomy.md)).

## What it does

- **Remembers.** Agents keep tasks and notes in a personal knowledge base, a private store of your notes and tasks that every session can search. When you ask something, the framework first looks up what is already known.
- **Delegates.** One agent, Ida, talks to you. She passes each request to helper agents, which follow a written workflow suited to the job.
- **Checks before it speaks.** A reply is only sent once its claims have been checked against what you actually asked. An agent may report what it did itself; anything it heard from another agent has to name its source.
- **Leaves a trail.** Sessions can be traced with OpenTelemetry, an open standard for recording what software did, so you can see afterwards how an answer was produced.

## How a reply is checked

Agents reach two outside services. Both are yours to run, and both addresses come from your own settings: nothing is built in.

- The **knowledge base server** holds tasks and notes. Agents use it through the Model Context Protocol (MCP), a standard way for an AI agent to call outside tools.
- The **claim-checking service** checks whether the claims in a draft reply are supported. It can be reached two ways: as an MCP tool that an agent calls, or directly over HTTP by the `ida-telegram` plugin.

```mermaid
flowchart TD
    User(["You"])
    Face["Face Ida (talks to you)"]
    Twin["Ida's twin (delegates & summarizes)"]
    Helpers["Helper agents (no peer traffic)"]
    KB[("Knowledge base server")]
    Checker["Claim-checking service"]
    Telegram["Telegram tool: send_rich_message"]

    User -->|"asks a question"| Face
    Face -->|"assertion + verbatim request"| Twin
    Twin -->|"checks congruence, locks goal, delegates"| Helpers
    Helpers -->|"report back with sources"| Twin
    Twin <-->|"MCP: named-record reads"| KB
    Helpers <-->|"MCP: search and save tasks and notes"| KB
    Twin -->|"on receipt: verify_claims"| Checker
    Twin -->|"Summary + Argument"| Face
    Face -->|"on receipt: verify_claims"| Checker
    Face -->|"sends a Telegram message"| Telegram
    Telegram -->|"HTTP POST /adjudicate"| Checker
    Checker -->|"result, or reasons to revise"| Face
    Face -->|"verbatim Summary + own handle"| User
```

On Claude Code, Antigravity, and OpenClaw with the `ida` plugin, claim checking runs **on receipt** through two Idas rather than trusting any agent to check itself. Face Ida sends her twin an assertion of what should get done alongside your verbatim request. Her twin checks that assertion against your words, locks the goal and acceptance criteria, delegates directly (with no subagent-to-subagent traffic and no hearsay checks by other agents), calls `verify_claims` on receipt on every incoming worker message, and returns a **Summary** (written with `/rewrite`) and an **Argument**. Face Ida calls `verify_claims` on receipt on the full handback, checks that the Summary fits the Argument and meets `/rewrite`, and either relays the Summary verbatim (inserting only her own check handle) or sends it back. Single-agent sessions without the `ida` plugin still call `verify_claims` before sending. Nothing enforces the agent checks mechanically: they are instructions.

| Checkpoint | Where it runs | What happens |
| :- | :- | :- |
| A worker message returns to Ida's twin | The `ida` plugin, Claude Code, Antigravity, and OpenClaw | The twin calls `verify_claims` on receipt before relying on the report or passing it on; failing reports go back to their author. |
| The twin returns Summary + Argument to face Ida | The `ida` plugin, Claude Code, Antigravity, and OpenClaw | Face Ida calls `verify_claims` on receipt on both together, checks `/rewrite` quality, and relays the Summary verbatim or sends it back. |
| A Telegram message is about to go out | The `ida-telegram` plugin | As a mechanical transport backstop, the message is posted to the service at `/adjudicate` first and sent only on a clean result. |

The Telegram check reads the `HEARSAY_URL` environment variable (required for `send_rich_message`; fails visibly if unset). The `ida` plugin does not read it: Ida and her twin reach the service through the hearsay MCP server.

Agents hand back a conclusion and its justification and send a weak report back to its author rather than re-checking its facts. The check procedure is in [`hearsay`](plugins/crew/skills/hearsay/SKILL.md), the Argdown form is in [`argdown-toulmin`](plugins/crew/skills/argdown-toulmin/SKILL.md), and the full contract is in [`specs/enforcement/evidence-contract.md`](specs/enforcement/evidence-contract.md).

## The plugins

Each plugin installs on its own.

| Plugin | What it gives you |
| :- | :- |
| [`ida`](plugins/ida/README.md) | Ida (`ida`), the agent you talk to. She never answers directly: she sends her twin an assertion and your verbatim request, checks the twin's Summary and Argument on receipt with the claim-checking service, and relays the Summary verbatim or sends it back. Also your accommodations (`/rewrite`). |
| [`crew`](plugins/crew/README.md) | Ida's helper agents (`james`, `pauli`, `bayard`, `worker`, `headless-bare`), universal axioms (`plugins/crew/rules/`), workflow orchestration skills and seed workflow templates (loaded into the knowledge base), knowledge base lookups on each prompt, and tracing. |
| [`tools`](plugins/tools/README.md) | On-demand skills for research tasks: data analysis, argument mapping, diagrams, peer review, PDF typesetting, and more. |
| [`ida-telegram`](plugins/ida-telegram/README.md) | Talk to Ida from Telegram, with the `telegram-ida` sender agent and a small web dashboard. Claude Code only. |
| [`telegram-group-channel`](plugins/telegram-group-channel/README.md) | Pushes events from a shared Telegram group into a local Claude Code session. Claude Code only. |

## Install

You need Claude Code or Antigravity. Docker is needed only if you want agents to run long jobs in throwaway containers.

```bash
# 1. Tell Claude Code where your knowledge base server is:
claude mcp add --transport http --scope user services <your knowledge base server address>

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
| In a container | Work that builds, tests, or measures on its own time | A throwaway polecat Docker container that runs one task. Nothing in it survives unless it is pushed to GitHub or captured by the launcher's run record. |

Dispatch boundaries, task placement (PKB vs GitHub Issues), and reconciliation are specified in [`specs/enforcement/task-contract.md`](specs/enforcement/task-contract.md) and [`specs/polecat/polecat-system.md`](specs/polecat/polecat-system.md).

## Contributing

The source lives on the `dev` branch (`main` carries only the built distribution). Each release builds the plugins and attaches them to a [GitHub Release](https://github.com/nicsuzor/academicOps/releases). Setup, checks, and the pull request process are in [`CONTRIBUTING.md`](CONTRIBUTING.md); agent rules for working in this repository start at [`AGENTS.md`](AGENTS.md) and [`.agents/CORE.md`](.agents/CORE.md).

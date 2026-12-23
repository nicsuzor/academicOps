# academicOps

You can hand work to AI agents without handing over your judgment.

academicOps is a set of plugins for [Claude Code](https://docs.anthropic.com/en/docs/agents-and-tools/claude-code/overview) and Antigravity, built for academic work. It gives a team of AI agents a shared memory, a small set of rules, and a habit of checking each other's claims before anything reaches you. The goals and design principles are in [`specs/VISION.md`](specs/VISION.md).

## What it does

- **Remembers.** Agents keep tasks and notes in a personal knowledge base, a private store of your notes and tasks that every session can search. When you ask something, the framework first looks up what is already known.
- **Delegates.** One agent, Ida, talks to you. She passes each request to helper agents, which follow a written workflow suited to the job.
- **Checks before it speaks.** A reply is only sent once its claims have been checked against what you actually asked. An agent may report what it did itself; anything it heard from another agent has to name its source.
- **Leaves a trail.** Sessions can be traced with OpenTelemetry, an open standard for recording what software did, so you can see afterwards how an answer was produced.

## How a reply is checked

Agents reach two outside services. Both are yours to run, and both addresses come from your own settings: nothing is built in.

- The **knowledge base server** holds tasks and notes. Agents use it through the Model Context Protocol (MCP), a standard way for an AI agent to call outside tools.
- The **claim-checking service** reads a draft reply alongside your original question and decides whether the reply is supported. It can be reached two ways: as an MCP tool that an agent calls, or directly over HTTP by the plugins themselves.

```mermaid
flowchart TD
    User(["You"])
    Agent["Ida, the agent you talk to"]
    Helpers["Helper agents"]
    KB[("Knowledge base server")]
    Checker["Claim-checking service"]
    Telegram["Telegram tool: send_rich_message"]

    User -->|"asks a question"| Agent
    Agent -->|"hands over the work"| Helpers
    Helpers -->|"report back with sources"| Agent
    Agent <-->|"MCP: search and save tasks and notes"| KB
    Helpers <-->|"MCP: search and save tasks and notes"| KB
    Agent -->|"MCP: verify_claims"| Checker
    Agent -->|"sends a Telegram message"| Telegram
    Telegram -->|"HTTP POST /adjudicate"| Checker
    Checker -->|"result, or reasons to revise"| Agent
    Agent -->|"checked reply"| User
```

On Claude Code, Ida's twin calls the `verify_claims` MCP tool with your question and its full cited answer, and passes the result to Ida word for word. Nothing enforces this mechanically: it is an instruction, and Ida sends back any reply that arrives without a check.

| Checkpoint | Where it runs | What happens |
| :- | :- | :- |
| Ida's twin has an answer | The `ida` plugin, Claude Code | The twin calls `verify_claims` on its answer. If the service objects, the twin revises or says plainly what it cannot support. |
| A Telegram message is about to go out | The `ida-telegram` plugin | The message is posted to the service at `/adjudicate` first. It is sent only if the service passes it. |

The Telegram check is switched on by setting the `HEARSAY_URL` environment variable to the address of your claim-checking service. The `ida` plugin does not read it: the twin reaches the service through the hearsay MCP server.

Agents hand work back in readable Argdown and send a weak report back to its author rather than re-checking its facts. The grammar is in the [`argdown-toulmin`](plugins/crew/skills/argdown-toulmin/SKILL.md) skill, and the full contract is in [`specs/enforcement/evidence-contract.md`](specs/enforcement/evidence-contract.md).

## The plugins

Each plugin installs on its own.

| Plugin | What it gives you |
| :- | :- |
| [`ida`](plugins/ida) | Ida, the agent you talk to. She never answers directly: her twin does the work and checks its answer with the claim-checking service, and Ida drafts and checks the executive summary. Also your accommodations. |
| [`crew`](plugins/crew/README.md) | Ida's helpers, the shared rules they follow, workflows for planning and reviewing work, knowledge base lookups on each prompt, and tracing. |
| [`tools`](plugins/tools) | Skills for research tasks: data analysis, argument mapping, diagrams, peer review, PDF typesetting, and more. |
| [`ida-telegram`](plugins/ida-telegram/README.md) | Talk to Ida from Telegram, with a small web dashboard. Claude Code only. |
| [`telegram-group-channel`](plugins/telegram-group-channel) | Pushes events from a shared Telegram group into a local Claude Code session. Claude Code only. |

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
| In a container | Work that builds, tests, or measures on its own time | A throwaway Docker container that runs one task. Nothing in it survives unless it is saved to GitHub or the knowledge base. |

## Contributing

The source lives on the `dev` branch (`main` carries only the built distribution). Each release builds the plugins and attaches them to a [GitHub Release](https://github.com/nicsuzor/academicOps/releases). Setup, checks, and the pull request process are in [`CONTRIBUTING.md`](CONTRIBUTING.md).

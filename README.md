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
    Face["Face Ida (talks to you & writes Summary)"]
    Twin["Ida's twin (delegates & returns Argument)"]
    Helpers["Helper agents (hand-offs via the twin)"]
    SCheck["Summary check (telegram-ida on Telegram / summary-checker on console)"]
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
    Twin -->|"full cited Argument"| Face
    Face -->|"on receipt: verify_claims(Argument); writes /rewrite Summary"| Checker
    Face -->|"Summary (message) + Argument + request"| SCheck
    SCheck -->|"verify_claims(Summary + Argument) + fairness & succinctness"| Checker
    SCheck -->|"defects: revise or report failure (no loop)"| Face
    SCheck -->|"pass: post only message (Telegram) or return PASS (console)"| Hooks
    Hooks -->|"when enabled: HTTP POST /adjudicate"| Checker
    Hooks -->|"passed Summary"| User
```

On Claude Code, Antigravity, and OpenClaw with the `ida` plugin, claim checking runs **on receipt** through two Idas and an independent summary check rather than trusting any agent to check itself. Face Ida keeps one twin per user message or subject (keeping a multi-topic message in one twin for parallel crew fan-out, launching a fresh twin for each new unrelated turn, and routing same-subject follow-ups and stray non-user inputs to the holding twin via the agent messaging or resume tool) and sends a lean assertion alongside your verbatim request and any hydrated knowledge-base context.

Her twin completes any prerequisite MCP-instruction or tool-schema lookup required to invoke `verify_claims`, runs a congruence-only `verify_claims` check on its own and reads the assertion before locking goal/criteria or starting subject work (including reading already-named orienting records or delegating), handles unresolved ambiguity in two plain-prose steps (returning an internal congruence rejection before `pauli` checks the knowledge base, and a declarative **Argument** for face Ida to check and summarize if ambiguity remains after `pauli`'s checked reply), launches in-session subagents in the foreground on blocking harnesses, fans independent topics out concurrently while running dependent peer hand-offs sequentially through herself, and waits silently until every in-session subagent she started or messaged has replied and passed verbatim receipt checking covering delegated-ask and delegated-role fidelity before handing straight back (never covering dispatched container workers). She then returns her full cited **Argument** (with plain-language names for every cited ID, bounds, caveats, standing labels, actor attribution, requested verbatim review verdicts, and clean `hearsay-<8hex>` handles -- no drafted summary) to face Ida. Face Ida runs `verify_claims` verbatim on the **Argument** on receipt, reloads `/rewrite` fresh via tool, writes the user-facing **Summary** herself, and sends **Summary** plus **Argument** through a **separate non-author summary check**: on Telegram, `telegram-ida` receives the justification alongside the message arguments, checks send authorization, fairness to the justification, succinctness, formatting/routing, and collapsed `<details>` folds, and posts **only the message**, and **only if it passes**; on the console, a fresh `summary-checker` checks **Summary** plus **Argument** for fairness (`verify_claims` when available) and succinctness/cold-readability under `/rewrite` before face Ida delivers the passed **Summary**. If a summary keeps failing across revision rounds without converging, face Ida stops looping and reports the failure and exact unresolved defects to you. When the claim-checking tool can't run (broken, unreachable, timed out, or incomplete lenses after one retry, or no check tool is available), the chain still checks congruence, fairness, and succinctness by reading and delivers the answer clearly marked unchecked, with the tool's error verbatim or a statement that no check tool is available (and no clean check handle). Single-agent sessions without the `ida` plugin still call `verify_claims` before sending. Nothing in `ida` enforces the agent checks mechanically: they are instructions.

| Checkpoint | Where it runs | What happens |
| :- | :- | :- |
| Face Ida hands an assertion down to her twin | The `ida` plugin, Claude Code, Antigravity, and OpenClaw | After any prerequisite `verify_claims` MCP-instruction or tool-schema lookup, the twin checks the assertion against your verbatim request with `verify_claims` on its own and by reading before starting subject work (including orienting reads); returns an internal rejection for mismatches or pre-`pauli` ambiguity (and a declarative **Argument** for face Ida to check and summarize if ambiguity remains after `pauli`'s checked reply). |
| A subagent message returns to Ida's twin | The `ida` plugin, Claude Code, Antigravity, and OpenClaw | The twin waits for every in-session subagent she started or messaged (never dispatched container workers) to reply and calls `verify_claims` on each verbatim report on receipt while checking delegated-ask and delegated-role fidelity before relying on it or handing back; failing or out-of-scope reports return via a synchronous foreground call on blocking harnesses or the agent messaging tool with a silent wait on asynchronous harnesses. |
| The twin returns its full Argument to face Ida | The `ida` plugin, Claude Code, Antigravity, and OpenClaw | Face Ida calls `verify_claims` verbatim on the **Argument** on receipt (rejecting incomplete or objected handbacks back to the twin), then reloads `/rewrite` fresh and writes the user-facing **Summary** herself. |
| Separate check of face Ida's Summary against Argument | `ida-telegram` (`telegram-ida`) on Telegram; `ida` (`summary-checker`) on console surfaces | Confirms the **Summary** is fair to the **Argument** (via `verify_claims` on both together when available) and succinct and cold-readable enough under `/rewrite`. On Telegram, `telegram-ida` receives the justification with the message and posts **only the message**, and **only if it passes**; on the console, `summary-checker` must return `PASS` before face Ida delivers the **Summary**. Persistent failures are reported to you rather than looped. |
| A user-facing reply or channel send tool is about to go out | The optional `ida-hooks` plugin (Claude Code and `agy`, disabled by default in crew deployments) | When enabled with `HEARSAY_URL` set, `PreToolUse` (on known prose send tools, including `send_rich_message`) and root `Stop` post the outbound prose to `/adjudicate` first and block/refuse once on gaps or objections. |

The optional `ida-hooks` plugin reads the `HEARSAY_URL` environment variable (`SessionStart` warns visibly when unset). Neither `ida` nor `ida-telegram` reads `HEARSAY_URL`: Ida and her twin reach the service through the hearsay MCP server.

Agents hand back a conclusion and its justification and send a weak report back to its author rather than re-checking its facts. The check procedure is in [`hearsay`](plugins/crew/skills/hearsay/SKILL.md), the Argdown form is in [`argdown-toulmin`](plugins/crew/skills/argdown-toulmin/SKILL.md), and the full contract is in [`specs/enforcement/evidence-contract.md`](specs/enforcement/evidence-contract.md).

## The plugins

Each plugin installs on its own.

| Plugin | What it gives you |
| :- | :- |
| [`ida`](plugins/ida/README.md) | Ida (`ida`), the agent you talk to, plus `summary-checker` for console replies. Ida never answers directly: she sends her twin an assertion and your verbatim request, checks the twin's returned Argument on receipt with the claim-checking service, writes the user-facing Summary herself under `/rewrite`, and runs a separate check (`telegram-ida` on Telegram or `summary-checker` on the console) to confirm the Summary is fair and succinct before you see it (reporting persistent failures rather than looping). Also your accommodations (`/rewrite`), which every main Claude Code session with the plugin follows when it writes to you, Ida or not, and `/nope` to redo an untrusted or hard-to-follow answer through a checked worker. |
| [`ida-hooks`](plugins/ida-hooks/README.md) | Optional, independently toggleable outbound claim-check hooks (`SessionStart`, `PreToolUse` on known prose send tools, and root `Stop`) calling `POST ${HEARSAY_URL}/adjudicate` (disabled by default in crew deployments). |
| [`crew`](plugins/crew/README.md) | Ida's helper agents (`james`, `pauli`, `bayard`), headless worker profiles (`worker`, `headless-bare`), universal axioms (`plugins/crew/rules/`), workflow orchestration skills and seed workflow templates (loaded into the knowledge base), knowledge base lookups on each prompt, and tracing. |
| [`tools`](plugins/tools/README.md) | On-demand skills for research tasks: data analysis, argument mapping, diagrams, peer review, PDF typesetting, and more. |
| [`ida-telegram`](plugins/ida-telegram/README.md) | Talk to Ida from Telegram, with the `telegram-ida` sender and summary-checking agent (receiving the justification with the message and posting only the message if it passes) and a small web dashboard. Claude Code only. |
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

# 3. Copy crew's rules, because Claude Code doesn't load them from the plugin
#    (on your own machine; for the cloud, see below):
rm -rf ~/.claude/rules/aops/crew && mkdir -p ~/.claude/rules/aops/crew && cp ~/academicOps-release/crew-claude/rules/*.md ~/.claude/rules/aops/crew/

# 4. Start Claude Code with the plugins you want:
claude --plugin-dir ~/academicOps-release/ida-claude --plugin-dir ~/academicOps-release/crew-claude --plugin-dir ~/academicOps-release/tools-claude --agent ida:ida
```

In Claude Code cloud and Projects, put this in the environment's setup script instead:

```bash
curl -fsSL https://github.com/nicsuzor/academicOps/releases/latest/download/crew-claude.tar.gz | tar -xz -C /tmp && mkdir -p ~/.claude/rules/aops && rm -rf ~/.claude/rules/aops/crew && cp -r /tmp/crew-claude/rules ~/.claude/rules/aops/crew
```

Every setting, including `HEARSAY_URL` and the tracing options, is listed in [`INSTALL.md`](INSTALL.md) (beta releases and `setup-ai-tools.sh` are the standard install path). For surfaces that do not load plugins (such as web or hosted chat clients), use the paste-ready instructions in [`SURFACE-INIT.md`](SURFACE-INIT.md).

## Supported surfaces

- **Claude**: Claude Code (terminal, IDE extensions, desktop Code tab), Claude Code cloud, Projects, and Duet.
- **Antigravity**: `agy` on your own machine. Its cloud service, [Remote Agents](https://antigravity.google/docs/remote-agents), is not supported, because it installs plugins only from Google's Marketplace.

|  | Claude Code | Claude Code cloud | Projects | Duet | `agy` | `agy` Remote Agents (not supported) |
| :- | :- | :- | :- | :- | :- | :- |
| **Runs on** | Your machine | Anthropic's cloud, or your own runners | Cloud sessions, or your machine through Remote Control | Its own cloud computer | Your machine | Google's cloud |
| **Works with your computer off** | No | Yes | Yes, for cloud threads | Yes | No | Yes |
| **How plugins get there** | Release archive or marketplace | [Added to your claude.ai account](https://code.claude.com/docs/en/plugins/install) | [Added to your claude.ai account](https://code.claude.com/docs/en/claude-projects) | [Plugins supported](https://support.claude.com/en/articles/17631495-get-started-with-claude-duet); which parts load is not documented | Release archive | Google Marketplace only |
| **Skills** | Yes | Yes | Yes | Yes | Yes | Only those committed to an attached repository, or uploaded by hand |
| **Helper agents** | Yes | Yes | Yes | Unknown | Yes | Unknown |
| **Knowledge base (`pkb`) connection** | `claude mcp add` | claude.ai connector | claude.ai connector | claude.ai connector | `agy` MCP settings | Unknown; servers set up on your machine don't carry over |
| **Settings for hooks** | Plugin settings (`/plugin configure`), or your shell | [Cloud environment](https://code.claude.com/docs/en/cloud-environments) variables | The project's cloud environment variables | Unknown | Your shell | Environment settings |
| **Environment's setup script** | None; you set up the machine yourself | [Runs before Claude starts](https://code.claude.com/docs/en/cloud-environments#setup-scripts); later sessions usually reuse a saved copy of what it installed | Threads: [yes](https://code.claude.com/docs/en/claude-projects), often as a saved copy. Coordinator (the project chat): **no** | Unknown | None; you set up the machine yourself | Unknown |
| **Hooks from the repository's own Claude settings** | Yes | Only in a session with one repository | [No](https://code.claude.com/docs/en/claude-projects), in cloud threads | Unknown | No; `agy` has its own hooks file | Unknown |
| **Telegram plugins** | Yes | Untested | Untested | Untested | No | No |
| **Live tracing** | Partly: some sessions lack turn records, which carry the final reply | Partly: turns and tools arrive; model calls, tokens and cost have been seen from headless cloud runs, not yet from a web or mobile session | Threads: yes. Coordinator: turns and tools only, because its hooks can't reach a transcript to read model calls and tokens from | Unknown | Yes | No |

### Hooks, rules and instructions

What gets injected into an agent's context, using general locations:

| What | Claude Code | Claude Code cloud | Projects (cloud threads) | Projects (coordinator) | Duet | `agy` | `agy` Remote Agents (not supported) | Gemini app (no plugins) |
| :- | :- | :- | :- | :- | :- | :- | :- | :- |
| **Plugin `SessionStart` hook** | Yes: session banner, `plugins/crew/CORE.md`, `<repo>/.agents/CORE.md` | Yes: session banner, `plugins/crew/CORE.md`; `<repo>/.agents/CORE.md` only in single-repo sessions | Yes: same as Claude Code cloud | Startup hooks ran; `plugins/crew/CORE.md` not checked; no `<repo>/.agents/CORE.md` (no checkout) | Unknown (`CORE.md` files if crew's hook runs) | Yes: session banner, `plugins/crew/CORE.md`, `<repo>/.agents/CORE.md` (if present) | Unknown | No |
| **Plugin per-turn & lifecycle hooks** | Yes (`UserPromptSubmit`: PKB search results; plus tool, subagent, stop, tracing) | Yes (`UserPromptSubmit`, tool, subagent, stop, tracing) | Yes | Tracing sends turns and tools; others not checked | Unknown | Yes, fewer events (`PreInvocation`: PKB search results; no subagent start/stop) | Unknown | No |
| **Plugin rules** (`plugins/*/rules/*.md`) | Not loaded from plugin; copy to `~/.claude/rules/aops/crew/` | Only if setup script copies them to `~/.claude/rules/aops/crew/` | Same as Claude Code cloud | Not copied (setup script does not run here) | Unknown | Yes: loaded directly from `plugins/*/rules/*.md` | Unknown | No |
| **Project rules** | `<repo>/.claude/rules/*.md` | `<repo>/.claude/rules/*.md` | `<repo>/.claude/rules/*.md` from every attached repo | None in checked project (no checkout) | Unknown | `<repo>/.agents/rules/*.md` | Unknown | No |
| **Personal rules** | `~/.claude/rules/*.md` | `~/.claude/rules/*.md` (if setup script writes them) | Same as Claude Code cloud | None from setup script; other sources not checked | Unknown | `~/.gemini/config/rules/*.md` | Unknown | No |
| **Project instructions** | `CLAUDE.md`, or `AGENTS.md` where there is none | Every repo's `CLAUDE.md`; `AGENTS.md` (where no `CLAUDE.md`) only in single-repo sessions | Same as Claude Code cloud, plus project instructions and memory | No repo files (no checkout); project instructions and memory not checked | Unknown | `<repo>/AGENTS.md` and `GEMINI.md` | `AGENTS.md` and `GEMINI.md` | No |
| **Personal instructions** | `~/.claude/CLAUDE.md`; claude.ai preferences unknown | `~/.claude/CLAUDE.md` (if setup script writes it); claude.ai preferences unknown | **claude.ai preferences**; `~/.claude/CLAUDE.md` (if setup script writes it) | No `~/.claude/CLAUDE.md` from setup script; claude.ai preferences not checked | **claude.ai preferences**, probably ([account settings](https://support.claude.com/en/articles/17631495-get-started-with-claude-duet)) | `AGENTS.md` and `GEMINI.md` in `~/.gemini/` and `~/.gemini/config/`; never claude.ai preferences | `AGENTS.md` and `GEMINI.md` in `~/.gemini/`; never claude.ai preferences | Only what you paste |
| **Plugin skills & agents** (index) | `plugins/*/skills/*/SKILL.md` and `plugins/*/agents/*.md` | Same as Claude Code | Same as Claude Code | Same as Claude Code | Skills: yes; agents: unknown | `plugins/*/skills/*/SKILL.md` and `plugins/*/agents/*.md` (name, path, description only; bodies not loaded) | Skills only if in attached repo or uploaded; agents: unknown | No |
| **MCP servers** (`pkb`, `hearsay`) | Server instructions and tool schemas via `claude mcp add` (`pkb`, `hearsay`) | Same via claude.ai connector | Same via claude.ai connector | Same via claude.ai connector | Same via claude.ai connector | Listed with `instructions.md` pointer and lazy tool schemas under `<mcp>/pkb/` (`pkb_*`, `hearsay_*`, `portal_*`) | Unknown; local MCP config does not carry over | No |
| **`SURFACE-INIT.md` overlap with claude.ai preferences?** | Not needed: plugins load | Not needed: plugins load | Not needed: plugins load. Pasted into project instructions, **yes** | Not checked | **Probably yes**, wherever the two cover the same thing | No, and not needed: plugins load | No | No |

- **claude.ai preferences** are the account-wide "Instructions for Claude" in your claude.ai settings.
- **Both `CORE.md` files** are crew's own and the repository's `.agents/CORE.md`.
- **Crew's rules** ship inside the plugin. `agy` loads them from there; Claude does not, so [copy them to the personal folder](INSTALL.md#from-the-release-channel).
- **Projects, setup script** (checked 28 December 2026, one project): the platform reports that the project chat's container runs no environment's setup script, and its startup log agrees. It had no managed settings and no `~/.claude/settings.json`. A thread in the same project had the script's rules and managed settings from a saved copy made about 11 hours earlier.
- **`SURFACE-INIT.md`** is for surfaces that load no plugins. Where claude.ai preferences already apply, paste only what they leave out; elsewhere, paste all of it.

What each hook event can do on each client is in [`specs/agents/hook-enforcement-surface.md`](specs/agents/hook-enforcement-surface.md).

## Where work runs

| Place | Used for | What it is |
| :- | :- | :- |
| In the conversation | Anything you need an answer to now | Ida and her helper agents, working in your current session. |
| In a container | Work that builds, tests, or measures on its own time | A throwaway polecat Docker container that runs one task. Nothing in it survives unless it is pushed to GitHub, saved through authorized PKB updates, or captured by the launcher's run record and session log. |

Dispatch boundaries, task placement (PKB vs GitHub Issues), and reconciliation are specified in [`specs/enforcement/task-contract.md`](specs/enforcement/task-contract.md) and [`specs/polecat/polecat-system.md`](specs/polecat/polecat-system.md).

## Tracing coverage

The [supported surfaces](#supported-surfaces) should all send OpenTelemetry traces, and the matrix says which do. This table covers everything else that could send them. Tracing requirements are in [`specs/observability/observability.md`](specs/observability/observability.md).

We don't routinely trace unattended sessions. Their tasks provide the oversight: we check at the boundaries, on what goes in (acceptance criteria) and what comes out (the hand-over, the pull request and the exit record), rather than watching each step. Bare polecat workers therefore run no plugins. Their transcripts are saved, so a run can still be looked into afterwards.

| Source | Works now? | Can it? | Should it? | Gap |
| :- | :- | :- | :- | :- |
| Polecat crew containers | Yes | Yes | Yes | None found. They load plugins, so their unattended runs are traced too. |
| Polecat bare workers | No, exit record only | Yes | No | None, by design: they run no plugins, and we check their tasks at the boundaries. `agy` and Claude transcripts are saved to the sessions folder every 30 seconds and at exit. |
| Framework MCP servers | Partly | Yes | Yes | Calls arrive, but some servers' spans carry no `session.id`, so they can't be matched to the session that called them. |
| GitHub Actions (`claude.yml`) | Untested | Yes | Yes | Not yet tested on the current version. |
| Telegram channel | Not seen | Yes, through the Claude Code session that carries it | Yes | Untested. |
| OpenClaw | Not seen | Yes, through its own [`diagnostics-otel`](https://docs.openclaw.ai/gateway/opentelemetry) plugin | Yes, if used | Untested. Whether it runs the `crew` hooks is unconfirmed. |

Setup for each surface is in [`INSTALL.md`](INSTALL.md#tracing-crew).

## Contributing

The source lives on the `dev` branch (`main` carries only the built distribution). Each release builds the plugins and attaches them to a [GitHub Release](https://github.com/nicsuzor/academicOps/releases). Setup, checks, and the pull request process are in [`CONTRIBUTING.md`](CONTRIBUTING.md); agent rules for working in this repository start at [`AGENTS.md`](AGENTS.md) and [`.agents/CORE.md`](.agents/CORE.md).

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
    Face["Ida (runs /reify, checks Argument & writes Summary)"]
    Twin["Ida's twin (checks hand-off, executes & returns Argument)"]
    SCheck["Summary checker (non-Ida; checks via /hearsay & sends)"]
    KB[("Knowledge base server")]
    Checker["Claim-checking service"]
    Hooks["Optional ida-hooks (PreToolUse / Stop)"]

    User -->|"asks a question"| Face
    Face -->|"task + acceptance criteria (+ omissions) + verbatim ask as evidence"| Twin
    Twin -->|"on receipt: verify_claims(MCP)"| Checker
    Twin <-->|"MCP: search, tasks, and notes"| KB
    Twin -->|"on receipt of subagents: verify_claims(MCP); returns Argument"| Checker
    Twin -->|"full cited Argument"| Face
    Face -->|"on receipt: verify_claims(MCP) on Argument; writes /rewrite Summary"| Checker
    Face -->|"Summary + ask + checked Argument"| SCheck
    SCheck -->|"internal check via /hearsay & /rewrite (conciseness & fairness)"| SCheck
    SCheck -->|"defects: revise or report failure (no loop)"| Face
    SCheck -->|"pass: deliver or post message only"| Hooks
    Hooks -->|"when enabled: HTTP POST /adjudicate"| Checker
    Hooks -->|"passed Summary"| User
```

Ida runs `/reify` and sends her **twin** a task description and acceptance criteria (noting anything left out and why), plus your verbatim request strictly as _evidence_ that the task is faithful and does not exceed authority. Every Ida (both Ida and her twin) runs the hearsay MCP tool (`verify_claims`) verbatim on every incoming agent message (Ida's hand-off to twin, subagent results to twin, twin's **Argument** to Ida). Ida writes the user-facing **Summary** herself under `/rewrite`, and a separate non-Ida summary checker (`summary-checker` on console, or a channel sender/checker such as `telegram-ida` on Telegram) checks internally via `/hearsay` and `/rewrite` that the **Summary** is concise and fair given the ask and twin's checked verdict before you see it. Tool-call results -- including a sender's post acknowledgement -- are not agent messages and are not hearsay-checked. Persistent failures are reported rather than looped, unchecked outages are marked verbatim, and agents assume tools work unless told otherwise.

Single-agent sessions without the `ida` plugin still call `verify_claims` before sending. Nothing in `ida` enforces the checks mechanically: they are instructions.

| Checkpoint | Where it runs | What happens |
| :- | :- | :- |
| Ida hands task requirements + verbatim ask down to her twin | The `ida` plugin, Claude Code, Antigravity, and OpenClaw | Ida runs `/reify` and passes task description, acceptance criteria, any omissions and why, plus your verbatim request as _evidence_. On receipt, her twin calls `verify_claims` (MCP) verbatim before starting work (and on every incoming subagent message). |
| Twin returns its result (`Argument`) to Ida | The `ida` plugin, Claude Code, Antigravity, and OpenClaw | Ida calls `verify_claims` (MCP) verbatim on twin's result on receipt (accept, fix an obvious uncontroversial error and re-check, or reject back to twin), then loads `/rewrite` fresh and writes the user-facing **Summary** herself. |
| Summary checker verifies conciseness and fairness internally | `ida` (`summary-checker`) on console; channel sender/checker (e.g. `ida-telegram:telegram-ida`) on chat channels | Non-Ida checker loads `/hearsay` and `/rewrite` fresh to verify the **Summary** is concise and fair given the ask and twin's checked verdict (no MCP `verify_claims` call needed). If it passes, delivers or posts **only the message** (its returned send acknowledgement is a tool call result, not hearsay-checked). Persistent failures are reported rather than looped. |
| A user-facing reply or channel send tool is about to go out | The optional `ida-hooks` plugin (Claude Code and `agy`, disabled by default in crew deployments) | When enabled with `HEARSAY_URL` set, `PreToolUse` (on known prose send tools, including `send_rich_message`) and root `Stop` post the outbound prose to `/adjudicate` first and block/refuse once on gaps or objections. |

The optional `ida-hooks` plugin reads the `HEARSAY_URL` environment variable (`SessionStart` warns visibly when unset). Neither `ida` nor `ida-telegram` reads `HEARSAY_URL`: Ida and her twin reach the service through the hearsay MCP server.

Agents hand back a conclusion and its justification and send a weak report back to its author rather than re-checking its facts. The check procedure is in [`hearsay`](plugins/crew/skills/hearsay/SKILL.md), the Argdown form is in [`argdown-toulmin`](plugins/crew/skills/argdown-toulmin/SKILL.md), and the full contract is in [`specs/enforcement/evidence-contract.md`](specs/enforcement/evidence-contract.md).

## The plugins

Each plugin installs on its own.

| Plugin | What it gives you |
| :- | :- |
| [`ida`](plugins/ida/README.md) | Ida (`ida`), the user-facing agent (and her `twin`), plus non-Ida `summary-checker`. Ida runs `/reify` and sends task requirements plus the verbatim ask (as evidence) to her twin; both Idas run `verify_claims` (MCP) on every incoming agent message; Ida writes the **Summary** under `/rewrite`; and `summary-checker` (or a channel sender such as `telegram-ida`) verifies conciseness and fairness internally via `/hearsay` + `/rewrite` before delivery. Also `/rewrite` (loaded as an output style in main Claude Code sessions) and `/nope`. |
| [`ida-hooks`](plugins/ida-hooks/README.md) | Optional, independently toggleable outbound claim-check hooks (`SessionStart`, `PreToolUse` on known prose send tools, and root `Stop`) calling `POST ${HEARSAY_URL}/adjudicate` (disabled by default in crew deployments). |
| [`crew`](plugins/crew/README.md) | Universal rules (`plugins/crew/rules/`), workflow orchestration skills and seed workflow templates (loaded into the knowledge base), knowledge base lookups on each prompt, and tracing. |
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

- **Claude**: Claude Code (local CLI, IDE extensions, desktop Code tab, and local crew containers), Claude Code cloud, Projects, and Duet.
- **Antigravity**: `agy` (local CLI, Antigravity GUI, and local crew containers). Its cloud service, [Remote Agents](https://antigravity.google/docs/remote-agents), is not supported, because it installs plugins only from Google's Marketplace.
- **Local containers vs cloud containers**: Local **crew containers** run on Docker hosts you control (full plugins, SSH, and your own OAuth/gateway provisioning). Hosted cloud surfaces run in containers you do not control (web/mobile access only, connector- and proxy-provisioned). Disposable bare polecat workers are covered under [Where work runs](#where-work-runs).

| Surface | Runs on & availability | Access provisioned (in and out) | Plugins, skills & helper agents | Settings, setup script & repo hooks | Live tracing |
| :- | :- | :- | :- | :- | :- |
| **Local crew containers** _(containers you control -- `claude` & `agy`)_ | **You control** (persistent Docker container on your always-on host). Works with your laptop off while the container host stays up. | **In:** SSH works on all crew containers (shell/`tmux`, port forwarding; **Antigravity GUI** and **VS Code** confirmed working); messaging Claude instances in crew containers works because they use your OAuth keys; Telegram (`ida-telegram` + dashboard) on designated Claude crew containers; local CLI or MCP launcher.<br>**Out:** Mounted Claude OAuth config and staged read-only Google OAuth for models (no API keys); discrete gateway service-token env vars (`CF_ACCESS_CLIENT_ID` / `CF_ACCESS_CLIENT_SECRET`) for PKB, `hearsay`, and external MCP portals (or internal container-network URLs); scoped bot GitHub token (`AOPS_BOT_GH_TOKEN`) over HTTPS with personal SSH/agent isolated out; explicit agent-free SSH keys and service accounts only where configured; no host Docker socket. | Baked read-only release build in the image (`claude` and `agy`); skills & helper agents: **Yes**. _(Bare polecat workers run zero plugins by design.)_ | Container env forwarded by the launcher (no runtime setup script needed; rules and managed settings baked in); repo Claude hooks: **Yes** (`claude`), **No** (`agy`). | **Yes** (plugins load, so unattended crew runs are traced too). |
| **Claude Code -- host CLI** _(Linux, macOS, WSL2)_ | **You control** (your workstation host or WSL2). Stops when the host sleeps or shuts down. | **In:** Local terminal, SSH/`tmux`, Claude Remote Control (outbound-only bridge from web/mobile using your `claude.ai` OAuth login), or `ida-telegram` on a live session.<br>**Out:** User-level `claude mcp add --scope user pkb` + gateway service-token env vars for hooks; local files and tools; session-scoped bot GitHub token (`AOPS_BOT_GH_TOKEN`) and SSH isolation keep personal SSH keys and password-manager agents out of agent sessions. | Release archive or marketplace; skills & helper agents: **Yes**. | Plugin settings (`/plugin configure`) or launch shell / host env; no setup script (you configure the host); repo Claude hooks: **Yes**. | **Partly**: some sessions lack turn records, which carry the final reply. |
| **`agy` -- host CLI** _(Linux, macOS, WSL2)_ | **You control** (your workstation host or WSL2). Stops when the host sleeps or shuts down. | **In:** Local terminal (`agy`); no Telegram plugins.<br>**Out:** User-level `agy` MCP settings (`pkb`, `hearsay`, portals) + Google OAuth under `~/.gemini` (no API keys); gateway service-token env vars in launch shell for hooks; local files and tools; session-scoped bot GitHub token and SSH isolation. | Release archive; skills & helper agents: **Yes**. | Launch shell / host env (no plugin settings UI); no setup script; repo Claude hooks: **No** (`agy` uses its own hooks file). | **Yes**. |
| **GUI apps -- Windows workstation (Windows side)** _(Antigravity GUI, VS Code, Claude Desktop)_ | **You control** (always-on Windows workstation, **Windows side** -- believed not startable from WSL2, unconfirmed). Stays up while the workstation is on; GUI apps can work locally or attach over SSH into local crew containers. | **In:** Local desktop window (or Remote-SSH from another machine to the host/containers); Claude Desktop Code tab supports Claude Remote Control; `ida-telegram` needs `bun` on `PATH` (typically run in a POSIX/container Claude Code session instead).<br>**Out:** Antigravity GUI and VS Code attach over SSH to local crew containers (confirmed working) or run locally on Windows; Claude Desktop Code tab needs user/project-scoped `pkb` in `~/.claude.json`/`.mcp.json` (UUID connectors cannot match `mcp__pkb__*`); session-scoped bot GitHub token (`AOPS_BOT_GH_TOKEN`) and per-process SSH isolation keep personal keys out of agent sessions. | Same as host `Claude Code` (Desktop Code tab / VS Code) and `agy` (Antigravity GUI); when attached over SSH to a crew container, uses the container's baked plugins. | Same as host `Claude Code` / `agy` (or container env when attached over SSH); no setup script; repo Claude hooks: **Yes** (Claude), **No** (`agy`). | Same as host `Claude Code` / `agy` (or **Yes** when attached into a crew container). |
| **GUI apps & CLI -- laptop** _(Claude Code, `agy`, Antigravity GUI, VS Code, Claude Desktop)_ | **You control** (your laptop). **Resource & uptime constrained**: limited by battery, RAM/CPU, sleep/lid-close, and network changes -- local sessions stop or drop when the laptop sleeps or goes offline; best for interactive work or as a thin client (SSH / Remote-SSH / browser) into crew containers or cloud. | **In:** Local terminal/desktop apps, Claude Remote Control (while awake), or thin-client SSH / Remote-SSH into local crew containers (with optional SSH port forwarding for local browser debugging).<br>**Out:** Same user-level MCP (`claude mcp add` / `agy` MCP settings), OAuth logins, launchd/shell gateway tokens, and session-scoped bot GitHub/SSH isolation as host CLI when running locally; when acting as a thin client over SSH, outbound access is provisioned by the remote crew container. | Same as host `Claude Code` / `agy` (set `CLAUDE_CODE_PLUGIN_PREFER_HTTPS=1` on macOS so marketplace auto-updates avoid raw SSH). | Same as host `Claude Code` / `agy` (plugin settings or `launchd`/shell env); no setup script; repo Claude hooks: **Yes** (Claude), **No** (`agy`). | Same as host `Claude Code` / `agy` (gaps when the laptop sleeps mid-session). |
| **Claude Code cloud** _(cloud container you don't control)_ | **Anthropic's cloud** (containers you do not control, or your own runners). Works with your computer off. | **In:** `claude.ai/code` web and Claude mobile app (plus scheduled runs). No inbound SSH; cross-session bus receive-only; no outbound Telegram route.<br>**Out:** No local filesystem, personal SSH keys, or local host credentials. PKB and external tools strictly via `claude.ai` account MCP connectors; hooks call PKB/OTLP over HTTPS using cloud env vars (`PKB_MCP_URL`, `GENAI_ENGINE_TRACE_*`) with gateway headers injected by the cloud egress proxy; GitHub via account integration; no local warehouse credentials. | [Added to your claude.ai account](https://code.claude.com/docs/en/plugins/install) (re-sync after releases); skills & helper agents: **Yes**. | [Cloud environment](https://code.claude.com/docs/en/cloud-environments) variables; [setup script runs before Claude starts](https://code.claude.com/docs/en/cloud-environments#setup-scripts) (often reused from a cached copy); repo Claude hooks: only in single-repo sessions. | **Partly**: turns and tools arrive; model calls, tokens and cost seen from headless cloud runs, not yet from web or mobile sessions. |
| **Projects -- cloud threads** _(cloud container you don't control)_ | **Anthropic's cloud** (containers you do not control; or your machine via Remote Control). Works with your computer off for cloud threads. | **In:** `claude.ai` web and mobile app (project threads). No inbound SSH; no cloud outbound Telegram route (Telegram plugins untested).<br>**Out:** Same as Claude Code cloud (`claude.ai` account MCP connectors, project cloud env vars, egress-proxy gateway headers, attached GitHub repositories cloned into the thread container). | [Added to your claude.ai account](https://code.claude.com/docs/en/claude-projects); skills & helper agents: **Yes**. | Project cloud environment variables; [setup script runs](https://code.claude.com/docs/en/claude-projects) (often from a saved copy); repo Claude hooks: [No](https://code.claude.com/docs/en/claude-projects) in cloud threads. | **Yes**. |
| **Projects -- coordinator (project chat)** _(cloud container you don't control)_ | **Anthropic's cloud** (container you do not control; no repository checkout). Works with your computer off. | **In:** `claude.ai` web and mobile app (project chat). No inbound SSH; Telegram plugins untested.<br>**Out:** `claude.ai` account MCP connectors and project cloud env vars; no repo checkout (GitHub access refused in checked project), no managed settings, and no setup-script artifacts. | Added to your claude.ai account; skills & helper agents: **Yes**. | Project cloud environment variables; setup script: **No** (does not run here); repo Claude hooks: **No** (no checkout). | **Partly**: turns and tools only (hooks cannot reach a transcript to read model calls and tokens). |
| **Duet** _(cloud computer you don't control)_ | **Anthropic's own cloud computer** (you do not control it). Works with your computer off. | **In:** `claude.ai` web, mobile, and Duet UI. No inbound SSH; Telegram plugins untested.<br>**Out:** `claude.ai` account MCP connectors (`pkb`, etc.); outbound env-var, egress-proxy, and setup-script provisioning are undocumented by the vendor and unverified. | [Plugins supported](https://support.claude.com/en/articles/17631495-get-started-with-claude-duet) (which parts load is not documented); skills: **Yes**; helper agents: undocumented. | Hook env vars, setup script, and repo Claude hooks: undocumented / unverified. | Unverified (hook env-var passing undocumented). |
| **`agy` Remote Agents** _(not supported -- cloud sandbox you don't control)_ | **Google's cloud** (sandboxes you do not control). Works with your computer off. | **In:** Antigravity web and mobile apps. No inbound SSH; no Telegram plugins.<br>**Out:** Attached repositories, Google Marketplace plugins, uploaded skills, and cloud environment settings only; local MCP configs (`pkb`, `hearsay`) and host credentials do not carry over. | Google Marketplace only (`academicOps` plugins cannot install); skills only if committed to an attached repo or uploaded; helper agents: Marketplace plugins only. | Cloud environment settings & `/env-setup`; repo Claude hooks: **No** (`agy` ignores Claude hooks). | **No**. |

### Hooks, rules and instructions

What gets injected into an agent's context, using general locations (host GUI apps on Windows and laptop follow the `Claude Code (host)` and `agy (host)` columns when running locally, or `Local crew containers` when attached over SSH):

| What | Local crew containers (`claude` / `agy`) | Claude Code (host) | Claude Code cloud | Projects (cloud threads) | Projects (coordinator) | Duet | `agy` (host) | `agy` Remote Agents (not supported) | Gemini app (no plugins) |
| :- | :- | :- | :- | :- | :- | :- | :- | :- | :- |
| **Plugin `SessionStart` hook** | Yes: session banner, baked plugin version & staleness notice, `plugins/crew/CORE.md` (interactive/crew role), `<repo>/.agents/CORE.md` (if present) | Yes: session banner, `plugins/crew/CORE.md`, `<repo>/.agents/CORE.md` | Yes: session banner, `plugins/crew/CORE.md`; `<repo>/.agents/CORE.md` only in single-repo sessions | Yes: same as Claude Code cloud | Startup hooks ran; `plugins/crew/CORE.md` not checked; no `<repo>/.agents/CORE.md` (no checkout) | Undocumented (`CORE.md` files if crew's hook runs) | Yes: session banner, `plugins/crew/CORE.md`, `<repo>/.agents/CORE.md` (if present) | Marketplace plugins only (`academicOps` unsupported) | No |
| **Plugin per-turn & lifecycle hooks** | Yes (`claude`: full lifecycle; `agy`: `PreInvocation` + tool/stop, no subagent start/stop) | Yes (`UserPromptSubmit`: PKB search results; plus tool, subagent, stop, tracing) | Yes (`UserPromptSubmit`, tool, subagent, stop, tracing) | Yes | Tracing sends turns and tools; others not checked | Undocumented | Yes, fewer events (`PreInvocation`: PKB search results; no subagent start/stop) | Marketplace plugins only | No |
| **Plugin rules** (`plugins/*/rules/*.md`) | Yes: baked into image (`~/.claude/rules/aops/crew/` for `claude`; loaded directly by `agy`) | Not loaded from plugin; copy to `~/.claude/rules/aops/crew/` | Only if setup script copies them to `~/.claude/rules/aops/crew/` | Same as Claude Code cloud | Not copied (setup script does not run here) | Undocumented | Yes: loaded directly from `plugins/*/rules/*.md` | Marketplace plugins only | No |
| **Project rules** | `<repo>/.claude/rules/*.md` (`claude`); `<repo>/.agents/rules/*.md` (`agy`) | `<repo>/.claude/rules/*.md` | `<repo>/.claude/rules/*.md` | `<repo>/.claude/rules/*.md` from every attached repo | None in checked project (no checkout) | Undocumented | `<repo>/.agents/rules/*.md` | `<repo>/.agents/rules/*.md` (attached repos) | No |
| **Personal rules** | Container home (`~/.claude/rules/*.md` / `~/.gemini/config/rules/*.md`, baked or mounted) | `~/.claude/rules/*.md` | `~/.claude/rules/*.md` (if setup script writes them) | Same as Claude Code cloud | None from setup script; other sources not checked | Undocumented | `~/.gemini/config/rules/*.md` | Undocumented | No |
| **Project instructions** | `CLAUDE.md` / `AGENTS.md` (`claude`); `AGENTS.md` / `GEMINI.md` (`agy`) | `CLAUDE.md`, or `AGENTS.md` where there is none | Every repo's `CLAUDE.md`; `AGENTS.md` (where no `CLAUDE.md`) only in single-repo sessions | Same as Claude Code cloud, plus project instructions and memory | No repo files (no checkout); project instructions and memory not checked | Undocumented | `<repo>/AGENTS.md` and `GEMINI.md` | `AGENTS.md` and `GEMINI.md` | No |
| **Personal instructions** | Container home (`~/.claude/CLAUDE.md` / `~/.gemini/`); never claude.ai preferences | `~/.claude/CLAUDE.md`; claude.ai preferences unknown | `~/.claude/CLAUDE.md` (if setup script writes it); claude.ai preferences unknown | **claude.ai preferences**; `~/.claude/CLAUDE.md` (if setup script writes it) | No `~/.claude/CLAUDE.md` from setup script; claude.ai preferences not checked | **claude.ai preferences**, probably ([account settings](https://support.claude.com/en/articles/17631495-get-started-with-claude-duet)) | `AGENTS.md` and `GEMINI.md` in `~/.gemini/` and `~/.gemini/config/`; never claude.ai preferences | `AGENTS.md` and `GEMINI.md` in `~/.gemini/`; never claude.ai preferences | Only what you paste |
| **Plugin skills & agents** (index) | Same as Claude Code / `agy` (baked read-only release build) | `plugins/*/skills/*/SKILL.md` and `plugins/*/agents/*.md` | Same as Claude Code | Same as Claude Code | Same as Claude Code | Skills: yes; agents: undocumented | `plugins/*/skills/*/SKILL.md` and `plugins/*/agents/*.md` (name, path, description only; bodies not loaded) | Skills only if in attached repo or uploaded; agents: Marketplace only | No |
| **MCP servers** (`pkb`, `hearsay`) | Configured by container entrypoint with gateway service-token headers (`CF_ACCESS_CLIENT_*`) or container-network URLs | Server instructions and tool schemas via `claude mcp add` (`pkb`, `hearsay`) | Same via claude.ai connector | Same via claude.ai connector | Same via claude.ai connector | Same via claude.ai connector | Listed with `instructions.md` pointer and lazy tool schemas under `<mcp>/pkb/` (`pkb_*`, `hearsay_*`, `portal_*`) | Marketplace/remote only; local MCP config does not carry over | No |
| **`SURFACE-INIT.md` overlap with claude.ai preferences?** | No, and not needed: plugins load | Not needed: plugins load | Not needed: plugins load | Not needed: plugins load. Pasted into project instructions, **yes** | Not checked | **Probably yes**, wherever the two cover the same thing | No, and not needed: plugins load | No | No |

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
| In a local crew container | Ongoing interactive work, long-running sessions, and remote GUI/SSH development | A persistent Docker container you control running `claude` or `agy` with baked framework plugins, reached over SSH (including Antigravity GUI and VS Code), Claude OAuth messaging, or Telegram. |
| In a bare polecat container | Unattended work that builds, tests, or measures on its own time | A throwaway polecat Docker container with zero plugins, worker-scoped gateway tokens, and no interactive SSH or messaging access. Nothing in it survives unless it is pushed to GitHub, saved through authorized PKB updates, or captured by the launcher's run record and session log. |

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

# academicOps

You can hand work to AI agents without handing over your judgment.

academicOps is a set of plugins for [Claude Code](https://docs.anthropic.com/en/docs/agents-and-tools/claude-code/overview) and Antigravity (plus rules, skills, and persona delivery on OpenClaw), built for academic work. One universal plugin, [`ida`](plugins/ida/README.md), gives a team of AI agents a shared memory, a small set of universal axioms, 24 on-demand skills, built-in AuDHD and executive-summary reply accommodations, optional outbound claim-check hooks, and an additive Serious persona. The goals, design principles, and full list of what the framework comprises are in [`specs/VISION.md`](specs/VISION.md); all specifications and decision records are indexed in [`specs/README.md`](specs/README.md) (with the order of authority and where workflows, specs, and docs live in [`specs/meta/doc-taxonomy.md`](specs/meta/doc-taxonomy.md)).

## What it does

- **Remembers.** Agents keep tasks and notes in a personal knowledge base, a private store of your notes and tasks that every session can search. When you ask something, the framework first looks up what is already known.
- **Delegates.** In Serious-persona sessions (`plugins/ida/agents/ida.md`), one agent, Ida, talks to you and hands each request to her twin, which uses native tools, skills, and helper subagents to execute. Base-layer sessions keep the axioms, skills, reply style, grounding, and tracing without requiring twin delegation.
- **Checks before it speaks.** In Serious-persona sessions, both Ida and her twin run `hearsay_verify_claims` (MCP) on every incoming agent message, and console **Summary** replies pass a 4-lens `hearsay_verify_claims` check (`logic`, `hearsay`, `axioms`, `summary`) on **only the drafted Summary** (citing Step 2's receipt handle alongside Step 3's `(hearsay-<8hex>)` handle; Telegram routes through `ida-telegram:telegram-ida`). Optional outbound hooks inside `ida` (enabled by setting `HEARSAY_URL`) enforce `POST ${HEARSAY_URL}/adjudicate` on prose send tools and root `Stop`.
- **Leaves a trail.** Sessions can be traced with OpenTelemetry, an open standard for recording what software did, so you can see afterwards how an answer was produced.

## How a reply is checked

Agents reach two outside services. Both are yours to run, and both addresses come from your own settings: nothing is built in.

- The **knowledge base server** holds tasks and notes. Agents use it through the Model Context Protocol (MCP), a standard way for an AI agent to call outside tools.
- The **claim-checking service** checks whether the claims in a draft reply are supported. It can be reached two ways: as an MCP tool (`hearsay_verify_claims`) that an agent calls, or directly over HTTP (`POST ${HEARSAY_URL}/adjudicate`) by `ida`'s optional outbound hooks.

```mermaid
flowchart TD
    User(["You"])
    Face["Ida (runs /reify, checks Argument, writes Summary)"]
    Twin["Ida's twin (checks hand-off, executes, returns Argument)"]
    KB[("Knowledge base server")]
    Checker["Claim-checking service"]
    TG["telegram-ida (Telegram only)"]
    Hooks["ida hooks when HEARSAY_URL set (PreToolUse / root Stop)"]

    User -->|"asks a question"| Face
    Face -->|"task + acceptance criteria (+ omissions) + verbatim ask as evidence"| Twin
    Twin -->|"on receipt: verify_claims(MCP)"| Checker
    Twin <-->|"MCP: search, tasks, and notes"| KB
    Twin -->|"on receipt of subagents: verify_claims(MCP); returns Argument"| Checker
    Twin -->|"full cited Argument"| Face
    Face -->|"on receipt: verify_claims(MCP) on Argument; writes /rewrite Summary"| Checker
    Face -->|"console: 4-lens verify_claims(logic, hearsay, axioms, summary)"| Checker
    Checker -->|"clean (hearsay-<8hex>) or defects"| Face
    Face -->|"Telegram: Summary + ask + checked Argument"| TG
    TG -->|"checks via /hearsay & /rewrite; posts message only"| Hooks
    Face -->|"console: passed Summary + (hearsay-<8hex>)"| Hooks
    Hooks -->|"root Stop skips if clean 4-lens final; else POST /adjudicate"| Checker
    Hooks -->|"passed Summary"| User
```

In Serious-persona sessions (`plugins/ida/agents/ida.md`), Ida runs `/reify` and sends her **twin** a task description and acceptance criteria (noting anything left out and why), plus your verbatim request strictly as _evidence_ that the task is faithful and does not exceed authority. Every Ida (both Ida and her twin) runs `hearsay_verify_claims` (MCP) verbatim on every incoming agent message (Ida's hand-off to twin, subagent results to twin, twin's **Argument** to Ida). Ida writes the user-facing **Summary** herself under `/rewrite` (citing relied-on primary sources plus her clean Step-2 `hearsay-<8hex>` receipt handle below the fold). On console/non-Telegram surfaces, she checks **only that drafted Summary** with 4-lens `hearsay_verify_claims(..., modules=["logic","hearsay","axioms","summary"])` (refreshing Step 2 once on short-TTL expiry) and retains Step 2's handle alongside Step 3's clean `(hearsay-<8hex>)` handle. On Telegram, `ida-telegram:telegram-ida` verifies send authorization, claims and fairness (`ida:hearsay`, since summaries may arrive unchecked), user accommodations (`ida:rewrite`), and channel formatting, then posts the message when every check passes. Tool-call results -- including a sender's post acknowledgement -- are not agent messages and are not hearsay-checked. Persistent failures are reported rather than looped, unchecked outages are marked verbatim with no clean handle, and agents assume tools work unless told otherwise.

Single-agent base-layer sessions (without `--agent ida:ida`) still keep the axioms, skills, reply style, grounding, tracing, and optional `HEARSAY_URL` outbound hooks; surfaces without plugins follow [`SURFACE-INIT.md`](SURFACE-INIT.md) and run the same 4-lens `hearsay_verify_claims` check before substantive replies.

| Checkpoint | Where it runs | What happens |
| :- | :- | :- |
| Ida hands task requirements + verbatim ask down to her twin | `plugins/ida/agents/ida.md` (Claude Code, Antigravity, OpenClaw) | Ida runs `/reify` and passes task description, acceptance criteria, any omissions and why, plus your verbatim request as _evidence_. On receipt, her twin calls `verify_claims` (MCP) verbatim before starting work (and on every incoming subagent message). |
| Twin returns its result (`Argument`) to Ida | `plugins/ida/agents/ida.md` (Claude Code, Antigravity, OpenClaw) | Twin opens `Argument` with what was asked and its conclusion. Ida calls `verify_claims` (MCP) verbatim on receipt (accept, fix an obvious uncontroversial error and re-check, or reject back to twin) and writes the user-facing **Summary** herself under `/rewrite` citing Step 2's clean `hearsay-<8hex>` receipt handle below the fold. |
| Non-author summary check before delivery | Console/non-Telegram: 4-lens `hearsay_verify_claims` MCP; Telegram: `ida-telegram:telegram-ida` | Console replies pass **only the drafted Summary** to 4-lens `verify_claims` (`logic`, `hearsay`, `axioms`, `summary`) and retain both Step 2 and Step 3 `(hearsay-<8hex>)` handles. On Telegram, `telegram-ida` verifies claims and fairness via `ida:hearsay`, accommodations via `ida:rewrite`, and closed `<details>` folds, posting the message when every check passes. Persistent failures are reported rather than looped. |
| Outbound prose send tool or root turn ends | `plugins/ida/hooks/hearsay_gate.py` (every hook-running surface: Claude Code and `agy`; does not run on `claude.ai` web/app, `gemini.google.com`, OpenClaw, or bare polecat workers) | Set `HEARSAY_URL` on every surface that runs `ida` hooks. Session-wide `PreToolUse` (known prose-bearing send tools, including `send_rich_message`) and root-only `Stop` call `POST ${HEARSAY_URL}/adjudicate` (attaching `CF-Access-Client-Id`/`CF-Access-Client-Secret` only when both env vars are set) and block/refuse once on gaps or objections. Root `Stop` skips `/adjudicate` when the current turn already records a clean 4-lens `verify_claims` with no subsequent tool call. |

Four `ida` settings (`PKB_MCP_URL`, `CF_ACCESS_CLIENT_ID`, `CF_ACCESS_CLIENT_SECRET`, and `HEARSAY_URL`) live on `plugins/ida`; tracing settings (`GENAI_ENGINE_TRACE_ENDPOINT`, `GENAI_ENGINE_TRACE_PROTOCOL`, and `CF_ACCESS_*`) live on `plugins/tracing_claude`. Set `HEARSAY_URL` on every surface that runs `ida` hooks (Claude Code local/cloud/containers and `agy`; `ida-telegram` does not read it); hooks do not run on `claude.ai` web/app, `gemini.google.com`, OpenClaw, or bare polecat workers. Leaving `HEARSAY_URL` unset turns outbound adjudication off cleanly (`SessionStart` emits a visible notice).

Agents hand back a conclusion and its justification and send a weak report back to its author rather than re-checking its facts. The check procedure is in [`hearsay`](plugins/ida/skills/hearsay/SKILL.md), the Argdown form is in [`argdown-toulmin`](plugins/ida/skills/argdown-toulmin/SKILL.md), and the full contract is in [`specs/enforcement/evidence-contract.md`](specs/enforcement/evidence-contract.md).

## The plugins

Five plugins ship in the marketplace; each installs on its own.

| Plugin | What it gives you |
| :- | :- |
| [`ida`](plugins/ida/README.md) | The single universal academicOps plugin: 9 universal axioms (`plugins/ida/rules/`), trimmed `CORE.md`, 24 on-demand skills (including `/rewrite`, `/nope`, `/hearsay`, `/reify`, `/dump`, research, analysis, diagram, peer review, and PDF typesetting), built-in AuDHD and executive-summary user-reply accommodations (authored once in `plugins/ida/skills/rewrite/SKILL.md` and expanded at build time into `plugins/ida/output-styles/talking-to-the-user.md` on Claude Code and `plugins/ida/rules/talking-to-the-user.md` on `agy`/OpenClaw), the additive `plugins/ida/agents/ida.md` Serious persona (two-Ida chain + 4-lens `hearsay_verify_claims` summary check), PKB prompt grounding, and optional outbound claim-check hooks (`HEARSAY_URL`). Zero hooks ship to OpenClaw. |
| [`tracing_claude`](plugins/tracing_claude/README.md) | OpenTelemetry / OpenInference session tracing for Claude Code (`claude_code_tracer.py` and `otel_headers_helper.py`). |
| [`tracing_agy`](plugins/tracing_agy/README.md) | OpenTelemetry / OpenInference session tracing for Antigravity (`agy_tracer.py`, `otel_core.py`, and `token_extractor.py`). |
| [`ida-telegram`](plugins/ida-telegram/README.md) | Talk to Ida from Telegram, with the `telegram-ida` sender and summary-checking agent (receiving the justification with the message and posting only the message if it passes) and a small web dashboard. Claude Code only. |
| [`telegram-group-channel`](plugins/telegram-group-channel/README.md) | Pushes events from a shared Telegram group into a local Claude Code session. Claude Code only. |

## Install

You need Claude Code or Antigravity (or OpenClaw for rules, skills, and persona without hooks). Docker is needed only if you want agents to run long jobs in throwaway containers.

```bash
# 1. Tell Claude Code where your knowledge base server is (must be named `pkb`):
claude mcp add --transport http --scope user pkb <your knowledge base server address>

# 2. Download the built plugins from the latest release and unpack them:
mkdir -p ~/academicOps-release && cd ~/academicOps-release
gh release download --repo nicsuzor/academicOps --pattern '*-claude.tar.gz'
for archive in *-claude.tar.gz; do tar -xzf "$archive"; done

# 3. Copy ida's rules (the 9 universal axioms), because Claude Code doesn't load them from the plugin
#    (on your own machine; for the cloud, see below):
rm -rf ~/.claude/rules/aops/ida && mkdir -p ~/.claude/rules/aops/ida && cp ~/academicOps-release/ida-claude/rules/*.md ~/.claude/rules/aops/ida/

# 4. Start Claude Code with the universal ida plugin (and Serious persona):
claude --plugin-dir ~/academicOps-release/ida-claude --agent ida:ida
```

In Claude Code cloud and Projects, put this in the environment's setup script instead:

```bash
curl -fsSL https://github.com/nicsuzor/academicOps/releases/latest/download/ida-claude.tar.gz | tar -xz -C /tmp && mkdir -p ~/.claude/rules/aops && rm -rf ~/.claude/rules/aops/ida && cp -r /tmp/ida-claude/rules ~/.claude/rules/aops/ida
```

`build/clients/claude.py` excludes `talking-to-the-user.md` from `ida-claude/rules/` so copying rules to `~/.claude/rules/aops/ida/` never leaks user-reply style rules into Claude Code subagents (main Claude Code sessions receive them via `plugins/ida/output-styles/talking-to-the-user.md`).

Every setting, including `HEARSAY_URL` and the tracing options, is listed in [`INSTALL.md`](INSTALL.md) (beta releases and `setup-ai-tools.sh` are the standard install path). For surfaces that do not load plugins (such as web or hosted chat clients), use the paste-ready instructions in [`SURFACE-INIT.md`](SURFACE-INIT.md).

## Supported surfaces

- **Claude**: Claude Code (local CLI, IDE extensions, desktop Code tab, and local crew containers), Claude Code cloud, Projects, and Duet.
- **Antigravity**: **Antigravity App** (default for `agy`), local `agy` CLI, and local crew containers. Its cloud service, [Remote Agents](https://antigravity.google/docs/remote-agents), is not supported, because it installs plugins only from Google's Marketplace.
- **Local containers vs cloud containers**: Local **crew containers** run on Docker hosts you control (full plugins, SSH, and your own OAuth/gateway provisioning). Hosted cloud surfaces run in containers you do not control (web/mobile access only, connector- and proxy-provisioned).

| Surface | Runs on & availability | Access provisioned (in and out) | Plugins, skills & helper agents | Settings, setup script & repo hooks | Live tracing |
| :- | :- | :- | :- | :- | :- |
| **Crew containers & local apps** _(local crew containers, host CLI `claude`/`agy`, Windows-side GUI apps, laptop GUI/CLI)_ | **You control.** Local crew containers run persistently on an always-on Docker host (stay up with laptop off). Always-on **Windows workstation (Windows side)** runs Antigravity App, VS Code, and Claude Desktop -- believed not startable from WSL2, unconfirmed -- and can work locally or attach over SSH into crew containers. Host CLI runs on Linux, macOS, or WSL2 (stops when host sleeps). **Laptop** is **resource & uptime constrained**: limited by battery, RAM/CPU, sleep/lid-close, and network changes (local sessions drop on sleep/offline; best for interactive use or as a thin client over SSH / Remote-SSH / browser into crew containers or cloud). **Antigravity App** is the default for `agy`. | **In:** Local crew containers accept SSH on all instances (shell/`tmux`, port forwarding; **Antigravity App/GUI** and **VS Code** SSH confirmed working), Claude OAuth messaging, and `ida-telegram` + dashboard on designated Claude crew containers (needs `bun` on `PATH`; typically run in POSIX/container Claude Code). Host CLI / laptop / desktop add local terminal/window, Claude Remote Control (outbound-only bridge via `claude.ai` OAuth while awake), and thin-client SSH / Remote-SSH (with optional port forwarding for local browser debugging).<br>**Out:** Mounted Claude OAuth and staged read-only Google OAuth under `~/.gemini` (no API keys); discrete gateway service-token env vars (`CF_ACCESS_CLIENT_ID` / `CF_ACCESS_CLIENT_SECRET`) for PKB, `hearsay`, tracing, and external MCP portals (or internal container-network URLs); user-level `claude mcp add --scope user pkb` (`~/.claude.json`/`.mcp.json` required for Desktop Code tab because UUID connectors cannot match `mcp__pkb__*`) and `agy` MCP settings; scoped bot GitHub token (`AOPS_BOT_GH_TOKEN`) over HTTPS with per-process SSH isolation keeping personal SSH keys and password-manager agents out; explicit agent-free SSH keys/service accounts only where configured; no host Docker socket. When acting as a thin client over SSH, outbound access is provisioned by the remote crew container. | `ida` (plus optional `ida-telegram`, `telegram-group-channel` on Claude Code); baked read-only release build in crew containers, release archive or marketplace locally (set `CLAUDE_CODE_PLUGIN_PREFER_HTTPS=1` on macOS so marketplace auto-updates avoid raw SSH). Attached over SSH to a crew container uses the container's baked plugins. Skills & helper agents: **Yes**. | Crew containers: env forwarded by launcher (no runtime setup script; rules and managed settings baked in). Host/Windows/laptop: plugin settings (`/plugin configure`) or launch shell / `launchd` / host env (no plugin settings UI on `agy`); no setup script. Repo Claude hooks: **Yes** (`claude`), **No** (`agy`). | **Yes** in crew containers (unattended runs traced) and `agy` host. Host `claude`: **Partly** (some sessions lack turn records carrying the final reply). Laptop: gaps when asleep mid-session. Attached over SSH uses container tracing. |
| **Cloud workers** _(Claude Code cloud & Projects -- cloud threads)_ | **Anthropic's cloud** (containers you do not control, or your own runners; or your machine via Remote Control for Projects). Works with your computer off. | **In:** `claude.ai/code` web, Claude mobile app, project threads, and scheduled runs. No inbound SSH; cross-session bus receive-only; no outbound Telegram route (Telegram plugins untested).<br>**Out:** No local filesystem, personal SSH keys, or local host/warehouse credentials. PKB and external tools strictly via `claude.ai` account MCP connectors; hooks call PKB/OTLP/`HEARSAY_URL` over HTTPS using cloud env vars (`PKB_MCP_URL`, `GENAI_ENGINE_TRACE_*`, `HEARSAY_URL`) with gateway headers injected by the cloud egress proxy; GitHub via account integration / attached repos cloned into thread container. | [Added to your claude.ai account](https://code.claude.com/docs/en/plugins/install) (re-sync after releases; see [Projects](https://code.claude.com/docs/en/claude-projects)); skills & helper agents: **Yes**. | [Cloud environment](https://code.claude.com/docs/en/cloud-environments) variables; [setup script runs before Claude starts](https://code.claude.com/docs/en/cloud-environments#setup-scripts) (often reused from a saved/cached copy). Repo Claude hooks: single-repo sessions only on Claude Code cloud; **No** in Project cloud threads. | **Partly** on Claude Code cloud (model calls, tokens, and cost seen on headless runs, not yet web/mobile); **Yes** on Projects cloud threads. |
| **Web & mobile chat / orchestrators** _(Projects -- coordinator chat, Duet, Gemini web/app & `claude.ai` chat)_ | **Vendor cloud / hosted chat** (you do not control it). Works with your computer off. | **In:** `claude.ai` web, mobile, Duet UI, or Gemini web/app. No inbound SSH; Telegram plugins untested.<br>**Out:** `claude.ai` account MCP connectors and project cloud env vars where available; checked Project coordinator has no repo checkout (GitHub access refused), no managed settings, and no setup-script artifacts. Duet outbound env-var, egress-proxy, and setup-script provisioning are vendor-undocumented and unverified. Gemini web/app and `claude.ai` chat expose no local MCP/credentials and load zero plugins. | Projects coordinator: added to `claude.ai` account (skills & helper agents: **Yes**). [Duet](https://support.claude.com/en/articles/17631495-get-started-with-claude-duet): plugins supported (parts loaded undocumented); skills: **Yes**; helper agents: undocumented. Gemini web/app & `claude.ai` chat: **No** plugins (use [`SURFACE-INIT.md`](SURFACE-INIT.md)). | Projects coordinator: project cloud env vars; setup script **No**; repo Claude hooks **No** (no checkout). Duet: hook env vars, setup script, and repo hooks undocumented/unverified. Gemini web/app & `claude.ai` chat: paste `SURFACE-INIT.md`. | Projects coordinator: **Partly** (turns and tools only; no transcript reach for model calls/tokens). Duet: unverified. Gemini web/app & `claude.ai` chat: **No**. |
| **Bare polecat workers** _(disposable unattended Docker workers)_ | **You control** (throwaway Docker container on your worker host). Runs unattended and exits when done. | **In:** None (no interactive SSH, messaging, or Telegram access). Instructions arrive via the task prompt.<br>**Out:** Fixed worker-scoped launcher env allowlist and worker-scoped gateway tokens (only where the launcher profile grants PKB access); zero host/interactive mounts; git pushes to GitHub only. | **Zero plugins by design** (no `ida`, no Telegram plugins, no skills or helper agents). | Launcher-injected fixed env allowlist; no setup script; no framework hooks. | **No** (exit record only; `agy` and Claude transcripts saved every 30 seconds and at exit). |

### Hooks, rules and instructions

What gets injected into an agent's context, using general locations:

| What | Crew containers & local apps (`claude` / `agy`) | Cloud workers (Claude Code cloud / Projects threads) | Web & mobile chat / orchestrators (Projects coordinator / Duet / Gemini app / `claude.ai` chat) | Bare polecat workers |
| :- | :- | :- | :- | :- |
| **Plugin `SessionStart` hook** | Yes: session banner, baked plugin version & staleness notice (crew containers), trimmed `plugins/ida/CORE.md` (interactive/unnamed sessions), `<repo>/.agents/CORE.md` (if present), unset notices (`PKB_MCP_URL`, tracing, `HEARSAY_URL`) | Yes: session banner, trimmed `plugins/ida/CORE.md`, unset notices; `<repo>/.agents/CORE.md` only in single-repo Claude Code cloud sessions | Projects coordinator: startup hooks ran (`CORE.md` not checked; no `<repo>/.agents/CORE.md`). Duet: undocumented. Gemini app / `claude.ai` chat: No | No (zero plugins) |
| **Plugin per-turn & lifecycle hooks** | Yes (`claude`: full 15-event lifecycle; `agy`: `SessionStart`, `PreInvocation`, `PreToolUse`, `PostToolUse`, `Stop`; `hydrate` 1x/turn root-only; set `HEARSAY_URL` here for root-only `Stop` + session-wide outbound `PreToolUse`) | Yes (`UserPromptSubmit` root-only, tool, subagent, root-only `Stop`, tracing; set `HEARSAY_URL` here for outbound `/adjudicate`) | Projects coordinator: tracing sends turns and tools (others not checked; set `HEARSAY_URL` in project cloud env where supported). Duet: undocumented. `gemini.google.com` / `claude.ai` web & app: No (`HEARSAY_URL` hooks do not run) | No (zero plugins; `HEARSAY_URL` unset) |
| **Plugin rules** (`plugins/ida/rules/`) | `claude`: 9 universal axioms copied to `~/.claude/rules/aops/ida/` (`talking-to-the-user.md` excluded from `dist/ida-claude/rules/`). `agy`: loaded directly from plugin, including `plugins/ida/rules/talking-to-the-user.md` | `claude`: 9 universal axioms only if setup script copies them to `~/.claude/rules/aops/ida/` | Projects coordinator: not copied (no setup script). Duet: undocumented. Gemini app / `claude.ai` chat: No | No (zero plugins) |
| **User-reply output style** (`plugins/ida/output-styles/talking-to-the-user.md`) | `claude`: loaded automatically in main sessions (`force-for-plugin: true`; no subagent leakage). `agy`: dropped (`plugins/ida/rules/talking-to-the-user.md` used instead) | `claude`: loaded automatically in main sessions (`force-for-plugin: true`) | Projects coordinator / Duet: if plugin enabled (`force-for-plugin: true`; Duet undocumented). Gemini app / `claude.ai` chat: No | No (zero plugins) |
| **Project rules** | `<repo>/.claude/rules/*.md` (`claude`); `<repo>/.agents/rules/*.md` (`agy`) | `<repo>/.claude/rules/*.md` from every attached repo | None in checked Project coordinator (no checkout); Duet undocumented; Gemini app / `claude.ai` chat: No | Repo rules only (if cloned) |
| **Personal rules** | `~/.claude/rules/*.md` (`claude`); `~/.gemini/config/rules/*.md` (`agy`), baked or mounted in crew containers | `~/.claude/rules/*.md` (if setup script writes them) | None from setup script on Projects coordinator; Duet undocumented; Gemini app / `claude.ai` chat: No | No |
| **Project instructions** | `CLAUDE.md` / `AGENTS.md` (`claude`); `AGENTS.md` / `GEMINI.md` (`agy`) | Every repo's `CLAUDE.md`; `AGENTS.md` (where no `CLAUDE.md`) in single-repo Claude Code cloud sessions; Project instructions/memory on Projects threads | Projects coordinator: no repo files (instructions/memory not checked). Duet: undocumented. Gemini app / `claude.ai` chat: only what you paste | Task prompt + repo instructions |
| **Personal instructions** | `~/.claude/CLAUDE.md` (`claude`); `AGENTS.md`/`GEMINI.md` in `~/.gemini/` and `~/.gemini/config/` (`agy`); never claude.ai preferences in crew/`agy` | `~/.claude/CLAUDE.md` (if setup script writes it); **claude.ai preferences** on Projects threads (unknown on Claude Code cloud) | **claude.ai preferences** probably on Duet ([account settings](https://support.claude.com/en/articles/17631495-get-started-with-claude-duet)); not checked on Projects coordinator; only pasted text on Gemini app | No |
| **Plugin skills & agents** (index) | `plugins/ida/skills/*/SKILL.md` (24 skills) and `plugins/ida/agents/ida.md` (on `agy`: name, path, description only; bodies not loaded) | Same as Claude Code | Projects coordinator: same as Claude Code. Duet: skills yes, agents undocumented. Gemini app / `claude.ai` chat: No | No (zero plugins) |
| **MCP servers** (`pkb`, `hearsay`) | Configured via container entrypoint (`CF_ACCESS_CLIENT_*` or internal URLs), `claude mcp add --scope user pkb`, or `agy` MCP settings (`pkb_*`, `hearsay_*`, `portal_*`) | Same via `claude.ai` account connector | Same via `claude.ai` connector (Projects coordinator / Duet); none on Gemini app without connector | Worker-scoped gateway token only if launcher profile grants PKB |
| **`SURFACE-INIT.md` overlap with claude.ai preferences?** | No, and not needed: plugins load | Not needed: plugins load (pasted into Project instructions, **yes**) | Projects coordinator: not checked. Duet: **probably yes** where they overlap. Gemini app / `claude.ai` chat: paste full `SURFACE-INIT.md` (trim overlap with `claude.ai` preferences) | Not used |

- **claude.ai preferences** are the account-wide "Instructions for Claude" in your claude.ai settings.
- **Trimmed `CORE.md`** (`plugins/ida/CORE.md`) covers tool and failure hygiene only; mandatory `/reify` orchestration lives in `plugins/ida/agents/ida.md`.
- **`ida`'s rules** ship inside the plugin. `agy` and OpenClaw load them directly (including `plugins/ida/rules/talking-to-the-user.md`); Claude does not load plugin `rules/*.md`, so [copy them to `~/.claude/rules/aops/ida/`](INSTALL.md#from-the-release-channel) (`build/clients/claude.py` excludes `talking-to-the-user.md` from `dist/ida-claude/rules/` so it stays out of Claude subagents).
- **Projects, setup script** (checked 28 December 2026, one project): the platform reports that the project chat's container runs no environment's setup script, and its startup log agrees. It had no managed settings and no `~/.claude/settings.json`. A thread in the same project had the script's rules and managed settings from a saved copy made about 11 hours earlier.
- **`SURFACE-INIT.md`** is for surfaces that load no plugins. Where claude.ai preferences already apply, paste only what they leave out; elsewhere, paste all of it.

What each hook event can do on each client is in [`specs/agents/hook-enforcement-surface.md`](specs/agents/hook-enforcement-surface.md).

## Where work runs

| Place | Used for | What it is |
| :- | :- | :- |
| In the conversation | Anything you need an answer to now | Ida (or a base-layer session) and helper agents, working in your current session. |
| In a local crew container | Ongoing interactive work, long-running sessions, and remote GUI/SSH development | A persistent Docker container you control running `claude` or `agy` with baked `ida` (and optional Telegram plugins on designated Claude containers), reached over SSH (including Antigravity App/GUI and VS Code), Claude OAuth messaging, or Telegram. |
| In a bare polecat container | Unattended work that builds, tests, or measures on its own time | A throwaway polecat Docker container with zero plugins, worker-scoped gateway tokens, and no interactive SSH or messaging access. Nothing in it survives unless it is pushed to GitHub, saved through authorized PKB updates, or captured by the launcher's run record and session log. |

Dispatch boundaries, task placement (PKB vs GitHub Issues), and reconciliation are specified in [`specs/enforcement/task-contract.md`](specs/enforcement/task-contract.md) and [`specs/polecat/polecat-system.md`](specs/polecat/polecat-system.md).

## Tracing coverage

The [supported surfaces](#supported-surfaces) should all send OpenTelemetry traces, and the matrix says which do. This table covers everything else that could send them. Tracing requirements are in [`specs/observability/observability.md`](specs/observability/observability.md).

We don't routinely trace unattended sessions. Their tasks provide the oversight: we check at the boundaries, on what goes in (acceptance criteria) and what comes out (the hand-over, the pull request and the exit record), rather than watching each step. Bare polecat workers therefore run no plugins. Their transcripts are saved, so a run can still be looked into afterwards.

| Source | Works now? | Can it? | Should it? | Gap |
| :- | :- | :- | :- | :- |
| Polecat crew containers | Yes | Yes | Yes | None found. They load `ida`, so their unattended runs are traced too. |
| Polecat bare workers | No, exit record only | Yes | No | None, by design: they run no plugins, and we check their tasks at the boundaries. `agy` and Claude transcripts are saved to the sessions folder every 30 seconds and at exit. |
| Framework MCP servers | Partly | Yes | Yes | Calls arrive, but some servers' spans carry no `session.id`, so they can't be matched to the session that called them. |
| GitHub Actions (`claude.yml`) | Untested | Yes | Yes | Not yet tested on the current version. |
| Telegram channel | Not seen | Yes, through the Claude Code session that carries it | Yes | Untested. |
| OpenClaw | Not seen | Yes, through its own [`diagnostics-otel`](https://docs.openclaw.ai/gateway/opentelemetry) plugin | Yes, if used | `ida-openclaw` ships zero generated `hooks.json` files (zero framework hooks). |

Setup for each surface is in [`INSTALL.md`](INSTALL.md#tracing-ida).

## Contributing

The source lives on the `dev` branch (`main` carries only the built distribution). Each release builds the plugins and attaches them to a [GitHub Release](https://github.com/nicsuzor/academicOps/releases). Setup, checks, and the pull request process are in [`CONTRIBUTING.md`](CONTRIBUTING.md); agent rules for working in this repository start at [`AGENTS.md`](AGENTS.md) and [`.agents/CORE.md`](.agents/CORE.md).

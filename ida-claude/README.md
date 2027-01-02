# ida

`ida` is the single universal academicOps plugin. It combines an **always-on base layer** (universal axioms, trimmed `CORE.md`, 24 on-demand skills, built-in AuDHD and executive-summary reply accommodations, root-only turn hooks, and optional `HEARSAY_URL` outbound claim-check hooks) with the additive **Serious persona** (`agents/ida.md`), enabled per session via `--agent ida:ida` on Claude Code or `--agent ida` on Antigravity (`agy`).

Session tracing (`tracing_claude` / `tracing_agy`) and Claude-only Telegram transports (`ida-telegram` and `telegram-group-channel`) ship as separate plugins.

## Always-on base layer

- **9 universal axioms** (`rules/{allow,environment,hard_deny,soft_deny,none}/*.md`): canonical home for the framework's universal axioms. `agy` and OpenClaw load them from the plugin; Claude Code copies `dist/ida-claude/rules/*.md` to `~/.claude/rules/aops/ida/`.
- **Trimmed `CORE.md`** (`CORE.md`): injected at `SessionStart` on interactive and unnamed sessions (omitted on named non-Ida agents and bare polecat workers). Covers tool and failure hygiene only; mandatory `/reify` orchestration lives in `agents/ida.md`.
- **Built-in AuDHD accommodations, executive-summary rules, and per-client fold layout** (universal content authored once in `skills/rewrite/SKILL.md#Register 1: the user`, paired with each client's built-in fold wrapper):
  - On **Claude Code**, `output-styles/talking-to-the-user.md` (`force-for-plugin: true`, `keep-coding-instructions: true`) pairs Claude's fold layout (`>` `#` blockquote; `.md` file offload + `---` divider in terminal/IDE; Artifact + `<details>` in Claude GUI; channel rules on channel plugins) with `skills/rewrite/SKILL.md#Register 1: the user` at build time, without leaking into subagents (`build/clients/claude.py` excludes `rules/talking-to-the-user.md` from `dist/ida-claude/rules/`).
  - On **`agy` and OpenClaw**, `rules/talking-to-the-user.md` pairs Antigravity/CLI fold layout (`>` `#` blockquote; `RequestFeedback: false` `.md` artifact offload + `<details>` dropdown in Antigravity App/Web when `ArtifactMetadata` is available; `.md` file + `---` divider in terminal `agy` CLI and plain-Markdown surfaces) with `skills/rewrite/SKILL.md#Register 1: the user` at build time (`expand_append_sections` in `build/clients/{agy,openclaw}.py`).
- **24 on-demand skills** (`skills/*/SKILL.md`): covers `/rewrite`, `/nope`, `/hearsay`, `/reify`, `/dump`, `/q`, `/decompose`, `/strategize`, `/argdown-toulmin`, `/argument-audit`, `/argument-extraction`, `/argument-map`, `/analyst`, `/craft`, `/dbt`, `/deep-research`, `/diagram`, `/library`, `/madr`, `/new-project`, `/pdf`, `/peer-review`, `/phoenix`, and `/style`.
- **Hooks** (`hooks/_common.py`, `hooks/session_start.py`, `hooks/hydrate.py`, `hooks/hearsay_gate.py`):
  - `SessionStart` (`hooks/session_start.py`): injects trimmed `CORE.md`, session metadata, workspace `.agents/CORE.md` (when present), `GH_CONFIG_DIR` credential isolation, baked-image staleness warnings, and visible unset notices for `PKB_MCP_URL` and `HEARSAY_URL`.
  - **Root-only `hydrate`** (`hooks/hydrate.py`; `UserPromptSubmit` on Claude Code, `PreInvocation` on `agy`): runs one single-query stateless `PKB_MCP_URL` search per root user prompt, skipping subagents, non-user wrappers, and `agy` continuations.
  - **Outbound claim-check hooks** (`hooks/hearsay_gate.py`; set `HEARSAY_URL` on every surface that runs `ida` hooks -- Claude Code local/cloud/containers and `agy`; hooks do not run on `claude.ai` web/app, `gemini.google.com`, OpenClaw, or bare polecat workers):
    - Session-wide `PreToolUse` on known prose-bearing user-facing send tools calls `POST ${HEARSAY_URL}/adjudicate` (1 refusal cap per turn).
    - Root-only `Stop` calls `POST ${HEARSAY_URL}/adjudicate` (1 block cap per turn via `stop_hook_active` / `continuationActive`), skipping subagents, non-`NO_TOOL_CALL` `agy` exits, active async handoff waits, succeeded gated outbound send tools, **and turns whose transcript already records a clean 4-lens (`logic`, `hearsay`, `axioms`, `summary`) `verify_claims` result with no subsequent tool call**.
    - `CF-Access-Client-Id` and `CF-Access-Client-Secret` headers are attached strictly when both `CF_ACCESS_CLIENT_ID` and `CF_ACCESS_CLIENT_SECRET` are set (zero defaults or fallback names).
- **Merged `userConfig`** (`manifest/plugin.json`, Claude client section): `pkb_mcp_url` (`PKB_MCP_URL`), `cf_access_client_id` (`CF_ACCESS_CLIENT_ID`), `cf_access_client_secret` (`CF_ACCESS_CLIENT_SECRET`), and `hearsay_url` (`HEARSAY_URL`). `CF_ACCESS_*` covers PKB and claim checker; tracing settings live on `plugins/tracing_claude`.

```mermaid
flowchart LR
    Skill["skills/rewrite: Register 1, the user"] -->|"Claude build appends it"| Style["output-styles/talking-to-the-user.md"]
    Skill -->|"agy/OpenClaw build appends it"| Rule["rules/talking-to-the-user.md"]
    Rule -->|"excluded from dist/ida-claude/rules/"| ClaudeDrop["No Claude subagent leakage"]
    Rule -->|"shipped in dist/ida-{agy,openclaw}/rules/"| AgyOC["agy & OpenClaw sessions"]
    Style -->|"force-for-plugin: true"| Main["Every main Claude Code session"]
    Skill -.->|"called by name"| Callers["Ida, /nope, /rewrite"]
    Main --> Reader(["User"])
    AgyOC --> Reader
    Callers --> Reader
```

## Additive Serious persona (`agents/ida.md`)

When launched with `--agent ida:ida` (Claude Code) or `--agent ida` (`agy`), Ida becomes the user's single point of contact. She never answers directly: both Ida and her twin run `hearsay_verify_claims` (MCP) verbatim on every incoming agent message (never on tool-call results), Ida writes the concise executive **Summary** under `/rewrite` and the active surface's fold rule, and the 4-lens `hearsay_verify_claims` check verifies **only `Summary`** before delivery on every surface.

1. **Ida** invokes `/reify` to determine the required workflow (applying `/reify`'s direct-execution exceptions for bare read-only questions and straightforward urgent in-session requests, while always composing costly, irreversible, or bulk-delete work), spawns one **twin** (`ida:ida`) asynchronously in the background with task requirements (+ omissions and why) and the verbatim request as _evidence_, and gives the user a brief acknowledgement.
2. **Her twin** checks caller authority (`Twin hand-off from Ida:`), runs `hearsay_verify_claims` (MCP) verbatim on Ida's hand-off on receipt, executes with native tools, skills, and helper subagents (running `hearsay_verify_claims` verbatim on every incoming subagent message), and returns its cited **Argument** only (opening with what was asked and its conclusion, with plain-English glosses for every ID, plus `{environment}`, `{version}`, and `{repo}` on `"Who you are"` turns).
3. **Ida** runs `hearsay_verify_claims` (MCP) verbatim on her twin's **Argument** on receipt (accept, fix an obvious uncontroversial error and re-check, or reject back to twin). She then drafts the concise executive **Summary** under `/rewrite` and the active surface's fold wrapper (`telegram://instructions` on Telegram; `talking-to-the-user.md` on Claude and `agy`/OpenClaw), citing relied-on primary sources plus Step 8's clean `(hearsay-<8hex>)` receipt handle below the fold (or inline under a length limit).
4. **Unified 4-lens summary check before delivery**: Across console, GUI, and channel surfaces (including Telegram), Ida passes **only the drafted `Summary`** (already citing Step 8's live `(hearsay-<8hex>)` handle so the service resolves **Argument** and its stated ask from RAM; refreshing Step 8 once if expired) into `hearsay_verify_claims(..., modules=["logic","hearsay","axioms","summary"])`, then delivers **only the passed `Summary`** verbatim retaining both `(hearsay-<8hex>)` handles (calling the channel's outbound send tool directly on Telegram). When `HEARSAY_URL` is set, root `Stop` detects the clean final 4-lens check (or succeeded gated outbound send) and skips duplicate `/adjudicate`.
5. **No loops & outage handling**: If repeated revision rounds fail to converge, Ida stops and reports the exact unresolved defects verbatim marked unchecked with no clean handle. When `hearsay_verify_claims` cannot run after one retry, verification delegates to a fresh independent subagent running `/hearsay` and marks any tool failure verbatim as unchecked.
6. **`/nope` redos** (`skills/nope/SKILL.md`): routes untrusted or hard-to-follow answers through a fresh twin, receipt-checks the fresh **Argument**, writes a new executive **Summary** under `/rewrite` citing the fresh **Argument**'s receipt handle, and runs the same Summary-only 4-lens `hearsay_verify_claims` check before delivering.
7. **`"Who you are"`**: routed through the twin as usual with `{environment}`, `{version}`, and `{repo}`, checked on receipt, summarized verbatim as the `"ida, the chaos goblin"` block citing both handles below the fold, and verified through the 4-lens summary check.

```mermaid
flowchart TD
    User(["User or Channel"])
    Hearsay[("Hearsay MCP Server")]
    Hooks["Optional ida hooks (HEARSAY_URL set)"]

    subgraph S1["1. Session Start"]
        Harness["Claude Code / Antigravity"] -->|"Load agents/ida.md + base layer"| Ida["Ida (ida:ida / ida)"]
    end

    subgraph S2["2. Async Hand-off & Twin Execution"]
        Ida -.->|"Runs /reify; async Workflow + verbatim Ask as evidence"| Twin["Twin (ida:ida / ida)"]
        Twin -.->|"On receipt: verify_claims(MCP)"| Hearsay
        Twin -.->|"Native tools, subagents, skills & workflows"| Work["Execution & Primary Sources"]
        Work -.->|"Subagent result -> verify_claims(MCP) on receipt"| Twin
    end

    subgraph S3["3. Argument Check & Summary Authoring"]
        Twin -.->|"Return cited Argument only"| Ida
        Ida -.->|"On receipt: verify_claims(MCP) on Argument; drafts /rewrite Summary"| Hearsay
        Hearsay -->|"hearsay-<8hex> + Argdown critique"| Ida
        Ida -.->|"Reject Argument: gaps, objections, or missing answers"| Twin
    end

    subgraph S4["4. Unified 4-Lens Summary Check"]
        Ida -.->|"Summary only (citing Step-8 handle) -> 4-lens verify_claims"| Hearsay
        Ida -.->|"Passed Summary + both (hearsay-<8hex>) handles (or channel send tool)"| Hooks
        Hooks -->|"PreToolUse on send tools; root Stop skips if clean 4-lens final"| Hearsay
        Hooks -->|"Delivered Summary"| User
    end

    User -->|"Deliver prompt or event"| Ida
```

Solid arrows (`-->`) mark mechanical harness, hook, or MCP responses; dashed arrows (`-.->`) mark instruction-directed or optional agent actions.

## What it depends on

- **Hearsay and PKB MCP server (`pkb`)**: `hearsay_verify_claims` (called on incoming agent messages and outgoing 4-lens summary checks), `hearsay_prose_style_guide` (for `/rewrite` Register 2 drafts), and `pkb_*` tools.
- **Optional outbound claim-check endpoint (`HEARSAY_URL`)**: HTTP `POST ${HEARSAY_URL}/adjudicate` for `PreToolUse` and root `Stop` hooks (authenticated with `CF-Access-Client-Id`/`CF-Access-Client-Secret` only when both `CF_ACCESS_CLIENT_*` variables are set).
- **Optional Claude-only channel plugins**: [`ida-telegram`](../ida-telegram/README.md) and [`telegram-group-channel`](../telegram-group-channel/README.md).

# ida

`ida` is the single universal academicOps plugin. It combines an **always-on base layer** (universal axioms, trimmed `CORE.md`, 24 on-demand skills, built-in AuDHD and executive-summary reply accommodations, root-only turn hooks, and optional `HEARSAY_URL` outbound claim-check hooks) with the additive **Serious persona** (`agents/ida.md`), enabled per session via `--agent ida:ida` on Claude Code or `--agent ida` on Antigravity (`agy`).

Session tracing (`tracing_claude` / `tracing_agy`) and Claude-only Telegram transports (`ida-telegram` and `telegram-group-channel`) ship as separate plugins.

## Always-on base layer

- **9 universal axioms** (`rules/{allow,environment,hard_deny,soft_deny,none}/*.md`): canonical home for the framework's universal axioms. `agy` and OpenClaw load them from the plugin; Claude Code copies `dist/ida-claude/rules/*.md` to `~/.claude/rules/aops/ida/`.
- **Trimmed `CORE.md`** (`CORE.md`): injected at `SessionStart` on interactive and unnamed sessions (omitted on named non-Ida agents and bare polecat workers). Covers tool and failure hygiene only; mandatory `/reify` orchestration lives in `agents/ida.md`.
- **Built-in AuDHD accommodations, executive-summary rules & exploratory-artifact hold** (authored once in `skills/rewrite/SKILL.md#Register 1: the user`):
  - On **Claude Code**, `output-styles/talking-to-the-user.md` (`force-for-plugin: true`, `keep-coding-instructions: true`) appends `skills/rewrite/SKILL.md#Register 1: the user` at build time and reaches every main session without leaking into subagents. `build/clients/claude.py` excludes `rules/talking-to-the-user.md` from `dist/ida-claude/rules/`.
  - On **`agy` and OpenClaw**, `rules/talking-to-the-user.md` appends the same `skills/rewrite/SKILL.md#Register 1: the user` section at build time (`expand_append_sections` in `build/clients/{agy,openclaw}.py`) because those adapters drop `output-styles/`, delivering identical AuDHD executive-function accommodations and the exploratory-artifact hold (`RequestFeedback: false`; approval authorizes only the named action).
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
    Skill -.->|"called by name"| Callers["Ida, telegram-ida, /nope, /rewrite"]
    Main --> Reader(["User"])
    AgyOC --> Reader
    Callers --> Reader
```

## Additive Serious persona (`agents/ida.md`)

When launched with `--agent ida:ida` (Claude Code) or `--agent ida` (`agy`), Ida becomes the user's single point of contact. She never answers directly: both Ida and her twin run `hearsay_verify_claims` (MCP) verbatim on every incoming agent message (never on tool-call results), Ida writes the user-facing **Summary** under `/rewrite`, and an independent non-author check verifies the **Summary** before delivery.

1. **Ida** runs `/reify` for multi-step, recurring, or tracked work (always including the pre-flight fact check before costly or irreversible runs) and hands one **twin** (`ida:ida`) per message or subject a task description and acceptance criteria (explicitly noting anything left out and why), plus the user's verbatim request attached strictly as _evidence_.
2. **Her twin** runs `hearsay_verify_claims` (MCP) verbatim on Ida's hand-off on receipt before starting work, executes with native tools, built-in subagents, skills, and workflows (running `hearsay_verify_claims` verbatim on every incoming subagent message), and returns its full cited **Argument** to Ida (opening with what was asked and its conclusion, plus primary sources, plain-language names for every cited ID, search bounds, caveats, and session facts on `"Who you are"` turns).
3. **Ida** runs `hearsay_verify_claims` (MCP) verbatim on her twin's **Argument** on receipt (accept, fix an obvious uncontroversial error and re-check, or reject back to twin). She then loads `/rewrite` fresh and writes the concise, bottom-line-first, cold-readable **Summary** herself under its AuDHD and executive-summary accommodations, citing relied-on primary sources plus her clean Step-2 `hearsay-<8hex>` receipt handle below the fold (or inline under a length limit).
4. **Non-author summary check before delivery**:
   - **Console / non-Telegram**: Ida passes **only the drafted Summary** (already citing Step 2's clean `hearsay-<8hex>` handle so the service resolves **Argument** and its stated ask from RAM) into 4-lens `hearsay_verify_claims(..., modules=["logic","hearsay","axioms","summary"])` (refreshing Step 2 once if its short-TTL handle expired) and retains Step 2's handle alongside Step 3's returned `(hearsay-<8hex>)` handle on the delivered reply. When `HEARSAY_URL` is set, root `Stop` detects that clean final 4-lens result and skips duplicate `/adjudicate`.
   - **Telegram**: Ida hands the exact Telegram send calls (**Summary** only, with her clean Step-2 `hearsay-<8hex>` handle), the ask, and twin's checked **Argument** to `ida-telegram:telegram-ida`, which checks send authorization, conciseness, AuDHD accommodations, cold-readability, and channel formatting via `/hearsay` + `/rewrite`, then posts **only the message** if it passes. Returned send acknowledgements are tool-call results and are not hearsay-checked.
5. **No loops & outage handling**: If repeated revision rounds fail to converge, Ida stops and reports the exact unresolved defects verbatim with no clean handle. When `hearsay_verify_claims` cannot run, the chain verifies by reading and delivers marked unchecked with the tool's verbatim error (or no-tool notice) and no clean handle.
6. **`/nope` redos** (`skills/nope/SKILL.md`): routes untrusted or hard-to-follow answers through a fresh twin, receipt-checks the fresh **Argument**, writes a new **Summary** under `/rewrite` citing Step 2's receipt handle, and runs the same Summary-only 4-lens `hearsay_verify_claims` check on console (or `telegram-ida` on Telegram).
7. **`"Who you are"`**: routed through the twin as usual with environment, `ida` plugin version, and repo as session facts, checked on receipt, summarized verbatim as the `"ida, the chaos goblin"` block citing Step 2's receipt handle below the fold, and verified through the summary check.

```mermaid
flowchart TD
    User(["User or Channel"])
    Hearsay[("Hearsay MCP Server")]
    Hooks["Optional ida hooks (HEARSAY_URL set)"]

    subgraph S1["1. Session Start"]
        Harness["Claude Code / Antigravity"] -->|"Load agents/ida.md + base layer"| Ida["Ida (ida:ida / ida)"]
    end

    subgraph S2["2. Downward Hand-off & Twin Execution"]
        Ida -.->|"Runs /reify; task + criteria (+ omissions) + verbatim ask as evidence"| Twin["Twin (ida:ida / ida)"]
        Twin -.->|"On receipt: verify_claims(MCP)"| Hearsay
        Twin -.->|"Native tools, subagents, skills & workflows"| Work["Execution & Primary Sources"]
        Work -.->|"Subagent result -> verify_claims(MCP) on receipt"| Twin
    end

    subgraph S3["3. Argument Check & Summary Authoring"]
        Twin -.->|"Return full cited Argument"| Ida
        Ida -.->|"On receipt: verify_claims(MCP) on Argument; writes /rewrite Summary"| Hearsay
        Hearsay -->|"hearsay-<8hex> + Argdown critique"| Ida
        Ida -.->|"Reject Argument: gaps, objections, or missing answers"| Twin
    end

    subgraph S4["4. Non-Author Summary Check"]
        Ida -.->|"Console: 4-lens verify_claims(logic, hearsay, axioms, summary)"| Hearsay
        Ida -.->|"Telegram: Summary + ask + checked Argument"| TG["ida-telegram:telegram-ida"]
        TG -.->|"Checks via /hearsay + /rewrite; posts message only"| Hooks
        Ida -.->|"Console: passed Summary + (hearsay-<8hex>)"| Hooks
        Hooks -->|"Root Stop fast-path skips if clean 4-lens final; else POST /adjudicate"| Hearsay
        Hooks -->|"Delivered Summary"| User
    end

    User -->|"Deliver prompt or event"| Ida
```

Solid arrows (`-->`) mark mechanical harness, hook, or MCP responses; dashed arrows (`-.->`) mark instruction-directed or optional agent actions.

## What it depends on

- **Hearsay and PKB MCP server (`pkb`)**: `hearsay_verify_claims` (called by Ida, her twin, and console 4-lens summary checks), `hearsay_prose_style_guide` (for `/rewrite` Register 2 drafts), and `pkb_*` tools.
- **Optional outbound claim-check endpoint (`HEARSAY_URL`)**: HTTP `POST ${HEARSAY_URL}/adjudicate` for `PreToolUse` and root `Stop` hooks (authenticated with `CF-Access-Client-Id`/`CF-Access-Client-Secret` only when both `CF_ACCESS_CLIENT_*` variables are set).
- **Optional Claude-only channel plugins**: [`ida-telegram`](../ida-telegram/README.md) and [`telegram-group-channel`](../telegram-group-channel/README.md).

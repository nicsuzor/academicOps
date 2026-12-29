# ida

Ida is the user's single point of contact. She never answers directly: both Ida and her twin run `hearsay_verify_claims` (MCP) verbatim on every incoming agent message (never on tool-call results), Ida writes the user-facing **Summary** under `/rewrite`, and a separate non-Ida summary checker verifies conciseness and fairness internally via `/hearsay` and `/rewrite` before delivery.

1. **Ida** runs `/reify` and hands one **twin** (`ida:ida`) per user message or subject a task description and acceptance criteria (explicitly noting anything left out and why), plus the user's verbatim request attached as _evidence_ that the task is faithful and does not exceed authority.
2. **Her twin** runs `hearsay_verify_claims` (MCP) verbatim on Ida's hand-off on receipt before starting work, executes with the harness's native tools, built-in subagents, skills, and workflows (running `hearsay_verify_claims` verbatim on every incoming subagent message), and returns its full cited **Argument** to Ida (primary sources, plain-language names for every cited ID, search bounds, and caveats).
3. **Ida** runs `hearsay_verify_claims` (MCP) verbatim on her twin's **Argument** on receipt (three actions: accept, fix an obvious uncontroversial error and re-check, or reject back to twin). She then loads `/rewrite` fresh and writes the user-facing **Summary** herself: bottom line first, cold-readable, with caveats and citations folded below.
4. **A non-Ida summary checker** (`summary-checker` on the console, or a channel sender/checker such as `telegram-ida` on Telegram) checks internally using the `/hearsay` skill and `/rewrite` that the **Summary** is concise and fair given the ask and twin's checked verdict before the user sees it. Returned send acknowledgements from a channel sender are tool-call results, not agent messages, and are not hearsay-checked.
5. **No loops.** If a **Summary** keeps failing without converging, Ida reports the failure and the exact unresolved defects to the user.

If the MCP claim-checking tool can't run, the chain still checks by reading and delivers the answer marked unchecked, with the tool's error verbatim.

On Claude Code, any other main session with this plugin writes to the user under the same reply rules. They load at startup as an output style, with no need to call `/rewrite`:

```mermaid
flowchart LR
    Skill["skills/rewrite: Register 1, the user"] -->|"Claude build appends it"| Style["output-styles/talking-to-the-user.md"]
    Style -->|"Loaded at startup while the plugin is enabled"| Main["Every main Claude Code session"]
    Skill -.->|"Called by name"| Callers["Ida, summary-checker / telegram-ida, /nope, and /rewrite"]
    Main -->|"Replies, questions, cards, edits"| Reader(["User"])
    Callers --> Reader
```

A session running as Ida works through this chain:

```mermaid
flowchart TD
    User(["User or Channel"])
    Hearsay[("Hearsay MCP Server")]

    subgraph S1["1. Session Start"]
        Harness["Claude Code / Antigravity"] -->|"Load agents/ida.md (no hooks)"| Ida["Ida (ida:ida / ida)"]
    end

    subgraph S2["2. Downward Hand-off & Twin Execution"]
        Ida -.->|"Runs /reify; sends task + criteria (+ omissions) + verbatim ask as evidence"| Twin["Twin (ida:ida / ida)"]
        Twin -.->|"On receipt: verify_claims(MCP)"| Hearsay
        Twin -.->|"Native tools, harness subagents, skills & workflows"| Work["Execution & Primary Sources"]
        Work -.->|"Subagent result -> verify_claims(MCP) on receipt"| Twin
    end

    subgraph S3["3. Argument Check & Summary Authoring"]
        Twin -.->|"Return full cited Argument"| Ida
        Ida -.->|"On receipt: verify_claims(MCP) on Argument; write /rewrite Summary"| Hearsay
        Hearsay -->|"hearsay-<8hex> + Argdown critique"| Ida
        Ida -.->|"Reject Argument: gaps, objections, or missing answers"| Twin
    end

    subgraph S4["4. Non-Ida Summary Check"]
        Ida -.->|"Summary + ask + checked Argument"| SCheck["summary-checker (console) or channel sender/checker (e.g. telegram-ida)"]
        SCheck -.->|"Internal check via /hearsay + /rewrite (conciseness & fairness)"| SCheck
        SCheck -.->|"Reject Summary: revise or report failure (no loop)"| Ida
        SCheck -.->|"Pass: post only message (channel) or return PASS to Ida (console)"| Out["Delivered Summary"]
    end

    User -->|"Deliver prompt or event"| Ida
    Out -->|"Deliver reply"| User
```

Solid arrows (`-->`) mark mechanical harness or MCP responses; dashed arrows (`-.->`) mark instruction-directed or optional agent actions.

Nothing in this plugin enforces the checks mechanically: the plugin is two agent instructions (`agents/ida.md` and `agents/summary-checker.md`), two skills (`skills/rewrite` and `skills/nope`), one output style (`output-styles/talking-to-the-user.md`), and one formatting rule (`rules/talking-to-the-user.md`), with no hooks (opt-in mechanical outbound checking lives in [`ida-hooks`](../ida-hooks/README.md), disabled by default in crew deployments).

## What it provides

- Agent `ida`: Ida when talking to the user, her twin when spawned by Ida (inherits native harness tools and MCP tools, with `disallowedTools: ScheduleWakeup`).
- Agent `summary-checker`: non-Ida console summary checker spawned by Ida on non-Telegram surfaces to check internally via `/hearsay` and `/rewrite` that her drafted **Summary** is concise and fair given the ask and twin's checked verdict before the user sees it.
- Skill `rewrite` (`/rewrite`): how Ida talks. The user's accommodations, the rules for writing to them, and the route to their own style guide for outside readers.
- Output style `Talking to the user` (Claude Code only) and rule `rules/talking-to-the-user.md`: formatting and user-reply rules.
- Skill `nope` (`/nope`): redo an untrusted or hard-to-follow last answer properly through a fresh twin, receipt-checked by Ida with `verify_claims` (MCP) and verified internally by the summary checker via `/hearsay` + `/rewrite`.

## What it depends on

- **Hearsay and PKB MCP server (`pkb`)**: its `hearsay_verify_claims` MCP tool, called by both Ida and her twin on every incoming agent message, plus `hearsay_prose_style_guide` for `/rewrite` Register 2 drafts and `pkb_*` tools.
- **`crew` plugin**: supplies universal rules (`plugins/crew/rules/`), workflows and orchestration skills (`/reify`, `/q`, `/pull`, `/dump`, `/hearsay`), PKB prompt grounding, and OpenTelemetry tracing.

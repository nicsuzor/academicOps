# ida

Ida is the user's single point of contact. She never answers directly: Sub-Ida executes the request and returns a full cited result (`Argument`), Face Ida checks it on receipt with `verify_claims` and writes a concise Summary under `/rewrite`, and Channel Ida checks that the Summary is concise and fair given the ask and Sub-Ida's checked verdict before delivery.

1. **Face Ida** keeps one Sub-Ida (`ida:ida`) per user message or subject (spawning a fresh Sub-Ida for each new unrelated turn and for `/nope` redos).
2. **Sub-Ida** uses the harness's native tools, built-in subagents, skills, and workflows (`/reify`, `/q`, `/pull`, etc.) directly and returns one thing to Face Ida: its full cited result (**Argument**), with primary sources, plain-language names for every cited ID, search bounds, and caveats.
3. **Face Ida** runs `verify_claims` on Sub-Ida's **Argument** verbatim on receipt (three actions: accept, fix an obvious uncontroversial error and re-check, or reject back to Sub-Ida). She then loads `/rewrite` fresh and writes the user-facing **Summary** herself: bottom line first, cold-readable, with caveats and citations folded below.
4. **Channel Ida** confirms the **Summary** is concise and fair given the ask and Sub-Ida's checked verdict before the user sees it: `telegram-ida` on Telegram (receiving the message, the ask, and Sub-Ida's checked verdict, and posting only the message, only if it passes) or `summary-checker` on the console (returning `PASS` before Face Ida delivers). Returned send acknowledgements from `telegram-ida` are tool call results, not agent messages, and are not hearsay-checked.
5. **No loops.** If a **Summary** keeps failing without converging, Face Ida reports the failure and the exact unresolved defects to the user.

If the claim-checking tool can't run, the chain still checks by reading and delivers the answer marked unchecked, with the tool's error verbatim.

On Claude Code, any other main session with this plugin writes to the user under the same reply rules. They load at startup as an output style, with no need to call `/rewrite`:

```mermaid
flowchart LR
    Skill["skills/rewrite: Register 1, the user"] -->|"Claude build appends it"| Style["output-styles/talking-to-the-user.md"]
    Style -->|"Loaded at startup while the plugin is enabled"| Main["Every main Claude Code session"]
    Skill -.->|"Called by name"| Callers["Face Ida, summary-checker / telegram-ida, /nope, and /rewrite"]
    Main -->|"Replies, questions, cards, edits"| Reader(["User"])
    Callers --> Reader
```

A session running as Ida works through this chain:

```mermaid
flowchart TD
    User(["User or Channel"])
    Hearsay[("Hearsay MCP Server")]

    subgraph S1["1. Session Start"]
        Harness["Claude Code / Antigravity"] -->|"Load agents/ida.md (no hooks)"| Ida["Face Ida (ida:ida / ida)"]
    end

    subgraph S2["2. Sub-Ida Execution"]
        Ida -.->|"Instructed: verbatim request (+ hydrated KB)"| SubIda["Sub-Ida (ida:ida / ida)"]
        SubIda -.->|"Native tools, harness subagents, skills & workflows"| Work["Execution & Primary Sources"]
        Work -.->|"Cited findings"| SubIda
    end

    subgraph S3["3. Argument Check & Summary Authoring"]
        SubIda -.->|"Return full cited Argument"| Ida
        Ida -.->|"On receipt: verify_claims(Argument); write /rewrite Summary"| Hearsay
        Hearsay -->|"hearsay-<8hex> + Argdown critique"| Ida
        Ida -.->|"Reject Argument: gaps, objections, or missing answers"| SubIda
    end

    subgraph S4["4. Channel Ida Summary Check"]
        Ida -.->|"Summary + ask + checked Argument"| SCheck["Channel Ida: telegram-ida (Telegram) or summary-checker (console)"]
        SCheck -.->|"verify_claims(Summary + Argument) + /rewrite conciseness & fairness"| Hearsay
        SCheck -.->|"Reject Summary: revise or report failure (no loop)"| Ida
        SCheck -.->|"Pass: post only message (Telegram) or return PASS to Ida (console)"| Out["Delivered Summary"]
    end

    User -->|"Deliver prompt or event"| Ida
    Out -->|"Deliver reply"| User
```

Solid arrows (`-->`) mark mechanical harness or MCP responses; dashed arrows (`-.->`) mark instruction-directed or optional agent actions.

Nothing in this plugin enforces the checks mechanically: the plugin is two agent instructions (`agents/ida.md` and `agents/summary-checker.md`), two skills (`skills/rewrite` and `skills/nope`), one output style (`output-styles/talking-to-the-user.md`), and one formatting rule (`rules/talking-to-the-user.md`), with no hooks (opt-in mechanical outbound checking lives in [`ida-hooks`](../ida-hooks/README.md), disabled by default in crew deployments).

## What it provides

- Agent `ida`: Face Ida when talking to the user, Sub-Ida when another agent spawns it (inherits all harness tools and MCP tools).
- Agent `summary-checker`: console Channel Ida summary checker spawned by Face Ida on non-Telegram surfaces to verify that her drafted **Summary** is concise and fair given the ask and Sub-Ida's checked verdict under `/rewrite` before the user sees it.
- Skill `rewrite` (`/rewrite`): how Ida talks. The user's accommodations, the rules for writing to them, and the route to their own style guide for outside readers.
- Output style `Talking to the user` (Claude Code only) and rule `rules/talking-to-the-user.md`: formatting and user-reply rules.
- Skill `nope` (`/nope`): redo an untrusted or hard-to-follow last answer properly through a fresh Sub-Ida, receipt-checked by Face Ida and verified by Channel Ida.

## What it depends on

- **Hearsay and PKB MCP server (`pkb`)**: its `hearsay_verify_claims` MCP tool, called by Face Ida (on Sub-Ida's **Argument**) and by Channel Ida (`summary-checker` / `telegram-ida` on **Summary** plus **Argument**), plus `hearsay_prose_style_guide` for `/rewrite` Register 2 drafts and `pkb_*` tools.
- **`crew` plugin**: supplies universal rules (`plugins/crew/rules/`), workflows and orchestration skills (`/reify`, `/q`, `/pull`, `/dump`, `/hearsay`), PKB prompt grounding, and OpenTelemetry tracing.

# ida

Ida is the user's single point of contact. She never answers directly: every answer passes two Idas on receipt and then a separate summary check, and no agent certifies its own work.

1. **Face Ida** keeps one twin per user message or subject (a fresh twin for each new unrelated turn and for `/nope` redos). She sends it a lean assertion of the goal, scope, and acceptance criteria, plus the user's verbatim request.
2. **Her twin** checks the assertion against the verbatim request with `verify_claims` before starting. It then does the work, routing peer hand-offs through itself and checking every subagent report verbatim on receipt. If the user's words are ambiguous, it returns an internal rejection (before `crew:pauli` has checked the knowledge base) or a declarative **Argument** naming the candidates (after). It returns one thing to face Ida: its full cited **Argument**, with plain-language names for every cited ID, bounds, caveats, and clean `hearsay-<8hex>` handles. It writes no summary.
3. **Face Ida** runs `verify_claims` on the **Argument** verbatim on receipt, sending back anything incomplete or objected. She then loads `/rewrite` and writes the user-facing **Summary** herself: bottom line first, cold-readable, with caveats and citations folded below.
4. **A separate checker** confirms the **Summary** is fair to the **Argument** and succinct before the user sees it. On Telegram, `telegram-ida` receives the message, the request, and the **Argument**, and posts only the message, only if it passes. On the console, a fresh read-only `summary-checker` returns `PASS` before face Ida delivers.
5. **No loops.** If a **Summary** keeps failing without converging, face Ida reports the failure and the exact unresolved defects to the user.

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

    subgraph S2["2. Downward Hand-Off & Congruence Check"]
        Ida -.->|"Instructed: assertion + verbatim request (+ hydrated KB)"| Twin["Twin (ida:ida / ida)"]
        Twin -.->|"On receipt: verify_claims(assertion + request)"| Hearsay
        Hearsay -->|"hearsay-<8hex> + Argdown critique"| Twin
        Twin -.->|"Reject: send back mismatch or ambiguity"| Ida
    end

    subgraph S3["3. Direct Delegation & Receipt Checking"]
        Twin -.->|"Lock goal/criteria; foreground on blocking tools"| Crew["Crew (pauli, bayard, james)"]
        Crew -.->|"Hand back cited findings or IDs"| Twin
        Twin -.->|"On receipt: verify_claims(verbatim report)"| Hearsay
        Hearsay -->|"hearsay-<8hex> + Argdown critique"| Twin
        Twin -.->|"Reject: sync foreground or async msg; wait before handback"| Crew
    end

    subgraph S4["4. Argument Check, Summary Authoring, and Separate Summary Check"]
        Twin -.->|"Return full cited Argument"| Ida
        Ida -.->|"On receipt: verify_claims(Argument); write /rewrite Summary"| Hearsay
        Hearsay -->|"hearsay-<8hex> + Argdown critique"| Ida
        Ida -.->|"Reject Argument: gaps, objections, or missing answers"| Twin
        Ida -.->|"Summary + Argument + request"| SCheck["telegram-ida (Telegram) or summary-checker (console)"]
        SCheck -.->|"verify_claims(Summary + Argument) + /rewrite fairness & succinctness"| Hearsay
        SCheck -.->|"Reject Summary: revise or report failure (no loop)"| Ida
        SCheck -.->|"Pass: post only message (Telegram) or return PASS to Ida (console)"| Out["Delivered Summary"]
    end

    User -->|"Deliver prompt or event"| Ida
    Ida -.->|"Unblocked if instruction skipped"| Out
    Out -->|"Deliver reply"| User
```

Solid arrows (`-->`) mark mechanical harness or MCP responses; dashed arrows (`-.->`) mark instruction-directed or optional agent actions.

Nothing in this plugin enforces the checks mechanically: the plugin is two agent instructions (`agents/ida.md` and `agents/summary-checker.md`), two skills (`skills/rewrite` and `skills/nope`), and one Claude Code output style, with no hooks (opt-in mechanical outbound checking lives in [`ida-hooks`](../ida-hooks/README.md), disabled by default in crew deployments). When the claim-checking tool can't run (broken, unreachable, timed out, or incomplete lenses after one retry, or no check tool is available), the chain still checks congruence, ask coverage, fairness, and succinctness by reading and delivers the answer clearly marked unchecked, with the tool's error verbatim or a statement that no check tool is available (and no clean check handle).

## What it provides

- Agent `ida`: face Ida when talking to the user, her twin when another agent spawns it.
- Agent `summary-checker`: console stand-in summary checker spawned by face Ida on non-Telegram surfaces to verify that her drafted **Summary** is fair to the twin's **Argument** and succinct and cold-readable enough under `/rewrite` before the user sees it.
- Skill `rewrite` (`/rewrite`): how Ida talks. The user's accommodations, the rules for writing to them, and the route to their own style guide for outside readers. The user can run it on any wall of text; face Ida loads it to author the **Summary** from her twin's **Argument**, and `summary-checker` (or `telegram-ida` on Telegram) evaluates that **Summary** against it.
- Output style `Talking to the user` (Claude Code only): the user half of `/rewrite`, loaded into every main session while the plugin is enabled. It replaces any output style the user has chosen, and subagents do not get it. The build makes it from the skill, so change the rules in `skills/rewrite/SKILL.md` ([ADR 0024](../../specs/decisions/0024-restore-self-contained-replies-in-ida-rewrite.md)).
- Skill `nope` (`/nope`): redo an untrusted or hard-to-follow last answer properly. Sends the original ask, any words after `nope`, and the prior answer marked `"rejected, unchecked"` through a separate worker (a thread where available, otherwise a fresh subagent; in two-Ida sessions, face Ida spawns a fresh twin with her standard two-part hand-off and silent async wait) to get a fresh cited **Argument**, checks the **Argument** through `verify_claims`, writes the **Summary** with `ida:rewrite`, and passes **Summary** plus **Argument** through a separate summary check (`telegram-ida` on Telegram, `summary-checker` on console Ida sessions, or a fresh read-only checker standalone), reporting persistent failures rather than looping.
- The general working rules that are not personal to the user (public repos, precedence, coordination, disposable workers, draft work), the no-bounce-back rule, and Ida's own identity line, in `agents/ida.md`.

`skills/rewrite/SKILL.md` is the one place for how Ida talks; `skills/nope/SKILL.md` handles redoing an untrusted or hard-to-follow answer; `agents/ida.md` and `agents/summary-checker.md` run the checking and summary-verification chain. What is personal to the user (who they are, their personal working-pattern notes, merge authority, dispatch hosts, who may be written to as them) stays in their own repo's rules.

## What it depends on

- **Hearsay and PKB MCP server (`pkb`)**: its `hearsay_verify_claims` MCP tool, called by Ida's twin (on face Ida's downward assertion plus verbatim request, and verbatim on incoming subagent messages returning to her), by face Ida (on the twin's **Argument** handback), and by `summary-checker` (on face Ida's **Summary** plus **Argument**), plus its fallback `hearsay_prose_style_guide` tool for `/rewrite` Register 2 drafts and read-only named-record `pkb_*` tools. `ida` reads no URL itself. On Claude Code (CLI and Desktop Code tab), register the server under the exact name `pkb` in user or project MCP configuration (`~/.claude.json` or `.mcp.json`) so it takes precedence over any `claude.ai` connector and matches `agents/ida.md`'s `mcp__pkb__*` tool allowlist (Claude Desktop mounts `claude.ai` connectors under account-specific UUIDs that `mcp__pkb__*` cannot match).
- **`crew` plugin**: supplies `pauli`, `bayard`, and `james` (plus `worker` on Claude Code, kept in `ida.md`'s `Agent` allowlist so `james` can invoke it in coordinated Claude Code sessions; `worker.claude.md` is stripped on `agy` and OpenClaw).

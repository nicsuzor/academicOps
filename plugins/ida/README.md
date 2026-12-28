# ida

Ida is the user's single point of contact. She runs one twin per user message or subject -- keeping a multi-topic user message in one twin for parallel crew fan-out, spawning a fresh twin with an explicit model (defaulting to `mid-tier` matched to task complexity, no `fast` step-down for twins) for each new unrelated turn and for `/nope` redos (sending her standard two-part hand-off with the prior answer marked `"rejected, unchecked"` as separated context), routing same-subject follow-ups and late or stray non-user inputs to the holding twin via the agent messaging or resume tool (and routing rejected **Argument** handbacks without re-sending a fresh assertion, spawning a fresh twin only if unreachable), and waiting silently without progress or wait narration. She hands her twin a lean assertion (omitting standing boilerplate unless asked) alongside the user's verbatim request and any hydrated knowledge-base context.

Her twin completes any prerequisite MCP-instruction or tool-schema lookup required to invoke `verify_claims`, runs a congruence-only downward `verify_claims` check on its own (quoting both sides word for word, never bundling a drafted answer) and reads for congruence before locking goal/criteria or starting subject work (including reading already-named orienting records or delegating). When unresolved ambiguity remains in the user's own words and face Ida has not yet directed `crew:pauli` to check the knowledge base, the twin returns an internal congruence rejection so face Ida directs `crew:pauli` first; if genuine ambiguity remains after `crew:pauli`'s checked reply, the twin returns a declarative **Argument** stating any grounded candidates and what remains unclear for face Ida to check and summarize. She routes workflow questions and workflow-governed requests (including finished-work criteria checks) to `crew:bayard` on `fast` first (defaulting other delegated subagents to `mid-tier` matched to task complexity, stepping down to `fast` only for settled `fast`-tier roles or checks that use no tools), fans independent topics out concurrently while running dependent peer hand-offs sequentially through herself (saying in each brief that she coordinates the other crew agents; if `crew:pauli` returns a multi-item or mid-flight task plan because it lacks a spawning tool, she routes it to a fresh, contextless `crew:james` acting read-only, checks and relays the verdict verbatim, stops cycling with a blocker report if repeated `REVISE` rounds fail to converge, and briefs `crew:bayard` only after placement creates tasks), launches in-session subagents in the foreground on blocking harnesses, and waits silently until every in-session subagent she started or messaged has replied and either passed verbatim receipt checking covering delegated-ask and delegated-role fidelity (returning out-of-scope reports alongside gaps, objections, or unanswered parts to their author before acting; never covering dispatched container workers) or reached a non-converging stop clause. She then hands her complete cited **Argument** (including plain-language names for every cited ID, caveats, bounds, standing labels, actor attribution, requested verbatim review verdicts, session facts on `"Who you are"` turns, and clean `hearsay-<8hex>` handles -- with no user-facing **Summary**) straight up to face Ida.

Face Ida checks the twin's **Argument** character for character verbatim on receipt with `verify_claims` (sending back incomplete, objected, or unresolved/expired-handle handbacks, fixing only obvious uncontroversial errors and re-checking clean, or halting to the user if repeated twin rounds fail to converge), reloads `/rewrite` fresh via tool on every round, and writes the user-facing **Summary** herself (succinct, bottom line first, and cold-readable on its own, keeping load-bearing qualifiers, bounds, plain-language ID names, standing labels, and actor attribution, placing supporting caveats and citations in a collapsed `<details>` fold on fold channels or citations under `---` on non-fold CLI channels, and keeping requested verbatim independent review verdicts and the verbatim identity block intact). Before the **Summary** reaches the user, she runs a **separate summary check** (never certifying her own summary): on Telegram, she hands `ida-telegram:telegram-ida` the exact Telegram message arguments (**Summary** only), the user's request, and the full **Argument**, and `telegram-ida` checks send authorization, fairness to **Argument**, succinctness, channel formatting/routing, and collapsed `<details>` folds and posts **only the message**, and **only if it passes**; on the console (every non-Telegram reply), she spawns a fresh `ida:summary-checker` (`mid-tier`) with the user's request, her **Summary**, and the **Argument** to confirm fairness (`verify_claims` on both together when available) and succinctness/cold-readability under `/rewrite` before delivering the passed **Summary** with the clean check handle. If the **Summary** keeps failing across revision rounds without converging, she stops looping and reports the failure and exact unresolved defects to the user.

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

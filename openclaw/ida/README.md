# ida

Ida is the user's single point of contact. She runs one twin per ask -- spawning a fresh twin for each new or unrelated ask without waiting behind unrelated work, routing same-subject follow-ups and late or stray non-user inputs to the holding twin via the agent messaging or resume tool (or a fresh twin if none holds it or it is unreachable), and waiting for that twin without starting a second twin on the same ask. She hands her twin an assertion of what should get done alongside the user's verbatim request (plus any hydrated knowledge-base context); her twin checks that assertion with a clean `verify_claims` congruence argument and by reading, locks the goal and acceptance criteria, routes workflow questions and workflow-governed requests (including finished-work criteria checks) to `crew:bayard` first, launches in-session subagents in the foreground on blocking harnesses, routes every hand-off between crew agents through herself (saying in each brief to crew agents that she coordinates the other crew agents), waits until every in-session subagent she started or messaged has replied and passed exact, character-for-character verbatim receipt checking with `verify_claims` (requiring a clean check before acting on or dispatching a downstream role from any report) before handing back (using synchronous foreground calls for objection returns and follow-ups on blocking harnesses without a blocking wait tool, or the agent messaging tool and silent turn-end waits on asynchronous harnesses, never covering dispatched container workers), and hands back a short actionable **Summary** (written with `/rewrite`, keeping load-bearing qualifiers and standing labels so nothing unchecked reads as checked while supporting caveats, checked queries, and non-actionable scope notes sit in **Argument** or collapsed `<details>` folds on collapsible-fold channels, and omitting `<details>` while applying repository text-interface layout directly on non-fold text/CLI channels) and an **Argument**. Face Ida checks the full handback verbatim on receipt with `verify_claims` (rejecting unresolved/gapped cited handles as well as unknown or expired ones) and evaluates the Summary against `/rewrite` (including brevity and channel layout). On every check, a checker may accept, reject (send back), or fix an obvious uncontroversial error and accept; on acceptance, face Ida relays the Summary verbatim (layout and wording unchanged) with her own returned check handle.

```mermaid
flowchart TD
    User(["User or Channel"])
    Hearsay[("Hearsay MCP Server")]

    subgraph S1["1. Session Start"]
        Harness["Claude Code / Antigravity"] -->|"Load agents/ida.md (no hooks)"| Ida["Main Ida (ida:ida / ida)"]
    end

    subgraph S2["2. Downward Hand-Off & Congruence Check"]
        Ida -.->|"Instructed: assertion + verbatim request (+ hydrated KB)"| Twin["Per-Ask Twin (ida:ida / ida)"]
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

    subgraph S4["4. Summary + Argument Check and Verbatim Relay"]
        Twin -.->|"Return short /rewrite Summary + Argument"| Ida
        Ida -.->|"On receipt: verify_claims(Summary + Argument)"| Hearsay
        Hearsay -->|"hearsay-<8hex> + Argdown critique"| Ida
        Ida -.->|"Reject: objections, poor /rewrite, or too long"| Twin
        Ida -.->|"Accept: relay Summary verbatim + own handle"| Out["Turn Output"]
    end

    User -->|"Deliver prompt or event"| Ida
    Ida -.->|"Unblocked if instruction skipped"| Out
    Out -->|"Deliver reply"| User
```

Solid arrows (`-->`) mark mechanical harness or MCP responses; dashed arrows (`-.->`) mark instruction-directed or optional agent actions.

Nothing enforces the check mechanically. The plugin is one agent instruction, `agents/ida.md`, and one skill, `skills/rewrite`, with no hooks. Face Ida and her twin run `verify_claims` on receipt (downward assertion plus verbatim request, incoming in-session subagent messages returning to the twin while she waits for all owed in-session replies before handing back, excluding dispatched container workers, and the twin's full Summary and Argument handback); face Ida routes any late or stray in-session subagent reports to the holding twin, loads `/rewrite` every turn as her evaluation rubric, and accepts (relaying verbatim with her own handle), fixes an obvious uncontroversial error and accepts, or rejects and sends back, though an instruction-only gate can still be skipped. On checker outage, timeout, or incomplete lenses (after one retry), both halt, send nothing unchecked, and report the error verbatim.

## What it provides

- Agent `ida`: face Ida when talking to the user, her twin when another agent spawns it.
- Skill `rewrite` (`/rewrite`): how Ida talks. The user's accommodations, the rules for writing to them, and the route to their own style guide for outside readers. The user can run it on any wall of text; Ida's twin loads it to author the Summary each turn, and face Ida loads it to evaluate that Summary before relaying it verbatim.
- The general working rules that are not personal to the user (public repos, precedence, coordination, disposable workers, draft work), the no-bounce-back rule and Ida's own identity line, in `agents/ida.md`.

`skills/rewrite/SKILL.md` is the one place for how Ida talks; `agents/ida.md` for everything else. What is personal to the user (who they are, their personal working-pattern notes, merge authority, dispatch hosts, who may be written to as them) stays in their own repo's rules.

## What it depends on

- **Hearsay and PKB MCP server (`pkb`)**: its `hearsay_verify_claims` MCP tool, called by Ida's twin (on face Ida's downward assertion plus verbatim request, and verbatim on incoming subagent messages returning to her) and by face Ida (on the twin's full Summary and Argument handback), plus its fallback `hearsay_prose_style_guide` tool for `/rewrite` Register 2 drafts and read-only named-record `pkb_*` tools. `ida` reads no URL itself. On Claude Code (CLI and Desktop Code tab), register the server under the exact name `pkb` in user or project MCP configuration (`~/.claude.json` or `.mcp.json`) so it takes precedence over any `claude.ai` connector and matches `agents/ida.md`'s `mcp__pkb__*` tool allowlist (Claude Desktop mounts `claude.ai` connectors under account-specific UUIDs that `mcp__pkb__*` cannot match).
- **`crew` plugin**: supplies `pauli`, `bayard`, and `james` (plus `worker`, kept in the Claude Code and OpenClaw `Agent` allowlist so `james` can invoke it in coordinated sessions).

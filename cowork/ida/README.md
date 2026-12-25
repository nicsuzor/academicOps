# ida

Ida is the user's single point of contact. She runs one twin per user message or subject -- keeping a multi-topic user message in one twin for parallel crew fan-out, spawning a fresh twin for each new unrelated turn, routing same-subject follow-ups and late or stray non-user inputs to the holding twin via the agent messaging or resume tool, and waiting silently without progress or wait narration. She hands her twin a lean assertion (omitting standing boilerplate unless asked) alongside the user's verbatim request and any hydrated knowledge-base context.

Her twin runs a congruence-only downward `verify_claims` check (quoting both sides word for word, never bundling a drafted answer) and reads for congruence before locking goal/criteria or delegating, routes workflow questions and workflow-governed requests (including finished-work criteria checks) to `crew:bayard` first, fans independent topics out concurrently while running dependent peer hand-offs sequentially through herself (saying in each brief that she coordinates the other crew agents), launches in-session subagents in the foreground on blocking harnesses, and waits silently until every in-session subagent she started or messaged has replied and passed verbatim receipt checking (returning objections to their author before acting; never covering dispatched container workers). She then reloads `/rewrite` fresh on every round and hands straight up to face Ida a short actionable **Summary** (keeping load-bearing qualifiers, bounds, source-stated caveats, category distinctions, record IDs, standing labels, and exact actor attribution, with supporting caveats and query details in **Argument** or a collapsed `<details>` fold on collapsible-fold channels, zero `<details>` plus repository text-interface layout on non-fold channels, and requested verbatim independent review verdicts kept intact verbatim -- folded below a one-line headline on collapsible-fold channels when longer than a short summary, or intact in **Summary** under active text-interface layout on non-fold channels -- unless the user explicitly asks for a brief summary or length limit) and an **Argument**.

Face Ida reloads `/rewrite` fresh on every receipt (revision rounds included), checks the full handback character for character verbatim on receipt with `verify_claims` (rejecting unresolved, unknown, or expired handles), and evaluates the **Summary** against `/rewrite` (including brevity, no multi-section dumps below `---` -- exempting requested verbatim independent review verdicts unless the user explicitly asks for a brief summary or length limit -- and channel layout on every round). On every check, a checker may accept, reject (send back), or fix an obvious uncontroversial error and accept; on acceptance, face Ida relays the **Summary** verbatim with her own returned check handle.

```mermaid
flowchart TD
    User(["User or Channel"])
    Hearsay[("Hearsay MCP Server")]

    subgraph S1["1. Session Start"]
        Harness["Claude Code / Antigravity"] -->|"Load agents/ida.md (no hooks)"| Ida["Main Ida (ida:ida / ida)"]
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

Nothing enforces the check mechanically. The plugin is one agent instruction, `agents/ida.md`, and one skill, `skills/rewrite`, with no hooks. Face Ida and her twin run `verify_claims` on receipt (downward congruence-only check before locking or delegating, incoming in-session subagent messages returning to the twin while she waits silently for all owed in-session replies before handing straight back, excluding dispatched container workers, and the twin's full Summary and Argument handback); face Ida routes any late or stray in-session subagent reports to the holding twin, reloads `/rewrite` fresh on every receipt (revision rounds included) as her evaluation rubric, and accepts (relaying verbatim with her own handle), fixes an obvious uncontroversial error and accepts, or rejects and sends back, though an instruction-only gate can still be skipped. On checker outage, timeout, or incomplete lenses (after one retry), both halt, send nothing unchecked, and report the error verbatim.

## What it provides

- Agent `ida`: face Ida when talking to the user, her twin when another agent spawns it.
- Skill `rewrite` (`/rewrite`): how Ida talks. The user's accommodations, the rules for writing to them, and the route to their own style guide for outside readers. The user can run it on any wall of text; Ida's twin loads it to author the Summary each turn, and face Ida loads it to evaluate that Summary before relaying it verbatim.
- The general working rules that are not personal to the user (public repos, precedence, coordination, disposable workers, draft work), the no-bounce-back rule and Ida's own identity line, in `agents/ida.md`.

`skills/rewrite/SKILL.md` is the one place for how Ida talks; `agents/ida.md` for everything else. What is personal to the user (who they are, their personal working-pattern notes, merge authority, dispatch hosts, who may be written to as them) stays in their own repo's rules.

## What it depends on

- **Hearsay and PKB MCP server (`pkb`)**: its `hearsay_verify_claims` MCP tool, called by Ida's twin (on face Ida's downward assertion plus verbatim request, and verbatim on incoming subagent messages returning to her) and by face Ida (on the twin's full Summary and Argument handback), plus its fallback `hearsay_prose_style_guide` tool for `/rewrite` Register 2 drafts and read-only named-record `pkb_*` tools. `ida` reads no URL itself. On Claude Code (CLI and Desktop Code tab), register the server under the exact name `pkb` in user or project MCP configuration (`~/.claude.json` or `.mcp.json`) so it takes precedence over any `claude.ai` connector and matches `agents/ida.md`'s `mcp__pkb__*` tool allowlist (Claude Desktop mounts `claude.ai` connectors under account-specific UUIDs that `mcp__pkb__*` cannot match).
- **`crew` plugin**: supplies `pauli`, `bayard`, and `james` (plus `worker`, kept in the Claude Code and OpenClaw `Agent` allowlist so `james` can invoke it in coordinated sessions).

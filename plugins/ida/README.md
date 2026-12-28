# ida

Ida is the user's single point of contact. She never answers directly: every reply passes two Idas.

1. **Face Ida** states what the user wants and hands it to her twin, with the user's own words attached.
2. **Her twin** checks that against the user's words, settles the goal, and delegates to the `crew` helpers. She checks each report as it comes back.
3. The twin returns a short **Summary** and the **Argument** behind it.
4. **Face Ida** checks both, then passes the Summary on word for word or sends it back.

If the claim check cannot run, the answer still arrives, plainly marked unchecked. The full rules are in [`agents/ida.md`](agents/ida.md), and the reasons for the design in [ADR 0017](../../specs/decisions/0017-two-ida-receipt-checking-chain.md).

On Claude Code, any other main session with this plugin writes to the user under the same reply rules. They load at startup as an output style, with no need to call `/rewrite`:

```mermaid
flowchart LR
    Skill["skills/rewrite: Register 1, the user"] -->|"Claude build appends it"| Style["output-styles/talking-to-the-user.md"]
    Style -->|"Loaded at startup while the plugin is enabled"| Main["Every main Claude Code session"]
    Skill -.->|"Called by name"| Callers["Ida, her twin, /nope and /rewrite"]
    Main -->|"Replies, questions, cards, edits"| Reader(["User"])
    Callers --> Reader
```

A session running as Ida works through this chain:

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
        Ida -.->|"Reject: objections, poor /rewrite, too long, or not self-contained"| Twin
        Ida -.->|"Accept: relay Summary verbatim + own handle"| Out["Turn Output"]
    end

    User -->|"Deliver prompt or event"| Ida
    Ida -.->|"Unblocked if instruction skipped"| Out
    Out -->|"Deliver reply"| User
```

Solid arrows (`-->`) mark mechanical harness or MCP responses; dashed arrows (`-.->`) mark instruction-directed or optional agent actions.

These checks are instructions, and an agent can skip one. The optional [`ida-hooks`](../ida-hooks/README.md) plugin adds a mechanical check on what goes out.

## What it provides

- Agent `ida`: face Ida when talking to the user, her twin when another agent spawns it.
- Skill `rewrite` (`/rewrite`): how Ida talks. The user's accommodations, the rules for writing to them, and the route to their own style guide for outside readers. The user can run it on any wall of text; Ida's twin loads it to author the Summary each turn, and face Ida loads it to evaluate that Summary before relaying it verbatim.
- Output style `Talking to the user` (Claude Code only): the user half of `/rewrite`, loaded into every main session while the plugin is enabled. It replaces any output style the user has chosen, and subagents do not get it. The build makes it from the skill, so change the rules in `skills/rewrite/SKILL.md`. The [startup spec](../../specs/agents/startup-core-routing.md#reply-rules-in-sessions-that-are-not-ida) says why it is an output style.
- Skill `nope` (`/nope`): redo an answer the user doesn't trust or can't follow, through a separate worker and a fresh check.
- The general working rules that are not personal to the user (public repos, precedence, coordination, disposable workers, draft work), the no-bounce-back rule and Ida's own identity line, in `agents/ida.md`.

`skills/rewrite/SKILL.md` is the one place for how Ida talks; `skills/nope/SKILL.md` handles redoing an untrusted or hard-to-follow answer; `agents/ida.md` runs the checking chain and everything else. What is personal to the user (who they are, their personal working-pattern notes, merge authority, dispatch hosts, who may be written to as them) stays in their own repo's rules.

## What it depends on

- **Hearsay and PKB MCP server (`pkb`)**: the claim check, the fallback prose style guide, and reading named knowledge-base records. `ida` reads no URL itself. On Claude Code (CLI and Desktop Code tab), register the server under the exact name `pkb` in user or project MCP configuration (`~/.claude.json` or `.mcp.json`) so it takes precedence over any `claude.ai` connector and matches `agents/ida.md`'s `mcp__pkb__*` tool allowlist (Claude Desktop mounts `claude.ai` connectors under account-specific UUIDs that `mcp__pkb__*` cannot match).
- **`crew` plugin**: supplies `pauli`, `bayard`, and `james` (plus `worker` on Claude Code, kept in `ida.md`'s `Agent` allowlist so `james` can invoke it in coordinated Claude Code sessions; `worker.claude.md` is stripped on `agy` and OpenClaw).

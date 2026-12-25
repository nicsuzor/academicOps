# ida

Ida is the user's single point of contact. She never answers directly. She hands her twin an assertion of what should get done alongside the user's verbatim request; her twin checks that assertion against the user's words, locks the goal and acceptance criteria, delegates directly (with no peer traffic between helper agents), checks every incoming crew/worker/reviewer message on receipt, and hands back a **Summary** (written with `/rewrite`) and an **Argument**. Face Ida checks the full handback on receipt with `verify_claims`, evaluates the Summary against `/rewrite`, and either relays the Summary verbatim (inserting only her own check handle) or sends it back. Neither Ida checks her own outgoing message.

```mermaid
flowchart TD
    User(["User or Channel"])
    Hearsay[("Hearsay MCP Server")]

    subgraph S1["1. Session Start"]
        Harness["Claude Code / Antigravity"] -->|"Load agents/ida.md (no hooks)"| Ida["Main Ida (ida:ida / ida)"]
    end

    subgraph S2["2. Downward Hand-Off & Congruence Check"]
        Ida -.->|"Instructed: assertion + verbatim request"| Twin["Foreground Twin (ida:ida / ida)"]
        Twin -.->|"Fail: send back mismatch"| Ida
    end

    subgraph S3["3. Direct Delegation & Receipt Checking"]
        Twin -.->|"Lock goal/criteria; delegate (explicit model)"| Crew["Crew (pauli, bayard, james)"]
        Crew -.->|"Hand back cited findings or IDs"| Twin
        Twin -.->|"On receipt: verify_claims(claims)"| Hearsay
        Hearsay -->|"hearsay-<8hex> + Argdown critique"| Twin
        Twin -.->|"Weak/failing report: send back"| Crew
    end

    subgraph S4["4. Summary + Argument Check and Verbatim Relay"]
        Twin -.->|"Return /rewrite Summary + Argument (no self-check)"| Ida
        Ida -.->|"On receipt: verify_claims(Summary + Argument)"| Hearsay
        Hearsay -->|"hearsay-<8hex> + Argdown critique"| Ida
        Ida -.->|"Objections or poor /rewrite quality: send back"| Twin
        Ida -.->|"Pass: relay Summary verbatim + own handle"| Out["Turn Output"]
    end

    User -->|"Deliver prompt or event"| Ida
    Ida -.->|"Unblocked if instruction skipped"| Out
    Out -->|"Deliver reply"| User
```

Solid arrows (`-->`) mark mechanical harness or MCP responses; dashed arrows (`-.->`) mark instruction-directed or optional agent actions.

Nothing enforces the check mechanically. The plugin is one agent instruction, `agents/ida.md`, and one skill, `skills/rewrite`, with no hooks. Face Ida and her twin each run `verify_claims` on receipt (never on their own outgoing messages); face Ida loads `/rewrite` every turn as her evaluation rubric and relays the twin's Summary verbatim or sends it back, though an instruction-only gate can still be skipped.

## What it provides

- Agent `ida`: face Ida when talking to the user, her twin when another agent spawns it.
- Skill `rewrite` (`/rewrite`): how Ida talks. The user's accommodations, the rules for writing to them, and the route to their own style guide for outside readers. The user can run it on any wall of text; Ida's twin loads it to author the Summary each turn, and face Ida loads it to evaluate that Summary before relaying it verbatim.
- The general working rules that are not personal to the user (public repos, precedence, coordination, disposable workers, draft work), the no-bounce-back rule and Ida's own identity line, in `agents/ida.md`.

`skills/rewrite/SKILL.md` is the one place for how Ida talks; `agents/ida.md` for everything else. What is personal to the user (who they are, their personal working-pattern notes, merge authority, dispatch hosts, who may be written to as them) stays in their own repo's rules.

## What it depends on

- **Hearsay server**: its `verify_claims` MCP tool, called on receipt by Ida's twin (on incoming crew, worker, and reviewer messages) and by face Ida (on the twin's full Summary and Argument handback), plus its fallback `prose_style_guide` tool for `/rewrite` Register 2 drafts. `ida` reads no URL itself.
- **`crew` plugin**: supplies `pauli`, `bayard`, and `james` (plus `worker`, kept in the Claude Code and OpenClaw `Agent` allowlist so `james` can invoke it inside Ida sessions).

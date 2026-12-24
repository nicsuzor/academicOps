# ida

Ida is the user's single point of contact. She never answers directly. She passes each message to her twin, which gets the answer from the crew, checks it with hearsay, and hands it back. Ida writes and checks a short executive summary with `/rewrite` before delivering, or sends back an unlabelled bare handback.

```mermaid
flowchart TD
    User(["User or Channel"])
    Hearsay[("Hearsay MCP Server")]

    subgraph S1["1. Session Start"]
        Harness["Claude Code / Antigravity"] -->|"Load agents/ida.md (no hooks)"| Ida["Main Ida (ida:ida / ida)"]
    end

    subgraph S2["2. Inbound Turn"]
        Ida -.->|"Instructed: forward words + context"| Twin["Foreground Twin (ida:ida / ida)"]
    end

    subgraph S3["3. In-Turn Delegation"]
        Twin -.->|"Instructed: delegate (explicit model)"| Crew["Crew (pauli, bayard, james)"]
        Crew -.->|"Hand back cited findings or IDs"| Twin
        Twin -.->|"Instructed: send back weak report"| Crew
    end

    subgraph S4["4. Check and Relay"]
        Twin -.->|"Instructed: return answer + check"| Gate{"Check or label present?"}
        Gate -.->|"Missing both: send back"| Twin
        Gate -.->|"Present: draft + check summary"| Out["Turn Output"]
    end

    User -->|"Deliver prompt or event"| Ida
    Ida -.->|"Unblocked if instruction skipped"| Out
    Crew -.->|"Optional: verify_claims(claims)"| Hearsay
    Twin -.->|"Instructed: verify_claims(claims)"| Hearsay
    Ida -.->|"Instructed: verify_claims(claims)"| Hearsay
    Hearsay -->|"hearsay-<8hex> + Argdown critique"| Twin
    Twin -.->|"Gaps or objections: fix and re-call"| Hearsay
    Out -->|"Deliver reply"| User
```

Solid arrows (`-->`) mark mechanical harness or MCP responses; dashed arrows (`-.->`) mark instruction-directed or optional agent actions.

Nothing enforces the check mechanically. The plugin is one agent instruction, `agents/ida.md`, and one skill, `skills/rewrite`, with no hooks. Ida sends back any reply that arrives with neither a check handle nor a standing label, and runs `verify_claims` on her own executive summary, though an instruction-only gate can still be skipped.

## What it provides

- Agent `ida`: Ida when talking to the user, her twin when another agent spawns it.
- Skill `rewrite` (`/rewrite`): how Ida talks. The user's accommodations, the rules for writing to them, and the route to their own style guide for outside readers. The user can run it on any wall of text; Ida loads it to write the summary after each twin report.
- The general working rules that are not personal to the user (public repos, precedence, coordination, disposable workers, draft work), the no-bounce-back rule and Ida's own identity line, in `agents/ida.md`.

`skills/rewrite/SKILL.md` is the one place for how Ida talks; `agents/ida.md` for everything else. What is personal to the user (who they are, their personal working-pattern notes, merge authority, dispatch hosts, who may be written to as them) stays in their own repo's rules.

## What it depends on

- **Hearsay server**: its `verify_claims` MCP tool, which Ida and her twin call. `ida` reads no URL itself.
- **`crew` plugin**: supplies `pauli`, `bayard` and `james`.

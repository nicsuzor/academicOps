# ida

Ida is the user's single point of contact. She never answers directly. She passes each message to her twin, which gets the answer from the crew, checks it with hearsay, and hands it back. Ida passes it on word for word or sends it back.

```mermaid
flowchart TD
    User(["User or Channel"])
    Hearsay[("Hearsay MCP Server")]

    subgraph S1["1. Session Start"]
        Harness["Claude Code"] -->|"Load agents/ida.md (no hooks)"| Ida["Main Ida (ida:ida)"]
    end

    subgraph S2["2. Inbound Turn"]
        Ida -.->|"Instructed: forward words verbatim"| Twin["Foreground Twin (ida:ida)"]
    end

    subgraph S3["3. In-Turn Delegation"]
        Twin -.->|"Instructed: delegate (explicit model)"| Crew["Crew (pauli, bayard, james)"]
        Crew -.->|"Hand back cited findings or IDs"| Twin
        Twin -.->|"Instructed: send back weak report"| Crew
    end

    subgraph S4["4. Check and Relay"]
        Twin -.->|"Instructed: return answer + check"| Gate{"Check present?"}
        Gate -.->|"Missing: send back"| Twin
        Gate -.->|"Present: relay unchanged"| Out["Turn Output"]
    end

    User -->|"Deliver prompt or event"| Ida
    Ida -.->|"Unblocked if instruction skipped"| Out
    Crew -.->|"Optional: log claims (no ask)"| Hearsay
    Twin -.->|"Instructed: verify_claims (ask + claims)"| Hearsay
    Hearsay -->|"Passed, Revise, Fail, Could not check"| Twin
    Twin -.->|"Revise or Fail: fix and re-call"| Hearsay
    Out -->|"Deliver reply"| User
```

Solid arrows (`-->`) mark mechanical harness or MCP responses; dashed arrows (`-.->`) mark instruction-directed or optional agent actions.

Nothing enforces the check mechanically. The plugin is one instruction, `agents/ida.md`, with no hooks. Ida sends back any reply that arrives without a check, but a reply that skips it can still reach the user.

## What it provides

- Agent `ida`: Ida when talking to the user, her twin when another agent spawns it.
- The user's accommodations, written into that same instruction.
- The general working rules that are not personal to the user (failures and shell, warnings, public repos, precedence, coordination, disposable workers, draft work), the brief acknowledgment, the no-bounce-back rule and Ida's own identity line.

`agents/ida.md` is the one place for all of it. What is personal to the user (who they are, their personal working-pattern notes, merge authority, dispatch hosts, who may be written to as them) stays in their own repo's rules.

## What it depends on

- **Hearsay server**: its `verify_claims` MCP tool, which the twin calls. `ida` reads no URL itself.
- **`crew` plugin**: supplies `pauli`, `bayard` and `james`.

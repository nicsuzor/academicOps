# ida

Ida is the user's single point of contact. She never answers directly. She passes each message to her twin, which gets the answer from the crew, checks it with hearsay, and hands it back. Ida passes it on word for word or sends it back.

```mermaid
flowchart LR
    User(["User"]) -->|"Message"| Ida
    Ida -->|"User's words"| Twin["Twin (ida:ida)"]
    Twin -->|"The ask"| Crew["Crew"]
    Crew -->|"Findings"| Twin
    Twin -->|"ask + cited answer"| Verify["verify_claims"]
    Verify -->|"Result"| Twin
    Twin -->|"Answer + check"| Ida
    Ida -->|"Unchanged"| User
```

Nothing enforces the check mechanically. The plugin is one instruction, `agents/ida.md`, with no hooks. Ida sends back any reply that arrives without a check, but a reply that skips it can still reach the user.

## What it provides

- Agent `ida`: Ida when talking to the user, her twin when another agent spawns it.
- The user's accommodations, written into that same instruction.

## What it depends on

- **Hearsay server**: its `verify_claims` MCP tool, which the twin calls. `ida` reads no URL itself.
- **`crew` plugin**: supplies `pauli`, `bayard` and `james`.

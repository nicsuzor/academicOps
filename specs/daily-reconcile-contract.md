---
title: Daily note generation and reconcile contract
status: ready
---

# Daily note generation and reconcile contract

Defines the daily note generation workflow, concurrent sweep coordination, and fail-closed execution contract for producing a concise operational summary note. Design invariants and presentation rules live in [daily-note-design.md](daily-note-design.md).

## User experience flow

```mermaid
flowchart LR
    Trigger(["On-demand trigger / daily run"]) --> RunSession["Daily Note Session"]

    subgraph FanOut["Concurrent Sweeps"]
        direction TB
        Mail["Correspondence Sweep"]
        Prompts["Prompt and Trace Sweep"]
        PRs["Open PR Attention Sweep"]
        Cal["Calendar Sweep (4-day)"]
        Captures["Mobile Captures Sweep"]
        Tasks["Task Queue Sweep"]
    end

    RunSession -->|Fan out subagents| FanOut
    FanOut -->|Return extracted facts| Assemble["Assemble and Enrich State"]
    Assemble -->|Verify returns and carry-check| PreWrite["Pre-Write Verification"]
    PreWrite -->|Emit execution ledger| CAS["Compare-and-Swap Write (KB)"]
    CAS -->|Confirm write| Operator(["Human Operator"])
```

## Capabilities and user stories

### US-1 Daily executive orientation

As an operator planning daily focus, I want a prioritized summary of active commitments, pending decisions, obligations owed to others, and finished outcomes, so that I regain clear orientation within two minutes without sifting through status logs.

- **AC-1.1** Rendered note opens on one primary priority, lists obligations owed to others over the next 3 days, separates personal work from agent-system sessions, and keeps top-level bullets concise within the page budget (see [daily-note-design.md](daily-note-design.md)).
- **AC-1.2** Optional invitations are phrased conditionally, and completed user asks appear explicitly under completed results rather than disappearing silently.

### US-2 Fail-closed sweep execution and traceability

As an operator supervising daily note runs, I want independent sweeps fanned out concurrently with a complete execution ledger emitted before writing, so that partial sweeps or silent failures never corrupt the note.

- **AC-2.1** Steps 0 through 7 execute in sequence: verify untruncated loading of the daily template, fan out sweep subagents concurrently, and emit a complete Step Execution Ledger before committing the write.
- **AC-2.2** When an external service (GitHub, email, or calendar) is unreachable after retries, insert a single quiet status notice in place and record the outage in the ledger without aborting the entire note.

### US-3 Continuous annotation enrichment

As an operator annotating the note throughout the day, I want handwritten comments, status marks, and new requests reflected in structured task records, so that direction shifts stay synchronized across sessions.

- **AC-3.1** Annotations and progress comments written into the note body are parsed into task updates or new tasks on the next run, rewritten with canonical references.
- **AC-3.2** Explicit requests added to the note body produce tracked tasks linked to the active project hierarchy.

## Shared interface contract

### Sweep return contract

Each sweep subagent returns structured facts without editing the daily note directly:

- `sweep`: `correspondence` | `prompts` | `prs` | `calendar` | `captures` | `queue`
- `status`: `success` | `degraded` | `failed`
- `window_start`: ISO-8601 UTC start of the delta window
- `window_end`: ISO-8601 UTC run timestamp
- `facts`: extracted facts, external items, and associated IDs
- `error`: failure details when degraded or failed

### Knowledge-base write contract

- Write exclusively through the knowledge-base MCP update tool (never direct edits in git checkouts for the note body).
- Pass `expected_modified` matching the timestamp read at Step 1 for optimistic concurrency control.
- On an `expected_modified` conflict, re-read the note, reapply enrichments against intervening changes, and retry the compare-and-swap write.

## Invariants and security boundaries

- **Fail-closed sequence**: unhandled failure in Steps 0--4 or Step 7 halts without writing the note.
- **No run logs on page**: never write container IDs, commit SHAs, PR merge logs, cron heartbeats, or execution timestamps into the note body; diagnostics belong in OpenTelemetry and runner logs.
- **Data boundaries**: never expose private identifiers beyond authorized storage; gloss non-public external items descriptively.
- **Reference triad**: every cited item carries an identifier, a direct link when available, and a 3--8 word descriptive gloss.

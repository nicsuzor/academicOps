---
status: "accepted"
date: 2026-11-16
decision-makers: ["framework-architect"]
---

# Search Before Minting, and File Settled Facts in Place

## Context and Problem Statement

Agents minted duplicate tasks because their overlap searches missed existing work, and they scattered durable facts across new notes instead of updating the note that already held the subject. An empirical reproduction showed why the searches failed: a replayed prompt of about 180 words ranked the target open tasks at positions 24 and 52, because incidental identifiers pinned the query, identifier terms dominated lexical scoring and the embedding was diluted, while a 12-word conceptual query ranked the same tasks 4th and 5th. How should agents find related work and file what they learn?

## Considered Options

- Each agent searches and files for itself, with the raw prompt as its query.
- A fixed custodian route: every overlap search and every durable fact goes to the PKB custodian, which distils asks into short conceptual queries.
- Intake searches the graph before minting, settled facts go to the curation role or store the composed workflow names, and the custodian files search-first in place.

## Decision Outcome

Chosen option: the third, because it keeps the search-first and file-in-place discipline while leaving routing to the composed workflow, which since 2026-11-28 decides who does what.

Current state:

- Intake searches open and closed tasks and related targets, starting from the verbatim ask and its source identifiers, before minting any task; task creation routes through `pauli` at agent-definition and PKB-connected project-rule boundaries while universal skills keep role-based workflow routing ([ADR-0025](0025-scope-tasks-to-one-session-and-route-task-creation.md)).
- Agents offer settled durable facts (decisions, constraints, verified current-state findings and corrections), never exploratory thinking aloud, to the curation role or durable store the composed workflow names, or record them in their handover when isolated.
- The custodian files facts search-first into the existing note for the subject, keeps one note per subject, and retires conflicting, false, unnecessary or stale content on sight, deciding archive or delete by the knowledge-base spec.
- Framework faults found by diagnosis are persisted where the composed workflow directs, not filed directly as issues.

### Consequences

- Good, because duplicates are caught at intake and facts accumulate in one place per subject.
- Bad, because short conceptual query distillation is no longer carried by any loaded instruction, so the search weakness the reproduction showed can recur. Whether it has recurred is not recorded.

## History

- 2026-11-15: overlap searches routed to the custodian, with asks distilled into one to three conceptual queries of 5 to 15 words per facet; evidence as above (academicOps #3636). Effect on duplicate tasks not measured.
- 2026-11-20: offering, filing and retiring of durable facts defined ([offering-filing-and-retiring-pkb-facts](../agents/offering-filing-and-retiring-pkb-facts.md)); diagnosis faults queued as knowledge-base tasks rather than issues (academicOps #3670). No evidence or effect recorded.
- 2026-11-28: the custodian's distillation skill removed in the plugin split (academicOps #3762). No evidence or effect recorded.
- 2026-11-28: fixed routes to the custodian replaced by the composed workflow (academicOps #3779). Effect on duplicate tasks not measured.
- 2026-12-02: reconciled explicit custodian task-creation routing at agent and PKB-connected project-rule boundaries with workflow-governed intake routing in universal skills ([ADR-0025](0025-scope-tasks-to-one-session-and-route-task-creation.md)). Effect not measured.

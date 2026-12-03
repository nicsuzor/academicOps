---
status: "accepted"
date: 2026-11-20
decision-makers: ["framework-architect"]
---

# Treat User Direction as Approval, Within Four Invariant Boundaries

## Context and Problem Statement

Agents held directed work for approval by task class (complex, new component, competing alternatives), parked it in review for the user, or declined and handed back work they were given when they judged the brief incomplete. Each pause cost the user attention for a decision they had already made by directing the work. When does an agent need the user's approval, and who is responsible for a brief that is incomplete?

## Considered Options

- Hold work for approval by task class, and let receiving agents decline briefs they judge unsatisfiable.
- Treat direction as approval, reserve holds for a closed set of boundaries, and make the supervisor responsible for scoping.

## Decision Outcome

Chosen option: direction as approval within a closed set of boundaries, because it removes holds the user never asked for while keeping every hold that protects something irreversible or outside the user's own domain.

Current state (`exercise-authority`):

- A user's direction to perform, settle or deliver work authorises execution, design and route decisions, and standard delivery, whatever the task class.
- Pre-action holds and review assigned to the user are reserved for four boundaries: items for an external audience (`data-boundaries`), repository merges no standing ruling covers, operations with unbounded cost (`costly-ops-approval`), and choices the user has explicitly reserved.
- Minting and scoping the task is the supervisor's job. A receiving agent tests the logic and asks the supervisor for what is missing, but does not decline, refuse or hand back undone work, except where a constitutional halt binds (`closure`, `data-boundaries`, or the four boundaries).

- Standing authority reaches only as far as the work the user directed and the user's own rulings, traceable to their message. An agent-written record the user has not ruled on is not a ruling, and a defect found outside the directed work is reported, not fixed (Ida's persona, "Settle within standing authority").

How questions travel between delegates and delegators, and what authority a brief carries, is [ADR-0007](0007-delegates-settle-their-remit-and-no-agent-certifies-its-own-work.md).

### Consequences

- Good, because the user is asked only about what genuinely needs them.
- Good, because an incomplete brief is fixed by the agent that wrote it, not abandoned.
- Bad, because a supervisor's poor scoping now flows into executed work unless the receiver raises it.
- Bad, because the bound on standing authority reaches a crew-container coordinator only if it starts as the Ida agent (not established) and only after a release and an image rebuild.
- It is failing if a coordinator again makes or dispatches a change outside the work the user directed, resting on a record the user never ruled on.

## History

- 2026-11-20: holds by task class removed and the four boundaries codified across the axiom, the escalated-approval and pull-request workflows, and intake; supervisor scoping and non-declining set in the axiom, `cite-sources` and dispatch (academicOps #3731). Effect not measured.
- 2026-12-03: Ida's standing authority bounded to the directed work and the user's own traceable rulings (academicOps #3836). Evidence: on 2026-12-02 a coordinator in a crew container for another project dispatched framework changes, including a plan to delete the user's own workflow templates. The changes rested on an agent-written decision record marked "accepted by build team ... open for principal review", which the user had never ruled on, and its "fix defects without asking" named no bound. A project-scoped bound was considered and rejected: a coordinator that works across projects has no single project. Effect not measured.

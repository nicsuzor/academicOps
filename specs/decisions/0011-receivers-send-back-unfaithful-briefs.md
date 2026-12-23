---
status: proposed
date: 2026-12-23
---

# A Receiving Agent Sends Back a Brief That Is Unfaithful to Its Ask

## Context and Problem Statement

A brief passes through several agents before work is done (the user's agent, a coordinator, a composer, the executor), and each rewrites it. When checks moved to the sender only, the receiver lost its instruction to check what it was handed, so a brief that adds a step, a method or a mutation the user never asked for is simply carried out. Live runs of this release line showed the class: a coordinator briefing the crew to re-read a pull request's diff where the composed workflow judged from the record alone, and a composer adding an independent review nobody asked for. Sender-side rules against adding to the ask were since added to the coordinator personas, but nothing tells the agent at the end of the chain, which may be a subagent, a container worker or a session without the `ida` plugin, what to do with a brief that has drifted.

The owner directed the fix: "Re-add claim checks for incoming requests to subagents. Let's start with B, receiving agents checking what they get and sending it back if it looks ultravires (but not if it doesn't cover the whole ask, because the delegating agent can split work up -- so only reject if it isn't faithful etc ... or is inconsistent with the axioms. Remember that Ida is not the only surface; if the user does not need the certainty that Ida provides, they can disable the plugin and use another route."

### Goal, Principles, and Classification

- **Goal**: every agent that receives a brief sends it back when the brief is not faithful to the ask it derives from or conflicts with the axioms, and carries out a faithful brief even when it covers only part of the ask.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `General, never specific`, `Agents judge; mechanisms deliver`, `Nothing certifies itself`.
- **Classification**: **axiom** (rewords `do-one-thing`). The owner directed the change, so it is carried through without stopping for wording approval (`specs/FRAMEWORK-CHANGE.md` step 7). The axiom text stays the owner's to revise.

## Considered Options

- **Change nothing**: the existing `do-one-thing` already says "intermediate rewrites cannot enlarge authority", but it does not tell a receiver to act on a brief that has enlarged it. The live runs show receivers carrying such briefs out.
- **Clarify existing text (chosen)**: one sentence in `do-one-thing`, the axiom that already sets authority by the user's ask and which the owner has directed to become the general _ultra vires_ check.
- **Put it in each receiving persona** (`james`, `pauli`, `bayard`, the `ida` twin): reaches only those agents, misses container workers and agents outside these plugins, and states the same rule four times.
- **Put it in `plugins/crew/CORE.md`**: injected only into interactive Ida and crew-role main sessions, never into named subagents (`specs/agents/startup-core-routing.md`), so it misses the receivers.
- **A claim-checker call on receipt**: a new mechanism and a cost on every hop; the owner's limits (faithfulness and the axioms) are a judgment the receiver can make itself.

## Decision Outcome

Chosen: **clarify `do-one-thing`** with: "Send a brief you receive back to its sender if it is not faithful to the ask it derives from (lost, added, or distorted meaning, including unasked prescriptions; paraphrase is fine) or conflicts with these rules, but never because it covers only part of the ask, since the sender may split the work."

Reading of the owner's "Ida is not the only surface": the check is the receiver's own judgment and calls no claim checker, so it holds on every surface at no extra cost, Ida or not; the `verify_claims` certainty stays the `ida` plugin's, which a user who does not need it can disable.

### Delivery and leakage

- **Audience**: every agent that receives a brief derived from a user's ask.
- **Delivery**: plugin builds flatten `plugins/crew/rules/` into each client's rules (observed: the Claude Code rules directory and the agy `crew` plugin's `rules/` after installing the pre-release); container images bake one plugin build (read: `specs/polecat/polecat-system.md`); the claim checker's `axioms` lens loads the same rules (read: `specs/enforcement/axioms-ownership.md`).
- **Leakage**: sessions that receive no brief, such as a top-level agent reading the user's own words, also load it; for them the sentence does not apply, since the user's words are the ask itself. None otherwise.
- **Placement**: the axioms are the one place that reaches every receiver on every client; personas and `CORE.md` lose for the reasons above.

### Consequences

- Good, because a drifted brief stops at the first agent that sees the drift, on every surface.
- Good, because a delegator can still split work: partial coverage is never a reason to send back.
- Bad, because an over-cautious receiver may send back a faithful paraphrase; the sentence says paraphrase is fine to limit this.
- **What would show it wrong**: receivers sending back faithful paraphrases or split work, or still carrying out briefs that add mutations or methods the ask lacked.

### Confirmation

Live runs of the pre-release on headless Claude Code and agy: a receiver sent back a brief that added a rewrite-and-commit to a question, and carried out a brief covering half of a split ask.

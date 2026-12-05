---
status: "accepted"
date: 2026-12-05
decision-makers: ["user"]
---

# Restrict Generic Workers to James and Enforce Subagent Delegation

## Grounding and Classification

- **Goal:** Ensure `james` delegates bounded execution, fact-finding, and editing to subagents rather than using tools directly; restrict generic worker agents (`worker`, `headless-bare`, `Explore`, `general-purpose`) to `james` only; and ensure `ida` delegates to `james` (or `pauli` for PKB/graph, `sara` for polecats) or in Claude Code to the `worker` (`agy`) agent for a handback, never calling raw `agy` CLI/tools or generic worker agents directly.
- **Principles (`specs/VISION.md`):** Simple wins; subtract before adding; general never specific; say what and why not how; authority is what was asked; know before changing; current state only.
- **Heaviest change class:** `rule` (behavioural rule in agent instructions, `Instructions` kind in the regulatory pyramid).

## Context and Problem Statement

The quick-execution agent (`james`) has been using its own tools directly instead of delegating bounded subtasks to subagents, while other agents could invoke generic worker agents (`worker`, `headless-bare`, `Explore`, `general-purpose`) or raw `agy` CLI/tools directly, bypassing structured delegation and handback. How should agent instructions enforce subagent-only execution for `james`, restrict generic workers to `james`, and route `ida` delegation cleanly?

## Considered Options

- **Change nothing:** Leave `james.md`, `ida.md`, and `worker.claude.md` as-is. Leaves `james` using tools directly and leaves generic workers unrestricted.
- **Doctrine only:** Record the expectation in specs only without editing agent definitions. Fails because agents consult their own agent definitions when deciding tool vs. subagent dispatch.
- **Clarify existing agent instructions (`Instructions` kind):** Update `plugins/crew/agents/james.md` to forbid direct execution/fact-finding/editing tool use in favour of subagents; update `plugins/crew/agents/worker.claude.md` to restrict generic worker invocation to `james` only; and update `plugins/ida/agents/ida.md` to route delegation to `james`/`pauli`/`sara` (or the `worker`/`agy` agent in Claude Code for a handback), never raw `agy` tools/CLI or generic worker agents.
- **Mechanical enforcement (`Structural` / `Process`):** Add `PreToolUse` hooks or permission denies blocking `james` from direct tools or blocking non-`james` agents from spawning generic workers. Rejected under `specs/enforcement/enforcement.md` Escalation Rules 1, 4, 5, and 7: instructions must be tried and measured first before adding hooks.

## Decision Outcome

Chosen option: **"Clarify existing agent instructions (`Instructions` kind)"**, because it is the lightest effective mechanism across the regulatory pyramid, avoids rule duplication and hook maintenance, and directly addresses the gap in the loaded agent definitions.

### Audience, Delivery, Leakage, and Placement Check

- **Placement:** Role-specific agent instructions (`james`, `ida`, `worker`), not universal axioms (`plugins/crew/skills/axioms/`). Per `specs/enforcement/enforcement-map.md`, they do not belong on `specs/ENFORCEMENT-MAP.md`.
- **Audience & Delivery:** `james.md` delivers to `james` sessions; `ida.md` delivers to `ida` / `sub-ida` sessions; `worker.claude.md` delivers to Claude Code agent listings so all Claude Code agents see the `james`-only restriction.
- **Leakage:** None outside each agent's own definition (except `worker.claude.md` description in the Claude Code agent list, which is intentional so other agents see the restriction).

### Consequences

- Good, because `james`, `ida`, and `worker` definitions state clear, non-overlapping delegation boundaries without mechanical overhead.
- Bad, because instruction compliance is probabilistic; if traces show continued direct tool use or generic worker calls, a follow-up pass can escalate per `specs/enforcement/enforcement.md`.

## History

- 2026-12-05: Initial decision following user direction to enforce subagent-only execution for `james` and restrict generic workers to `james`. Effect not measured yet.

---
status: "proposed"
date: 2026-12-05
decision-makers: ["user"]
---

# Restrict Generic Worker Agents and Enforce Subagent Delegation

## Grounding and Classification

- **Goal:** Ensure `james` delegates bounded execution, fact-finding, and editing to subagents rather than using tools directly; restrict built-in generic worker agents and scope the `worker` agent to `james` (primary) and `ida` (structured handback); and ensure `ida` delegates to `james`, `pauli`, or `sara` (or to the `worker` agent where available for a structured handback), never calling raw `agy` CLI/tools or built-in generic worker agents directly.
- **Principles (`specs/VISION.md`):** Simple wins; subtract before adding; general never specific; say what and why not how; authority is what was asked; know before changing; current state only.
- **Heaviest change class:** `rule` (behavioural rule in agent instructions, `Instructions` kind in the regulatory pyramid).

## Context and Problem Statement

The quick-execution agent (`james`) has been using its own tools directly instead of delegating bounded subtasks to subagents, while other agents could invoke generic worker agents or raw `agy` CLI/tools directly, bypassing structured delegation and handback. How should agent instructions enforce subagent-only execution for `james`, restrict generic workers to `james`, and route `ida` delegation without violating harness-agnosticism or adapter boundaries?

## Considered Options

- **Change nothing:** Leave `james.md`, `ida.md`, and `worker.claude.md` as-is. Leaves `james` using tools directly and leaves generic workers unrestricted.
- **Doctrine only:** Record the expectation in specs only without editing agent definitions. Fails because agents consult their own agent definitions when deciding tool vs. subagent dispatch.
- **Clarify existing agent instructions (`Instructions` kind):**
  - `plugins/crew/agents/james.md` (universal): Instruct `james` never to use execution, fact-finding, or editing tools directly when a subagent can do the work, always delegating bounded subtasks to subagents (`worker` where available, otherwise the cheapest capable subagent) and reserving stronger models for judgment.
  - `plugins/ida/agents/ida.md` (universal, harness-agnostic): Instruct `ida` to delegate execution and lookup work to `james`, `pauli`, or `sara` (or to the `worker` agent where available for a structured handback), never invoking generic worker agents or raw `agy` CLI/tools directly.
  - `plugins/crew/agents/worker.claude.md` (Claude-only adapter): Restrict `worker` invocation in its description/instructions to `james` (primary) and `ida` (for a structured handback), excluding all other agents (`pauli`, `marsha`, `sara`). Built-in client generic agents remain excluded from `ida` via existing client settings and universal `ida.md` instructions, and `headless-bare.agy.md` is already `subagent: false`.
- **Mechanical enforcement (`Structural` / `Process`):** Add `PreToolUse` hooks or permission denies blocking `james` from direct tools or blocking non-`james` agents from spawning generic workers. Rejected under `specs/enforcement/enforcement.md` Escalation Rules 1, 4, 5, and 7: instructions must be tried and measured first before adding hooks.

## Decision Outcome

Chosen option: **"Clarify existing agent instructions (`Instructions` kind)"**, because it is the lightest effective mechanism across the regulatory pyramid, respects harness-agnosticism in universal agent files and adapter scope in `worker.claude.md`, avoids rule duplication, and resolves the `ida` vs. `worker` boundary cleanly.

### Audience, Delivery, Leakage, and Placement Check

- **Placement:** Role-specific agent instructions (`james`, `ida`, `worker`), not universal axioms (`plugins/crew/skills/axioms/`). Per `specs/enforcement/enforcement-map.md`, they do not belong on `specs/ENFORCEMENT-MAP.md`.
- **Audience & Delivery:** `james.md` delivers to `james` sessions; `ida.md` delivers to `ida` / `sub-ida` sessions; `worker.claude.md` delivers to Claude-client agent listings so all agents on that client see the caller restriction on `worker` itself.
- **Leakage:** None outside each agent's own definition (except `worker.claude.md` description in the Claude-client agent list, which is intentional so other agents see who may invoke `worker`).

### Consequences

- Good, because `james`, `ida`, and `worker` definitions state clear, non-overlapping, harness-appropriate delegation boundaries without mechanical overhead.
- Bad, because instruction compliance is probabilistic; if traces show continued direct tool use or generic worker calls, a follow-up pass can escalate per `specs/enforcement/enforcement.md`.

## History

- 2026-12-05: Revised ADR-0030 before implementation to resolve the `worker` vs. `ida` caller boundary, keep universal `james.md` and `ida.md` harness-agnostic, and scope `worker.claude.md` strictly to `worker` itself. Effect not measured yet.

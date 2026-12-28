---
status: accepted
date: 2026-12-28
decision-makers: framework maintainers
---

# No Fallbacks Is a Repository Rule

## Context and Problem Statement

Agents working on this repository keep adding fallback routes to its configuration: default values, and second and third variables to try when the first is unset. The owner has been removing them for more than a year. They hide which setting is in force, so a missing or wrong value shows up later as a different problem.

The rule against them was cut in steps. `.agents/rules/no-fallbacks.md` was removed on 2026-11-20 (`25e9b1925`), leaving one line in `.agents/CORE.md` against hardcoded defaults that does not mention fallback variables. The universal `fail-fast` axiom, which barred falling back to unauthorized defaults, was removed on 2026-12-27 ([ADR 0022](0022-remove-fail-fast-axiom-and-simplify-failure-rules.md)). The pattern continues in shipped code: `lib/hooks/claude_code_tracer.py` tries three names for the trace endpoint, so the startup warning could name one that Claude Code withholds from hooks. On 2026-12-28 an agent recommended fallback URLs in hook code as the fix for a setting that did not reach a surface.

On 2026-12-28 the owner directed that the rule return to the framework's rules, and gave its meaning: one single configuration, no default values, and never a fallback to other configuration variables.

Where does the rule live, and what does it say?

### Goal, Principles, and Classification

- **Goal**: Every setting has one name and one value in force, and a missing one is visible at once.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, and `General, never specific`.
- **Classification**: **`rule`** (`specs/FRAMEWORK-CHANGE.md` step 2) -- restores one repository rule on the owner's direction. Instructions only, the lightest kind: zero hooks, zero CI gates, zero axiom edits.
- **Trigger, surface, and scope (`.agents/rules/enforcement-changes.md`)**: triggered when configuration is written, reviewed, or proposed; the surface is one repository rule and its line in `.agents/CORE.md`; scope is this repository.

## Considered Options

- **Option 1: Change nothing** -- `No hardcoded defaults` says nothing about fallback variables, and agents keep adding them.
- **Option 2: Sharpen the line in `.agents/CORE.md` only** -- Reaches sessions at start, but leaves no rule file for clients that load `.agents/rules/`, and no room to say what to do with a missing setting or an existing fallback.
- **Option 3: Restore the repository rule and state it in `.agents/CORE.md` (chosen)** -- Reaches both kinds of session.
- **Option 4: A universal axiom in `plugins/crew/rules/`** -- The owner holds this as a strong preference for his own work, not a maxim true for every project.
- **Option 5: A lint check or hook for default values** -- Text matching cannot tell a configuration default from an ordinary one, against `Agents judge; mechanisms deliver`.

## Decision Outcome

Chosen option: **Option 3**. [`.agents/rules/no-fallbacks.md`](../../.agents/rules/no-fallbacks.md) holds the wording. `.agents/CORE.md` states its two sentences and links to it; the existing line against hardcoded values stays, renamed `Nothing hardcoded`.

The rule covers configuration. Choosing between available tools that do the same job stays with [ADR 0014](0014-equivalent-tools-are-not-workarounds.md), and failed tools and refusals stay with the axioms ADR 0022 set.

### Delivery, Leakage, and Placement

- **Audience**: sessions that write, review, or propose changes to this repository.
- **Delivery**: `.agents/CORE.md` is injected at `SessionStart` by the `crew` plugin when the session's working directory is this repository (`_get_workspace_core_md` in `plugins/crew/hooks/handlers.py`, `read`); `AGENTS.md` links to it for other clients (`read`); clients that load `.agents/rules/` take the rule from its `trigger: always_on` frontmatter (`inferred`). A session that starts outside the checkout gets neither until it reads them.
- **Leakage**: None. `scripts/publish-dist-to-main.sh` removes `.agents/` from the published distribution (`read`).
- **Placement**: `.agents/rules/` holds the repository's rules, and `.agents/CORE.md` is the part of them injected at start. `plugins/crew/rules/` would reach every project.

### Consequences

- Good, because a missing setting is reported by name, and there is one variable to check.
- Bad, because a deployment that relied on a second name or a default stops working until its one variable is set, and existing fallbacks breach the rule until they are removed in separate changes.
- **What would show this decision wrong**: agents still adding or proposing defaults and fallback variables in sessions that loaded the rule.

## History

- **2026-11-20**: The earlier `.agents/rules/no-fallbacks.md`, which also covered error handling and broken tools, was removed (`25e9b1925`).

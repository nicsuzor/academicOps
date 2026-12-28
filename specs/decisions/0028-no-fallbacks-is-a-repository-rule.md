---
status: accepted
date: 2026-12-28
decision-makers: framework maintainers
---

# No Fallbacks Is a Repository Rule

## Context and Problem Statement

Agents working on this repository keep adding fallback routes to its configuration: default values, and second and third variables to try when the first is unset. The owner has been removing them for more than a year. They hide which setting is in force, so a missing or wrong value shows up later as a different problem.

The rules against them were cut in steps. On 2026-11-20, `25e9b1925` removed `.agents/rules/no-fallbacks.md`, which barred fallback paths and swallowed errors, and narrowed `No defaults` in `.agents/CORE.md` to `No hardcoded defaults`. The universal `fail-fast` axiom, which barred falling back to unauthorized defaults, was removed on 2026-12-27 ([ADR 0022](0022-remove-fail-fast-axiom-and-simplify-failure-rules.md)). None of them named fallback variables.

The pattern was in shipped code when this was decided. `lib/hooks/claude_code_tracer.py` tried three names for the trace endpoint, while the startup warning in `plugins/crew/hooks/handlers.py` named only one of them, so a reader could not tell which is in force. On 2026-12-28 an agent recommended fallback URLs in hook code as the fix for a setting that did not reach a surface.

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
- **Option 3: Restore the repository rule and state it in `.agents/CORE.md` (chosen)** -- The operative points reach sessions at start, and the full rule has one home.
- **Option 4: A universal axiom in `plugins/crew/rules/`** -- The owner holds this as a strong preference for his own work, not a maxim true for every project.
- **Option 5: A lint check or hook for default values** -- Text matching cannot tell a configuration default from an ordinary one, against `Agents judge; mechanisms deliver`; permissions cannot see it either.

## Decision Outcome

Chosen option: **Option 3**. [`.agents/rules/no-fallbacks.md`](../../.agents/rules/no-fallbacks.md) holds the wording. `.agents/CORE.md` states its operative points and links to it. The line there against hardcoded values stays, renamed `Nothing hardcoded`.

- **Scope**: settings that code reads or a deployment supplies. Function arguments and instructions that tell an agent what to choose, such as the base branch in `.agents/CORE.md`, are not settings. Choosing between available tools that do the same job stays with [ADR 0014](0014-equivalent-tools-are-not-workarounds.md), and failed tools and refusals stay with the axioms ADR 0022 set.
- **Client `userConfig`**: a plugin option that feeds an environment variable is a second route to one setting, and the code has to rank the two when they differ. Settings therefore come from environment variables only, and `.agents/CORE.md` no longer offers `userConfig` as an alternative. A surface that cannot set environment variables does not get the setting until that is fixed.
- **Existing fallbacks**: each is removed as a change of its own, because removing one can stop a deployment that relied on it.

### Delivery, Leakage, and Placement

- **Audience**: sessions that write, review, or propose changes to this repository.
- **Delivery**: `.agents/CORE.md` is injected at `SessionStart` by the `crew` plugin when the session starts at the repository root (`_get_workspace_core_md` in `plugins/crew/hooks/handlers.py`, `read`), and `AGENTS.md` links to it for other clients (`read`). `.agents/rules/no-fallbacks.md` is linked from it, and its `trigger: always_on` frontmatter is meant for `agy` (`inferred`). `.github/copilot-instructions.md` already says `No defaults, no fallbacks` (`read`).
- **Known gaps**: a session started in a subdirectory or outside the checkout, and a subagent, get no injection. They have the rule only if they read these files or their brief carries it.
- **Leakage**: None. `scripts/publish-dist-to-main.sh` removes `.agents/` from the published distribution (`read`).
- **Placement**: `.agents/rules/` holds the repository's rules, and `.agents/CORE.md` is the part of them injected at start. `plugins/crew/rules/` would reach every project.

### Consequences

- Good, because a missing setting is reported by name, and there is one variable to check.
- Bad, because a deployment that relied on a second name or a default stops working until its one variable is set, and existing fallbacks breach the rule until they are removed in separate changes.
- **What would show this decision wrong**: agents still adding or proposing defaults and fallback variables in sessions that loaded the rule.

## History

- **2026-11-20**: The earlier `.agents/rules/no-fallbacks.md`, which barred fallback paths and swallowed errors, was removed (`25e9b1925`).

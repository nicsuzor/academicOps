---
status: accepted
date: 2027-01-02
decision-makers: framework maintainers
---

# Pick Models Suited to the Complexity of the Work

## Context and Problem Statement

The owner directed simplifying model-selection guidance across `academicOps` `v3`: tell agents simply to pick a model suited to the complexity of the work, leave concrete model identifiers, aliases, and harness-specific fan-out guidance to local deployment rules so the framework never needs updating as models change, and strip `"orchestrator"` model terminology from shipped plugin files (specifically `plugins/ida/skills/library/workflows/wf-dev-newfeatures.md`, where `"flagship orchestrator"` collides with single-agent planner/executor `"Orchestrator"` model modes on clients whose `"Orchestrator"` mode keeps one agent in a single conversation rather than fanning out across parallel workers).

The widest class one rule still serves is: universal framework instructions govern **intent** (matching model capability to work complexity and coordinating parallel fan-out by function), whereas concrete model names, client tier aliases, default overrides, and client-specific multi-agent primitives vary across harnesses, plans, and deployments and belong in local deployment rules. Tested on an unlike case: effort/thinking-level knobs and client-specific multi-agent primitives (such as `swarm` or worktree isolation flags) also vary by harness and plan and belong in local deployment rules or adapters, while universal workflows state parallel fan-out by function.

- **Why not wider?** Dropping even the complexity-matching signal removes the prompt cue to scale down on simple high-fan-out leaf tasks or scale up on hard judgment when no local adapter rule is present.
- **Why not narrower?** Editing only one agent file or renaming only `"orchestrator"` leaves hardcoded `mid-tier`/`fast`/`flagship`/`never inherit` prescriptions across `plugins/ida/CORE.md`, `plugins/ida/agents/ida.md`, `SURFACE-INIT.md`, `plugins/ida/skills/craft/`, and `specs/`.

### Goal, Principles, and Classification

- **Goal**: Replace tier-table prescriptions (`mid-tier` default, zero-tool-only `fast`, `flagship`, `never inherit`) across `plugins/ida/CORE.md`, `plugins/ida/agents/ida.md`, `SURFACE-INIT.md`, `plugins/ida/skills/craft/SKILL.md`, `plugins/ida/skills/craft/references/agent-definitions.md`, `specs/agents/agy-headless.md`, `specs/enforcement/evidence-contract.md`, `specs/decisions/0015-reference-instructions-by-function.md`, `specs/decisions/0017-two-ida-receipt-checking-chain.md`, and `specs/README.md` with `"pick a model suited to the complexity of the work"`; and in `plugins/ida/skills/library/workflows/wf-dev-newfeatures.md` replace `"orchestrate"` (`:5`), `"flagship model"` / `"flagship orchestrator"` / `"flagship-tier"` (`:5,9,13`), `"## Orchestration model"` (`:11`), `"orchestrator"` (`:13`), and client-specific `"swarm"` (`:5,9,13`) with harness-neutral lead/coordinator and parallel fan-out wording (`## Coordination and fan-out`).
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Say what and why, not how`, `Authority is what was asked`, and `Current state only`.
- **Classification**: **`rule`** ([`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) step 2) -- simplifies instruction-level model-selection guidance across shipped plugin text and specs, with zero hooks, zero code changes, and zero edits to universal axiom files under `plugins/ida/rules/` (`.agents/rules/enforcement-changes.md`: lightest kind -- instructions only -- subtracting brittle tier prescriptions on direct owner direction).
- **Trigger, surface, and scope (`.agents/rules/enforcement-changes.md`)**: triggered when an agent spawns subagents, authors agent-facing instructions, or runs a feature-development workflow; surfaces are `plugins/ida/CORE.md`, `plugins/ida/agents/ida.md`, `SURFACE-INIT.md`, `plugins/ida/skills/craft/`, `plugins/ida/skills/library/workflows/wf-dev-newfeatures.md`, and the aligned specs listed below; scope is shipped universal framework instructions and specs, leaving concrete model bindings and client fan-out details to local deployment rules.

## Considered Options

- **Option 1: Change nothing** -- Keeps hardcoded `mid-tier`/`fast`/`flagship`/`never inherit` tier prescriptions across shipped files and leaves `"flagship orchestrator"` and `"swarm"` in `wf-dev-newfeatures.md` colliding with single-agent `"Orchestrator"` model modes and coupling a universal workflow to client-specific primitives.
- **Option 2: Drop all model-selection mentions everywhere (wider rule)** -- Removes even the complexity-matching prompt cue, leaving sessions without local deployment rules with no signal to scale down on simple fan-out work or scale up on hard judgment.
- **Option 3: Clarify `"orchestrator"` in `wf-dev-newfeatures.md` only while keeping `mid-tier` / `fast` / `flagship` tier rules** -- Fixes the naming collision in one workflow template while leaving brittle tier prescriptions across `CORE.md`, `ida.md`, `SURFACE-INIT.md`, `craft`, and `specs/`.
- **Option 4: Replace framework tier prescriptions with `"pick a model suited to the complexity of the work"` and strip `"flagship orchestrator"` / `"swarm"` from `wf-dev-newfeatures.md`, leaving concrete model/alias and harness fan-out mappings to local deployment rules (chosen)** -- Captures universal intent in one simple rule, removes model-mode terminology collisions, and decouples framework text from vendor/harness model churn.

## Decision Outcome

Chosen option: **Option 4**.

### Standing Contract

1. **Shipped session instructions and persona** (`plugins/ida/CORE.md`, `plugins/ida/agents/ida.md`, `SURFACE-INIT.md`): Instruct agents to pick a model suited to the complexity of the work when spawning subagents, without prescribing `mid-tier`, `fast`, `flagship`, or `never inherit`.
2. **Authoring standard** (`plugins/ida/skills/craft/SKILL.md`, `plugins/ida/skills/craft/references/agent-definitions.md`): Require model, harness, OS, and shell agnosticism by telling authors to describe model choice by work complexity (no concrete model names, families, versions, or rigid tier tables); explicit launch or CI adapters remain the sole exception.
3. **Feature development workflow** (`plugins/ida/skills/library/workflows/wf-dev-newfeatures.md`): Replace `"orchestrate"` (`:5`), `"flagship model"` / `"flagship orchestrator"` / `"flagship-tier"` (`:5,9,13`), `"## Orchestration model"` (`:11`), `"orchestrator"` (`:13`), and client-specific `"swarm"` (`:5,9,13`) with harness-neutral lead/coordinator and parallel fan-out wording (`## Coordination and fan-out`): run the lead session on a model suited to the complexity of the work and fan independent investigations, plan reviews, mockup generation, and disjoint implementation slices out in parallel. (Internal Python docstring use in `build/context.py`, empirical literature summary in `plugins/ida/skills/craft/references/evidence.md`, and surface-category headings `"Web & mobile chat / orchestrators"` in `README.md` and `INSTALL.md` do not refer to client model modes and stay unchanged.)
4. **Specs and index alignment** (`specs/agents/agy-headless.md`, `specs/enforcement/evidence-contract.md`, `specs/decisions/0015-reference-instructions-by-function.md`, `specs/decisions/0017-two-ida-receipt-checking-chain.md`, `specs/README.md`): Align active contract text to the same complexity-based rule, including updating the illustrative parenthetical example at `specs/decisions/0015-reference-instructions-by-function.md:62` so it no longer models the retired `"defaulting to mid-tier..."` tier string. Repo-root contributor file `AGENTS.md:12` already states complexity-matched model-variant agnosticism with zero tier labels and remains untouched. Historical probe observations in `0011` and `0012` stay intact as factual run history, and `.github/workflows/claude.yml` stays intact as an explicit CI launch adapter.

### Delivery, Leakage, and Placement

- **Audience**: Interactive Ida, `crew`-role containers, and unnamed base-layer interactive sessions (`plugins/ida/CORE.md`, excluding named non-Ida agents and bare worker container/task sessions); spawned and face `ida` persona sessions (`plugins/ida/agents/ida.md`); non-plugin pasted surfaces (`SURFACE-INIT.md`); authors of agent-facing instructions (`plugins/ida/skills/craft/`); sessions running feature-development workflows (`plugins/ida/skills/library/workflows/wf-dev-newfeatures.md`); and repository agents and maintainers (`specs/`).
- **Delivery**:
  - `plugins/ida/CORE.md` is injected at `SessionStart` by `plugins/ida/hooks/session_start.py` (`build_session_start`, `read`) when `is_interactive_session` (`plugins/ida/hooks/_common.py:234-240`, `read`) returns true, registered in `plugins/ida/manifest/hooks.claude.json:1-13` and `plugins/ida/manifest/hooks.agy.json:1-8` (`read`; runtime firing `inferred`). **OpenClaw delivery gap**: `plugins/ida` omits `hooks.openclaw.json` and ships zero hooks to OpenClaw (`specs/agents/startup-core-routing.md:24`, `README.md:68`), so `CORE.md` does not reach OpenClaw base-layer sessions without `ida.md`, whereas OpenClaw `ida` persona sessions receive the rule directly through `plugins/ida/agents/ida.md`.
  - `plugins/ida/agents/ida.md`, `plugins/ida/skills/craft/SKILL.md`, `plugins/ida/skills/craft/references/agent-definitions.md`, and `plugins/ida/skills/library/workflows/wf-dev-newfeatures.md` ship via `build/build.py`, `build/clients/{claude,agy,openclaw}.py`, and `build/marketplace.py` (`read`; runtime loading `inferred`).
  - `plugins/ida/skills/library/workflows/wf-dev-newfeatures.md` is also a universal seed synced/published to the configured workflow store (`type: workflow`) and composed by `/reify` (`specs/VISION.md:19`, `specs/README.md:12`, `plugins/ida/skills/craft/references/workflow-templates.md:3`; `read`, live sync `inferred`).
  - `SURFACE-INIT.md` is pasted manually into non-plugin surfaces (`read`; runtime loading `inferred`).
  - `specs/*` are read by repository agents and maintainers (`read`).
- **Leakage**: None outside the stated audience; framework files stay free of concrete model identifiers, client aliases, and deployment-specific overrides.
- **Placement**: Each rule sits in the single canonical file for its audience, keeping model-specific mappings and harness fan-out details strictly in local deployment rules. Universal axioms under `plugins/ida/rules/` lose because they leak into Claude Code `autoMode` classifier blocks and `hearsay://rules/axioms` and fail the Step 7 axiom bar; hooks lose because mechanical hooks cannot judge work complexity and breach `.agents/rules/enforcement-changes.md` and `Agents judge; mechanisms deliver`.

### Consequences

- **Good**: Framework instructions stop drifting when vendors rename models or add client modes, `"orchestrator"` no longer collides with single-agent `"Orchestrator"` modes, and agents get one clear complexity-based cue across every shipped surface.
- **Bad**: Deployments that want hard defaults, concrete model slugs, or tool-use floors (for example, keeping tool-using twins off lightweight tiers) must state them in local deployment rules rather than inheriting them from `academicOps`; OpenClaw base-layer sessions without `ida.md` do not receive `CORE.md`.
- **What would show this decision wrong**: Live sessions without local model rules systematically under- or over-provisioning models in a way that local deployment rules cannot reasonably own, or workflow-template readers still confusing the lead session with a single-agent `"Orchestrator"` model mode.

## History

- **2026-12-25**: Proposed and built `mid-tier` subagent default across `ida.md` and `CORE.md` (`44a66d9d0`).
- **2026-12-26**: Removed `fast` step-down on twins, narrowed `fast` to zero-tool checks and assigned roles, and aligned `SURFACE-INIT.md` and `specs/agents/agy-headless.md` (`550d1d7ca`, `bf9a288e9`).
- **2027-01-02**: Simplified framework model guidance on `v3` to `"pick a model suited to the complexity of the work"`, stripped `"flagship orchestrator"` and `"swarm"` from `wf-dev-newfeatures.md`, and left concrete model names, aliases, and harness fan-out rules to local deployment configuration.

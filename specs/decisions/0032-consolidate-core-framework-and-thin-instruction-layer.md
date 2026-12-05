---
status: proposed
date: 2026-12-06
decision-makers: ["framework-architect"]
---

# Consolidate Core Framework and Thin the Instruction Layer

## Context and Problem Statement

Splitting framework orchestration, axioms, hooks, and domain skills across overlapping plugins while duplicating guidance across startup files and project rules causes circular coupling, broken checks, context dilution, and delivery leakage into unrelated sessions. Every design choice answers to `specs/VISION.md`: `Simple wins`, `Subtract before adding`, `Govern process, not substance`, `Agents judge; mechanisms deliver`, `Core is small; the rest is replaceable`, and `Current state only`.

This record proposes a `rule`-class change (seam consolidation and instruction/rule reduction). The 23 axioms in `plugins/ida/skills/axioms/` remain untouched in this PR because under [ADR-0021](0021-decide-framework-changes-in-a-strategic-record-reviewed-before-and-after-building.md), axiom additions, removals, or rewordings require a separate isolated proposal PR and recorded user approval of exact wording before building. For that future isolated proposal, the audited split records 8 core anti-lying/anti-slacking axioms plus 2 boundary axioms versus 13 practice axioms.

Prior positions and changed empirical evidence force this consolidation:

- [ADR-0020](0020-extract-workflows-into-bayard-plugin.md) (`status: accepted`, 2026-12-02): `"Chosen option: a plugin of its own, bayard, because one owner for workflows keeps procedure in one place"` and `"crew now needs bayard installed"`.
- [ADR-0021](0021-decide-framework-changes-in-a-strategic-record-reviewed-before-and-after-building.md) (`status: proposed`, 2026-12-03): `"Placement: plugins/crew/CORE.md is the lightest placement that reaches both academicOps and deployment rule sessions without restructuring startup config; moving to project-local rules is deferred until startup config layout is settled."` and `"Leakage: Self-scoped. plugins/crew/CORE.md still reaches sessions working on non-aOps projects via SessionStart; those sessions must skip the rule via its scope clause."`
- [ADR-0015](0015-deliver-hearsay-gate-notices-to-the-agent-only.md) (`status: accepted`, 2026-11-24): `"Current state (the gate belongs to the Ida plugin, which a deployment can switch off)"` and `"agent-only notices with action-derived wording, because the gate is the agent's obligation, not the user's"`.
- **Changed empirical/code evidence:** Commits `2510f0ae` and `7cd65297` dissolved `bayard`, `pauli`, `sara`, and `aops-debug`, moved `craft` to `tools`, and removed the framework-change and fix-the-class rules from `plugins/crew/CORE.md` without updating `ADR-0021`. That incomplete merge left `ida` and `crew` circularly coupled (`plugins/crew/hooks/handlers.py` calls `is_ida`, `plugins/ida/CORE.md` invokes `pauli` and `bayard`, and `plugins/ida/skills/` references `crew`), broke `tests/test_shipped_hooks.py` (`test_every_axiom_is_live_in_the_built_clients` looks for moved axioms and `test_every_shipped_plugin_contains_portable_pyproject_toml` fails across built plugins), and broke `make lint` (`scripts/check_refs.py` reports 5 missing axiom paths and 2 stale allowances).

## Considered Options

1. **Change nothing.** Keep four plugins (`ida`, `crew`, `tools`, `ida-telegram`), 17 `.agents/rules/` files, and current agent/skill prose. Leaves circular coupling and failing build/lint checks unresolved.
2. **Clarify or cut existing text only.** Keep the four-plugin split while trimming `CORE.md` and `.agents/rules/`. Reduces prose but retains `ida`/`crew` coupling and `tools` startup hook overhead.
3. **One package for everything.** Evaluated both a single-package bundle and a two-package split (`core+tools` plus `ida-telegram`). Rejected under `Core is small; the rest is replaceable`: domain skills (`tools`) are optional and replaceable, while `ida-telegram` carries Bun/MCP runtime dependencies needed only on channel-capable clients.
4. **Three-plugin runtime seam plus thin required-assurance instructions (Chosen).**
   - Merge `crew` into `ida` as the single core plugin (`ida/CORE.md` <= 20 lines, owning axioms, workflows, orchestration skills, tracing, `auto-mode.json`, and `HEARSAY_MODE`-toggleable gate).
   - Strip `tools` to hookless pure domain skills (removing its `CORE.md` and `SessionStart` hook).
   - Keep `ida-telegram` as an optional channel bridge restricted to `clients = ["claude", "openclaw"]`.
   - Thin instructions to required assurance: cut `.agents/rules/` from 17 to 4 assurance/boundary files, cut agent/skill bloat and hardcoded actor routing, and move displaced practices into `plugins/ida/skills/library/workflows/wf-*.md` each with `## When to include`.

## Decision Outcome

Chosen option: **4 (Three-plugin runtime seam plus thin required-assurance instructions)**. It fulfills `Simple wins`, `Subtract before adding`, `Govern process, not substance`, `Agents judge; mechanisms deliver`, `Core is small; the rest is replaceable`, and `Current state only`: one core plugin eliminates cross-plugin coupling, optional skills carry zero startup hooks, and situational practices move from always-loaded startup text into runtime-composed workflows.

### Enforcement Options Pass

Per [`specs/enforcement/enforcement.md`](../enforcement/enforcement.md), instructions and workflows come first:

- Relocate the framework-change trigger into `.agents/rules/enforcement-changes.md` for this repository (and parallel deployment rule files elsewhere), ending global `CORE.md` scope workarounds.
- Place displaced practices inside `plugins/ida/skills/library/workflows/` so runtime composition pulls them only when `## When to include` applies.
- Retain existing structural/process mechanisms unchanged -- `plugins/ida/hooks/hearsay_gate.py` toggled via `HEARSAY_MODE` (`ADR-0015`) and Claude Code classifier rules via `auto-mode.json` (`ADR-0014`) -- with zero new hooks or mechanical checks.

### Delivery and Leakage

Per [`specs/enforcement/enforcement-map.md`](../enforcement/enforcement-map.md) section 4:

- **`ida` core (merged `ida` + `crew`):**
  - _Audience:_ every session with `ida` installed.
  - _Delivery:_ `SessionStart` injects `plugins/ida/CORE.md` (<= 20 lines) and the premise-check pointer; build compiles `always_on` axioms into client rule files (`observed` in `plugins/ida/hooks/handlers.py`, `plugins/crew/hooks/handlers.py`, and `build/clients/`).
  - _Leakage:_ none for core rules; `HEARSAY_MODE` switches off gate holds per deployment, while `ida`-plugin-wide delivery of the premise-check pointer remains tracked in `specs/ENFORCEMENT-MAP.md`.
  - _Placement:_ consolidated `plugins/ida/` package (`CORE.md`, skills, workflows, tracing, `auto-mode.json`, and `hearsay_gate`).
- **Project `.agents/rules/` (4 assurance/boundary files incl. `.agents/rules/enforcement-changes.md`):**
  - _Audience:_ agents working on `academicOps` (and deployment rule repos via local rule files).
  - _Delivery:_ workspace `.agents/CORE.md` injected on `SessionStart` (`observed` in `plugins/crew/hooks/handlers.py`); `.agents/rules/` `always_on` files injected natively by `agy` (`observed`) and read via workspace orientation in Claude Code (`read` from `.agents/CORE.md` and `AGENTS.md`; `inferred` to depend on workspace read absent root `CLAUDE.md`).
  - _Leakage:_ **None** globally -- eliminates `ADR-0021`'s self-scoped leakage into non-aOps sessions.
  - _Placement:_ `.agents/rules/enforcement-changes.md` in `academicOps` and parallel deployment rule files elsewhere.
- **`tools`:**
  - _Audience:_ sessions invoking optional domain research skills.
  - _Delivery:_ on-demand skill loading only once `plugins/tools/CORE.md` and `plugins/tools/hooks/handlers.py` (`observed` current `SessionStart` hook) are removed.
  - _Leakage:_ **None** (zero startup injection).
  - _Placement:_ `plugins/tools/skills/` only (hookless domain plugin).
- **`ida-telegram`:**
  - _Audience:_ Telegram-connected `claude` and `openclaw` sessions.
  - _Delivery:_ MCP server and `SessionStart` scoped to `clients = ["claude", "openclaw"]` (`read` in `build/marketplace.toml`).
  - _Leakage:_ **None** on `agy` or deployments omitting `ida-telegram`.
  - _Placement:_ `plugins/ida-telegram/` optional client-restricted channel plugin.

### Consequences

- Good, because uniting `crew` and `ida` removes circular coupling, cuts startup and project-rule noise, and turns `tools` into clean hookless domain skills.
- Good, because project-scoped `.agents/rules/enforcement-changes.md` removes `ADR-0021` delivery leakage from unrelated projects while keeping `HEARSAY_MODE` toggleability.
- Bad, because core `ida` sessions load orchestration, tracing, and gate packaging together (relying on `HEARSAY_MODE=off` when gate holds are unwanted) and displaced practices rely on workflow composition matching `## When to include`.
- **Falsification ("what would show it wrong"):** `ida/CORE.md` exceeds 20 lines or re-couples to `tools` or `ida-telegram`; workflow composers miss relocated practices lacking clear `## When to include` triggers; or an enforcement change merges in `academicOps` or deployment rule repos without a recorded delivery/leakage check.

## History

- 2026-12-06: Proposed consolidating `crew` into `ida` (superseding `ADR-0020` and completing `ADR-0021` startup placement), making `tools` hookless, keeping `ida-telegram` client-scoped, and thinning instructions/rules into `wf-*.md` workflows after commits `2510f0ae` and `7cd65297` left circular coupling and broken shipped-hook and lint checks (not measured).

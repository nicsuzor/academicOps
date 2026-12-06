---
status: accepted
date: 2026-12-06
decision-makers: ["framework-architect"]
---

# Consolidate Core Framework and Thin the Instruction Layer

## Context and Problem Statement

Splitting framework orchestration, axioms, hooks, and domain skills across overlapping plugins while duplicating guidance across startup files and project rules causes circular coupling, broken checks, context dilution, and delivery leakage into unrelated sessions. Every design choice answers to `specs/VISION.md`: `Simple wins`, `Subtract before adding`, `Govern process, not substance`, `Agents judge; mechanisms deliver`, `Core is small; the rest is replaceable`, and `Current state only`.

This record governs a `rule`-class change (seam consolidation and instruction/rule reduction). The 23 axioms in `plugins/ida/skills/axioms/` remain untouched under `ADR-0021` so any axiom addition, removal, or rewording goes in its own isolated proposal PR awaiting user approval before building. Separately, the question of where checked handbacks operate (work boundaries vs. each conversational turn) remains open with the user pending empirical hearsay evaluation; this record keeps existing per-turn hooks intact without pre-judging that boundary.

Prior positions and changed empirical evidence force consolidation:

- [ADR-0020](0020-extract-workflows-into-bayard-plugin.md) (`status: accepted`, 2026-12-02): `"Chosen option: a plugin of its own, bayard, because one owner for workflows keeps procedure in one place"` and `"crew now needs bayard installed"`.
- [ADR-0021](0021-decide-framework-changes-in-a-strategic-record-reviewed-before-and-after-building.md) (`status: proposed`, 2026-12-03): `"Placement: plugins/crew/CORE.md is the lightest placement that reaches both academicOps and deployment rule sessions without restructuring startup config; moving to project-local rules is deferred until startup config layout is settled."` and `"Leakage: Self-scoped. plugins/crew/CORE.md still reaches sessions working on non-aOps projects via SessionStart; those sessions must skip the rule via its scope clause."`
- [ADR-0015](0015-deliver-hearsay-gate-notices-to-the-agent-only.md) (`status: accepted`, 2026-11-24): `"Current state (the gate belongs to the Ida plugin, which a deployment can switch off)"` and `"agent-only notices with action-derived wording, because the gate is the agent's obligation, not the user's"`.
- **Changed empirical/code evidence:** Commits `2510f0ae` and `7cd65297` dissolved `bayard`, `pauli`, `sara`, and `aops-debug`, moved `craft` to `tools`, and deleted the framework-change and fix-the-class rules from `plugins/crew/CORE.md` without updating `ADR-0021`. That intermediate merge left `ida` and `crew` circularly coupled (`plugins/crew/hooks/handlers.py` calls `is_ida`, `plugins/ida/CORE.md` invokes `pauli` and `bayard` and names a missing `hydrate` skill, and `plugins/ida/skills/` references `crew`), broke `tests/test_shipped_hooks.py` (`test_every_axiom_is_live_in_the_built_clients` looks for moved axioms and `test_every_shipped_plugin_contains_portable_pyproject_toml` fails across built plugins), and broke `make lint` (`scripts/check_refs.py` reports 5 missing axiom paths and 2 stale allowances).

## Considered Options

1. **Change nothing.** Keep four plugins (`ida`, `crew`, `tools`, `ida-telegram`), all 17 `.agents/rules/` files, and current agent/skill prose. Leaves circular coupling and failing checks unresolved.
2. **Clarify or cut existing text only.** Keep the four-plugin split while trimming `CORE.md` and `.agents/rules/`. Reduces prose but retains `ida`/`crew` coupling and `tools` hook overhead.
3. **One package for everything.** Evaluated both a single-package bundle and a two-package split (`core+tools` plus `ida-telegram`). Rejected under `Core is small; the rest is replaceable`: domain skills (`tools`) are optional and replaceable, while `ida-telegram` carries Bun/MCP channel dependencies needed only on channel-capable clients.
4. **Three-plugin runtime seam plus thin required-assurance instructions (Chosen).**
   - **Merge `crew` into `ida`:** Single core plugin owning axioms, workflows, orchestration skills, tracing, `auto-mode.json`, and `HEARSAY_MODE`-toggleable gate. `plugins/ida/CORE.md` (<= 20 lines, passing `specs/agents/startup-core-routing.md` admission tests) combines `ida` hearsay/provenance/no-self-certification and composed-workflow adherence with `crew` PKB durable-memory, `< 8 KB` portal sizing, and fail-fast verbatim error reporting, stripping hardcoded actor invokes (`pauli`, `bayard`), missing `hydrate` references, and global aOps-dev leakage.
   - **Hookless standalone `tools`:** Relocate `craft` (`plugins/tools/skills/craft/`) into `ida` (since `craft` strictly authors framework instructions/workflows used by `ida`); keep `madr`, `phoenix`, `argument-map`, and the 10 domain skills in `tools`; delete `plugins/tools/CORE.md` and `plugins/tools/hooks/`; and remove cross-plugin refs so `ida` never depends on `tools` and `tools` runs with zero hooks and zero startup injection, with optional PKB integrations in specific skills.
   - **Optional `ida-telegram`:** Keep as an optional channel bridge for `clients = ["claude", "openclaw"]`.
   - **Admission-based `.agents/rules/` thinning:** Keep in `.agents/rules/` only required procedures assuring agents neither lie nor slack unseen or defining repo-local hard integrity boundaries; move authoring/workflow practices into `plugins/ida/skills/library/workflows/wf-*.md` (each with `## When to include`) or `craft`; remove duplicates:
     - _Keep (4):_ `rule-waivers.md` (folding `"preserve stated user asks and primary evidentiary records intact"` from `current-state-only.md`); `tests-verify-behaviour.md` (folding `policy-as-code.md`'s anti-tautology test rule); `headless-workers.md` (slimmed to non-silent `failed`/`partial` handover and no-`review` rule); `enforcement-changes.md` (repointing to `plugins/ida/skills/axioms/` and keeping the options-pass/map-sync rule).
     - _Move or remove (13):_ `architectural-decisions.md` -> `wf-decision-record.md` and `wf-spec.md`; `current-state-only.md` cleanup/rewrite practice -> `wf-code-task-base.md` and `remember`; `doc-taxonomy.md` and `maintain-indexes.md` -> `wf-spec.md`, `wf-code-task-base.md`, and `wf-decision-record.md`; `instructions-generalise.md`, `model-tiers.md`, `process-not-actor.md`, `runtime-workflow-composition.md` -> `craft` (`wf-rbg.md`/`wf-dispatch.md`); `polling.md` -> `wf-code-task-base.md` and `wf-dispatch.md`; `recurring-jobs.md` -> `wf-reconcile.md`; `use-native-mechanism.md` -> `wf-spec.md` and `wf-code-task-base.md`; remove `bounded-helpers.md` (fold efficiency tip into coordinator delegation) and standalone `policy-as-code.md`.

## Decision Outcome

Chosen option: **4 (Three-plugin runtime seam plus thin required-assurance instructions)**. Implemented on `refactor/slim`: plugins consolidated from 4 to 3 (`ida`, `tools`, `ida-telegram`), `.agents/rules/` thinned from 17 files to 4 required-assurance and boundary files (`enforcement-changes.md`, `headless-workers.md`, `rule-waivers.md`, `tests-verify-behaviour.md`), `plugins/ida/CORE.md` reduced to 8 lines (down from 17 alongside removed `plugins/crew/CORE.md` and `plugins/tools/CORE.md`), and displaced authoring and workflow practices moved into `plugins/ida/skills/library/workflows/wf-*.md` and `plugins/ida/skills/craft/SKILL.md`. It fulfills `Simple wins`, `Subtract before adding`, `Govern process, not substance`, `Agents judge; mechanisms deliver`, `Core is small; the rest is replaceable`, and `Current state only`.

### Enforcement Options Pass

Per [`specs/enforcement/enforcement.md`](../enforcement/enforcement.md), instructions and workflows come first:

- Place the concise 2-line framework-change and `/learn` trigger in `.agents/CORE.md` (referencing `.agents/rules/enforcement-changes.md`) for `academicOps`, ending global plugin `CORE.md` leakage.
- Relocate displaced workflow practices into `plugins/ida/skills/library/workflows/wf-*.md` selected at runtime via `## When to include` (verified repo-specific paths such as `tests/policy.toml`, `specs/ENFORCEMENT-MAP.md`, and the `dev` branch stay in `.agents/` and never leak into universal workflows).
- Retain existing structural/process enforcement (`plugins/ida/hooks/hearsay_gate.py` toggled via `HEARSAY_MODE` per `ADR-0015`, and Claude Code `auto-mode.json` per `ADR-0014`) with zero new hooks or mechanical checks.

### Delivery and Leakage

Per [`specs/enforcement/enforcement-map.md`](../enforcement/enforcement-map.md) section 4:

- **`ida` core (merged `ida` + `crew`):**
  - _Audience:_ every session with `ida` installed.
  - _Delivery:_ `build/axioms.py` loads `plugins/ida/skills/axioms/*.md`; `build/clients/claude.py` emits `axioms.jsonl` and `rules/*.md` (noting Claude Code plugins have no native `rules/` loader and subagents skip `SessionStart`, while `plugins/ida/hooks/handlers.py` injects `CORE.md` and `PREMISE_CHECK_POINTER` only); `build/clients/agy.py` emits `rules/*.md`; `build/clients/openclaw.py` emits `axioms.jsonl` (`observed`/`read`). `auto-mode.json` deploys via host/image `managed-settings.d/` drop-ins or `make install-dev`, not plain plugin install (`read` in `build/install.py` and `build/clients/claude.py`). Merging `crew` into `ida` removes duplicate `SessionStart` hooks and consolidates `lib/hooks/` staging across `ida`, `crew`, and `tools` into `ida` alone (`observed` in `build/build.py`).
  - _Leakage:_ aligned with `specs/ENFORCEMENT-MAP.md` -- `HEARSAY_MODE=off` suppresses gate holds only, while `PREMISE_CHECK_POINTER`, `honesty.md`, and `hearsay.md` still reach all installed roles.
  - _Placement:_ consolidated `plugins/ida/` package.
- **Project `.agents/CORE.md` and `.agents/rules/` (4 files):**
  - _Audience:_ agents working on `academicOps` (and deployment rule repos via local files).
  - _Delivery:_ consolidated `ida` `SessionStart` preserves `_get_workspace_core_md` (`observed` in `plugins/ida/hooks/handlers.py`), injecting `.agents/CORE.md` (with the 2-line framework-change and `/learn` trigger) in both Claude Code and `agy` whenever `.agents/CORE.md` exists; `.agents/rules/` alone fails Claude Code delivery absent root `CLAUDE.md`, while plugin `CORE.md` leaks globally. Subagents skip `SessionStart` in Claude Code (receiving `SubagentStart`'s `honesty.md` and hearsay reminders instead). External deployment rule repos lacking `.agents/CORE.md` need follow-on repo PRs rather than relying on deleted `plugins/crew/CORE.md`.
  - _Leakage:_ **None** into non-aOps projects.
  - _Placement:_ `.agents/CORE.md` and the 4 kept `.agents/rules/*.md` files in `academicOps`.
- **`tools`:**
  - _Audience:_ sessions invoking optional domain skills.
  - _Delivery:_ on-demand skill loading only (`plugins/tools/CORE.md` and `plugins/tools/hooks/` removed).
  - _Leakage:_ **None** (zero hooks and zero startup injection, with optional PKB integrations in specific skills).
  - _Placement:_ `plugins/tools/skills/` only (hookless domain plugin).
- **`ida-telegram`:**
  - _Audience:_ Telegram-connected `claude` and `openclaw` sessions.
  - _Delivery:_ MCP server and `SessionStart` scoped to `clients = ["claude", "openclaw"]` (`read` in `build/marketplace.toml`).
  - _Leakage:_ **None** on `agy` or sessions omitting `ida-telegram`.
  - _Placement:_ `plugins/ida-telegram/` optional channel bridge.

### Synchronized Records and Specs

Synchronized in PR #3867: `specs/ARCHITECTURE.md`, `specs/ENFORCEMENT-MAP.md`, `specs/README.md`, `specs/VISION.md`, `specs/agents/authoritative-user-task-reports.md`, `specs/agents/dump-faults-and-finds.md`, `specs/agents/dump-session-wrapup.md`, `specs/agents/external-state-recheck.md`, `specs/agents/face-ida-triage-and-tracked-requests.md`, `specs/agents/ida-interaction-rules.md`, `specs/agents/james.md`, `specs/agents/offering-filing-and-retiring-pkb-facts.md`, `specs/agents/prompt-hydration.md`, `specs/agents/reify.md`, `specs/agents/sara.md`, `specs/agents/startup-core-routing.md`, `specs/enforcement/auto-mode-classifier.md`, `specs/enforcement/brief-satisfiability.md`, `specs/enforcement/coordinator-failure-enforcement.md`, `specs/enforcement/enforcement-map.md`, `specs/enforcement/enforcement.md`, `specs/enforcement/evidence-contract-enforcement.md`, `specs/enforcement/evidence-contract.md`, `specs/enforcement/reviewer-class-standard-check.md`, `specs/enforcement/task-contract.md`, `specs/enforcement/workflow.md`, `specs/meta/doc-taxonomy.md`, `specs/observability/decision-trace.md`, `specs/observability/observability.md`, `specs/polecat/polecat-system.md`, `specs/polecat/spec-image-staleness-detection.md`, `specs/tools/argument-map-rendering.md`, `specs/workflows/conceptual-review-workflow.md`, `specs/workflows/plan-view.md`, `specs/workflows/reconcile.md`, `specs/workflows/research-decomposition.md`, `specs/workflows/strategic-review.md`, and `specs/workflows/workflow.md`, alongside status transitions for [ADR-0020](0020-extract-workflows-into-bayard-plugin.md) (`superseded by ADR-0032`), [ADR-0021](0021-decide-framework-changes-in-a-strategic-record-reviewed-before-and-after-building.md) (`accepted`), this record (`accepted`), and `specs/decisions/INDEX.md`.

### Consequences

- Good, because uniting `crew` and `ida` eliminates circular coupling, duplicate hooks, and multi-plugin `lib/hooks/` staging, and makes `tools` a standalone hookless skill library.
- Good, because `.agents/CORE.md` delivers the framework-change trigger across both Claude Code and `agy` in `academicOps` with zero external leakage.
- Bad, because core `ida` sessions load orchestration, tracing, and gate packaging together (with `PREMISE_CHECK_POINTER`/`honesty.md`/`hearsay.md` still firing when `HEARSAY_MODE=off`), external deployment rule repos need follow-on PRs for `.agents/CORE.md`, and displaced practices depend on runtime workflow composition matching `## When to include`.
- **Falsification ("what would show it wrong"):** `plugins/ida/CORE.md` exceeds 20 lines or re-couples to `tools` or `ida-telegram`; workflow composers miss relocated practices lacking clear `## When to include` triggers; or an enforcement change merges in `academicOps` or deployment rule repos without a recorded delivery/leakage check.

## History

- 2026-12-06: Proposed three-plugin seam (`crew` merged into `ida`, `craft` relocated to `ida`, hookless `tools`, client-scoped `ida-telegram`), `.agents/CORE.md` + admission-filtered `.agents/rules/` thinning, and `wf-*.md` workflow relocation after commits `2510f0ae` and `7cd65297` left circular coupling and broken shipped-hook and lint checks (PR #3867; not measured).
- 2026-12-06: Implemented and accepted on `refactor/slim` in PR #3867 -- commit `0f31a519c` consolidated `crew` and `craft` into `ida` and stripped `tools` hooks and `CORE.md` (4 plugins reduced to 3); commit `570d4fa64` thinned `.agents/rules/` from 17 to 4 files, reduced `plugins/ida/CORE.md` to 8 lines, placed the framework-change and `/learn` trigger in `.agents/CORE.md`, and relocated displaced practices into `wf-*.md` workflows and `craft`; commit `2a5c9f2cb` and follow-on Gate 2 review cures synchronized root docs, specs, enforcement map, craft/test compliance, and transition ADRs (not measured).

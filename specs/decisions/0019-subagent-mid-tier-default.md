---
status: accepted
date: 2026-12-25
decision-makers: framework maintainers
---

# Default Subagent Spawns to Mid-Tier Matched to Task Complexity

## Context and Problem Statement

On 2026-12-05, the owner issued a standing model-selection ruling scoped to **Ida and sub-Ida** (paraphrased from private records per `data-boundaries`): match subagent model tiers to task complexity, default to `mid-tier` rather than `fast` or `flagship`, keep twins and tool-using crew lookups on `mid-tier`, reserve `fast` for settled `fast`-tier roles (such as the workflow organiser) and checks that use no tools, reserve `flagship` for hard judgment, and never inherit or omit the model.

Prior to this decision, `plugins/ida/agents/ida.md` stated no tier default on twin or crew spawns while `SessionStart`-injected `plugins/crew/CORE.md`, `plugins/crew/agents/james.md`, `SURFACE-INIT.md`, and `specs/agents/agy-headless.md` listed `fast` first (`"defaulting to fast or mid-tier"` or `"fast, escalating to mid-tier"`). In live verification, Claude Ida sessions drifted to spawning twins on `fast` (`v2.0.1-rc.25`), and an initial compressed wording allowing `"stepping down to fast for lightweight checks"` caused `fast`-tier twin and tool-using `crew:pauli` lookup failures in `v2.0.1-rc.29` (`p1-r3`, `s-unrelated`, `p4-r3`). Leaving `james.md`, `SURFACE-INIT.md`, and `agy-headless.md` on `"fast or mid-tier"` after updating `CORE.md` also left a direct cross-surface contradiction across crew-container and non-plugin instructions.

How should `academicOps` express one consistent, vendor-agnostic capability-tier default across Ida and crew surfaces without overstating the reach of the 2026-12-05 ruling or moving settled `fast`-tier workflow-organiser calls off `fast`?

### Goal, Principles, and Classification

- **Goal**: Set `mid-tier` matched to task complexity (keeping twins off `fast`, stepping delegated subagents down to `fast` only for roles assigned to `fast` or checks that use no tools, reserving `flagship` for hard judgment, and never inheriting or omitting the model) across `plugins/ida/agents/ida.md`, `plugins/crew/CORE.md`, `plugins/crew/agents/james.md`, `SURFACE-INIT.md`, and `specs/agents/agy-headless.md` using abstract tier names only (`plugins/tools/skills/craft/SKILL.md`), while preserving all seven `fast`-tier workflow-organiser references.
- **Principles served (`specs/VISION.md`)**: `Authority is what was asked` (distinguishes what the 2026-12-05 Ida/sub-Ida ruling settles directly from cross-surface consistency alignment), `General, never specific` (abstract tiers only; zero vendor model IDs), `Simple wins`, `Subtract before adding`, and `Current state only`.
- **Classification**: **`rule`** (`specs/FRAMEWORK-CHANGE.md` step 2) -- updates default capability-tier rules across five instruction and spec files, with zero hooks, zero code changes, and zero universal axiom edits under `plugins/crew/rules/` (`.agents/rules/enforcement-changes.md`).

## Considered Options

- **Option 1: Change nothing** -- Leaves `ida.md` without a tier default and `CORE.md`, `james.md`, `SURFACE-INIT.md`, and `agy-headless.md` listing `fast` first, sustaining `fast`-tier twin and tool-using lookup failures.
- **Option 2: Update `plugins/ida/agents/ida.md` only (or `ida.md` + `CORE.md` only, leaving `james.md`, `SURFACE-INIT.md`, and `agy-headless.md` on `fast` first)** -- Updating `ida.md` alone leaves `SessionStart`-injected `CORE.md` contradicting `ida.md` inside interactive Ida sessions; updating `ida.md` + `CORE.md` alone (tried first) left named `crew:james` sessions (where `SessionStart` omits `CORE.md`), `SURFACE-INIT.md`, and `specs/agents/agy-headless.md` contradicting `CORE.md` and `craft/SKILL.md`.
- **Option 3: Cut default-tier guidance from `CORE.md`, `james.md`, and `SURFACE-INIT.md`** -- Removes actionable tier defaults from standalone `crew:james`, unnamed interactive sessions, and non-plugin pasted surfaces that never load `ida.md`.
- **Option 4: Set the `mid-tier` default across `ida.md` (no `fast` step-down for twins) and align `CORE.md`, `james.md`, `SURFACE-INIT.md`, and `specs/agents/agy-headless.md` to step down to `fast` only for settled `fast`-tier roles or checks that use no tools (chosen)** -- Implements the full 2026-12-05 ruling for Ida/sub-Ida and eliminates cross-surface contradictions on their own consistency and `rc.29` empirical merits while keeping all workflow-organiser calls on `fast`.

## Decision Outcome

Chosen option: **Option 4**.

### Capability-Tier Contract and Authority Basis

1. **Face Ida twin spawns (`plugins/ida/agents/ida.md` `## Ida`)**: Directs setting the twin's model explicitly -- defaulting to `mid-tier` matched to task complexity, reserving `flagship` for hard judgment, and never using `inherit` or omitting it (with no `fast` step-down for twins, because every twin invokes tools and enforces congruence and layout rules). Grounded directly in the owner's 2026-12-05 Ida/sub-Ida ruling.
2. **Sub-Ida crew delegation (`plugins/ida/agents/ida.md` `## Ida's twin`)**: Directs setting every delegated subagent's model explicitly -- defaulting to `mid-tier` matched to task complexity, stepping down to `fast` for roles assigned to `fast` or checks that use no tools, reserving `flagship` for hard judgment, and never using `inherit` or omitting it. Grounded directly in the owner's 2026-12-05 Ida/sub-Ida ruling.
3. **Cross-surface alignment (`plugins/crew/CORE.md`, `plugins/crew/agents/james.md`, `SURFACE-INIT.md`, `specs/agents/agy-headless.md`)**: States the identical `mid-tier` default (`stepping down to fast for roles assigned to fast or checks that use no tools, and reserving flagship for hard judgment; never inherit`). Outside Ida sessions, these four files sit beyond the 2026-12-05 Ida-scoped ruling and stand transparently on their own merits: removing the contradiction with `CORE.md` and `plugins/tools/skills/craft/SKILL.md` (`mid-tier` for general tasks and coordination), and narrowing `craft/SKILL.md`'s `"lightweight or high-volume steps"` to `"checks that use no tools"` based on `v2.0.1-rc.29` `p4-r3` showing tool-using lookups failing scope and parameter contracts on `fast`.
4. **Preserved `fast`-tier workflow-organiser calls**: All seven workflow-organiser (`crew:bayard`) references remain explicitly on `fast` (`plugins/ida/agents/ida.md` `Role routing` and `Coordinator work`, `plugins/crew/CORE.md`, `plugins/crew/agents/james.md`, `plugins/crew/skills/pull/SKILL.md`, and `plugins/crew/skills/reify/SKILL.md` description and body).

### Delivery, Leakage, and Placement

- **Audience**: Face Ida and sub-Ida (`ida.md`), interactive Ida, `crew`-role, and unnamed interactive sessions (`CORE.md`), `crew:james` sessions (`james.md`), non-plugin hosted/web chat surfaces (`SURFACE-INIT.md`), and readers of `specs/agents/agy-headless.md`.
- **Delivery**: `ida.md` and `james.md` build across Claude Code, Cowork, `agy`, and OpenClaw via `build/build.py`, `build/clients/{claude,agy,openclaw}.py`, and `build/marketplace.py` (`read`; runtime `inferred`); `plugins/crew/CORE.md` injects at `SessionStart` via `plugins/crew/hooks/handlers.py` (`_should_inject_ida_core`, `read`/`observed`) into interactive Ida, `POLECAT_ROLE=crew`, and unnamed interactive sessions while omitting named non-Ida agents (`james`, `pauli`, `bayard`, `headless-bare`) and bare polecat container/task runs; `SURFACE-INIT.md` is pasted manually (`read`; runtime `inferred`); `specs/agents/agy-headless.md` is read on demand (`read`).
- **Leakage**: Reaches standalone `crew:james`, unnamed interactive sessions, and pasted `SURFACE-INIT.md` surfaces intentionally so every shipped model-tier rule agrees; zero reach to `headless-bare` or bare polecat workers.
- **Placement**: Each rule sits in the single canonical file for its audience (`ida.md` for Ida/twin including hookless OpenClaw, `CORE.md` for `SessionStart`-injected interactive sessions, `james.md` for named `james` omitted by `SessionStart`, `SURFACE-INIT.md` for non-plugin surfaces, and `agy-headless.md` for headless worker specs).

### Consequences

- Good, because face Ida, sub-Ida, `CORE.md`, `james`, `SURFACE-INIT.md`, and `agy-headless.md` state one vendor-agnostic `mid-tier` default that keeps twins and tool-using lookups off `fast` while preserving `fast` for `crew:bayard` and no-tool checks.
- Bad, because trivial interactive queries handled via a twin and tool-using lookups in standalone `crew`/`james`/`SURFACE-INIT` sessions pay `mid-tier` rather than `fast` token rates.
- **What would show this decision wrong**: Live Ida or `james` runs still spawning twins or tool-using subagents on `fast`, or `crew:bayard` workflow-composition calls drifting off `fast` onto `mid-tier`.

## History

- **2026-12-25**: Proposed after `rc.25` Claude runs spawned twins on `fast`; revised after Step 6 `REVISE` (`#issuecomment-8075459739`) to scope the 2026-12-05 ruling honestly to `ida.md` + `CORE.md` and fix `handlers.py` delivery citations (`44a66d9d0`, built 2026-12-26).
- **2026-12-26**: Amended twice and built (`550d1d7ca`, `bf9a288e9`): first removed `fast` step-down on twins and narrowed `fast` to settled `fast`-tier roles or checks using no tools after `rc.29` `fast`-tier twin/lookup failures; then aligned `james.md`, `SURFACE-INIT.md`, and `specs/agents/agy-headless.md` with `CORE.md` to close the remaining cross-surface contradiction.

---
status: proposed
date: 2026-12-25
decision-makers: framework maintainers
---

# Default Subagents to `mid-tier` Matched to Task Complexity

**Implementation status**: **Proposed -- held unbuilt after Step 6 isolated review returned `REVISE` (PR #3962 `#issuecomment-8075459739` on `9074a530c`), pending revision and isolated Step 6 re-review before building per [`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md):12,32.** Zero plugin, agent, or spec-body edits for this decision are built.

## Context and Problem Statement

Four shipped `academicOps` instruction and specification files still direct `fast` as either the primary subagent model default or a co-default alongside `mid-tier`:

- [`plugins/crew/CORE.md`](../../plugins/crew/CORE.md):6 -- `"defaulting to 'fast' or 'mid-tier', reserving 'flagship' for hard judgment, and never using 'inherit' or omitting it."` (inline code ticks around tier names in source)
- [`plugins/crew/agents/james.md`](../../plugins/crew/agents/james.md):11 -- `"defaulting to 'fast' or 'mid-tier', reserving 'flagship' for hard judgment."`
- [`SURFACE-INIT.md`](../../SURFACE-INIT.md):18 -- `"('fast'/'mid-tier'; 'flagship' for hard judgment; never inherit)."`
- [`specs/agents/agy-headless.md`](../agents/agy-headless.md):22 -- `"select models by capability tier ('fast', escalating to 'mid-tier' or 'flagship' only when warranted by task complexity)"`.

On 2026-12-05, the owner issued a standing model-selection ruling (paraphrased from the owner's private knowledge base; no public record URL, per `data-boundaries`) requiring subagents launched by Ida and sub-Ida to match the model tier to task complexity, defaulting to the `mid-tier` tier rather than `fast` (while leaving settled `fast`-tier roles such as the workflow organiser unaffected, stepping down to `fast` for lightweight checks, reserving `flagship` for hard judgment, and never inheriting the parent model). In `v2.0.1-rc.25` live verification (public release commit `553fb817c`), Claude Ida sessions drifted to spawning twins on `fast` (`s-parallel-fanout`, `s-unrelated-t2`) even after user-level model policy alignment was planned, because `plugins/crew/CORE.md:6` is injected into Ida and crew sessions at `SessionStart` with `"fast or mid-tier"` and `specs/agents/agy-headless.md:22` still specifies `fast` as the sole baseline tier.

How should `academicOps`'s shipped capability-tier defaults align with the owner's 2026-12-05 standing ruling while staying model-agnostic (abstract tier names only, per [`plugins/tools/skills/craft/SKILL.md`](../../plugins/tools/skills/craft/SKILL.md):78) and keeping the workflow organiser (`crew:bayard`) on the `fast` tier?

### Goal, Principles, Authority, and Classification

- **Goal**: Ensure shipped `academicOps` instructions and specs never steer general subagent spawns onto `fast` by default, aligning all four surfaces to `mid-tier` matched to task complexity while keeping `fast` explicit for lightweight checks and roles assigned to `fast` (such as the workflow organiser) and `flagship` for hard judgment.
- **Principles served (`specs/VISION.md`)**: `Authority is what was asked` (follows the owner's 2026-12-05 standing model-selection ruling), `General, never specific` (abstract capability tiers only; zero vendor model IDs), `Simple wins`, and `Current state only`.
- **Classification**: **`rule`** (`specs/FRAMEWORK-CHANGE.md` step 2) -- reverses the default capability tier in `specs/agents/agy-headless.md:22` (`fast` -> `mid-tier`) and updates the default tier rule across `plugins/crew/CORE.md:6`, `plugins/crew/agents/james.md:11`, and `SURFACE-INIT.md:18`. Zero edits to universal axioms under `plugins/crew/rules/` (no Step 7 two-reviewer axiom approval required).
- **Authority and merge boundary (`specs/FRAMEWORK-CHANGE.md:32`; [ADR 0008](0008-reserved-decisions-reach-the-user-once.md))**: Settled directly by the owner's 2026-12-05 standing model-selection ruling (paraphrased from the owner's private knowledge base; no public record URL, per `data-boundaries`: match subagent tier to complexity, default to `mid-tier`, keep settled `fast`-tier roles such as the workflow organiser on `fast`, reserve `flagship` for hard judgment, never inherit). No new owner decision is required to build after Step 6 `PASS`; merging PR #3962 into `dev` remains reserved to the owner.

## Considered Options

- **Option 1: Change nothing** -- Leaves `specs/agents/agy-headless.md:22` directing `fast` as default and `CORE.md:6`, `james.md:11`, and `SURFACE-INIT.md:18` naming `fast` first as a co-default alongside `mid-tier`. Continues conflicting with the owner's 2026-12-05 standing ruling and encourages under-powered `fast`-tier twin and crew spawns when sessions read `CORE.md:6`. Rejected.
- **Option 2: Clarify or cut existing text (drop the default tier from shipped instructions and defer entirely to user policy)** -- Removes default tier guidance from `CORE.md:6`, `james.md:11`, `SURFACE-INIT.md:18`, and `agy-headless.md:22`, stating only "match task complexity per the user's model policy; never inherit". Rejected because standalone surfaces (`SURFACE-INIT.md`) and repositories without a local model-policy file lose an actionable default, and `agy-headless.md:22` still requires a capability-tier baseline for instruction authors.
- **Option 3 (chosen): Default to `mid-tier` matched to task complexity, with explicit `fast` step-down for lightweight checks and fast-tier roles** -- Updates all four files in place using abstract capability tiers only (exact proposed replacement text below):

  - `plugins/crew/CORE.md:6`:

    ```markdown
    - **Subagents never inherit the parent model**: Set the subagent model option explicitly on every spawn -- default to `mid-tier` (matching task complexity; step down to `fast` for lightweight checks or roles explicitly assigned to `fast`, and reserve `flagship` for hard judgment), and never use `inherit` or omit it.
    ```

  - `plugins/crew/agents/james.md:11` (model-selection sentence):

    ```markdown
    Set its model option explicitly -- never `inherit` or omit it -- defaulting to `mid-tier` (matching task complexity; stepping down to `fast` for lightweight checks or roles explicitly assigned to `fast`, and reserving `flagship` for hard judgment).
    ```

  - `SURFACE-INIT.md:18` (model-selection sentence; names `"the workflow organiser"` explicitly because `SURFACE-INIT.md` is pasted onto non-plugin standalone surfaces that do not load `bayard.md`):

    ```markdown
    Set subagent model explicitly (default to `mid-tier`; `fast` for lightweight checks or the workflow organiser; `flagship` for hard judgment; never inherit).
    ```

  - `specs/agents/agy-headless.md:22` (opening clause):

    ```markdown
    In general instructions, select models by capability tier (defaulting to `mid-tier` matched to task complexity, stepping down to `fast` for lightweight checks or roles assigned to `fast`, and reserving `flagship` for hard judgment) and do not hardcode concrete vendor model IDs into general instructions or defaults
    ```

  - `plugins/ida/agents/ida.md:79`, `plugins/crew/CORE.md:5`, `plugins/crew/agents/james.md:10`, `plugins/crew/skills/pull/SKILL.md:13`, and `plugins/crew/skills/reify/SKILL.md:8` keep the workflow organiser (`crew:bayard`) on the `fast` tier unchanged.

## Decision Outcome

Choose **Option 3**. It aligns every shipped surface in `academicOps` with the owner's 2026-12-05 standing ruling without hardcoding vendor model IDs, preserves `fast` for `crew:bayard` and lightweight checks, and avoids leaving standalone surfaces without a default.

### Enforcement Review (`.agents/rules/enforcement-changes.md`, Step 4)

- **Trigger**: Every subagent spawn across interactive Ida sessions, `crew` sessions, and standalone pasted surfaces.
- **Surface**: Four markdown instruction/spec files (`plugins/crew/CORE.md:6`, `plugins/crew/agents/james.md:11`, `SURFACE-INIT.md:18`, `specs/agents/agy-headless.md:22`). Zero hooks, zero code changes, zero edits to `plugins/crew/rules/**` or `plugins/ida-telegram/**`.
- **Scope**: Enforces model-tier selection hygiene only, never domain workflow substance.
- **Lightest-first & ADR 0015 check**: Instruction prose is the lightest layer because model selection depends on qualitative task-complexity judgment (`judgment-non-delegable`). Wording is a positive direction (`default to mid-tier ...`) using abstract capability tiers only (`craft/SKILL.md:78`); `"never inherit or omit"` is an existing clarifying limit retained unchanged, with zero new prohibitions and zero cross-plugin or MCP references.

### Delivery, Leakage, and Placement Review (`specs/FRAMEWORK-CHANGE.md`, Step 5)

- **Audience**: Interactive Ida sessions (face Ida and sub-Ida), `crew:james` coordinators, standalone `SURFACE-INIT.md` chat surfaces, and instruction authors reading `specs/agents/agy-headless.md`.
- **Delivery** (each path marked `observed`, `read`, or `inferred`):
  - `plugins/crew/CORE.md`: injected at `SessionStart` into interactive Ida and `crew`-role sessions on Claude Code and `agy` (`read`: `specs/agents/startup-core-routing.md`, `lib/hooks/session_start.py`; `observed` in `v2.0.1-rc.25` live `SessionStart` hooks); also built into `dist/crew-{claude,agy,openclaw}/` and `dist/cowork/crew/` (`read`: `build/build.py`). Runtime compliance after rebuild is `inferred` until post-build live verification.
  - `plugins/crew/agents/james.md`: built into `dist/crew-{claude,agy,openclaw}/agents/james.md` and `dist/cowork/crew/` (`read`: `build/build.py`, `build/clients/{claude,agy,openclaw}.py`); loaded whenever `james` runs (`inferred`).
  - `SURFACE-INIT.md`: manually pasted into non-plugin hosted chat surfaces (`read`: `SURFACE-INIT.md`); runtime effect is `inferred`.
  - `specs/agents/agy-headless.md`: repository specification (`read`), consulted by instruction authors and reviewers (`inferred`).
- **Leakage**:
  - **Bare polecat containers and non-Ida agents**: **None** for `CORE.md` (omitted per `specs/agents/startup-core-routing.md`, `read`).
  - **`crew:bayard` workflow-composition calls**: Explicitly preserved on `fast` across `ida.md:79`, `CORE.md:5`, `james.md:10`, `pull/SKILL.md:13`, and `reify/SKILL.md:8`, so the `mid-tier` default does not override Bayard's settled `fast` tier.
  - **Standalone `SURFACE-INIT.md` surfaces**: Naming `"the workflow organiser"` directly instead of `"roles assigned to fast"` prevents dangling references on surfaces without plugin definitions.
- **Placement**: Updating the four existing canonical locations in place keeps one source of truth per surface without moving text or introducing new files.

### Consequences

- Good, because shipped `academicOps` defaults match the owner's 2026-12-05 standing ruling and stop pulling Ida or `james` subagent spawns down to `fast`.
- Good, because abstract tier names (`fast`, `mid-tier`, `flagship`) keep `academicOps` vendor-agnostic across Claude Code, `agy`, and OpenClaw.
- Bad, because general subagent spawns that previously defaulted to `fast` use `mid-tier` token rates unless the caller explicitly steps down to `fast` for lightweight checks.
- **What would show this decision wrong**: Live post-build Claude or `agy` runs continuing to spawn twins or reasoning subagents on `fast` despite aligned defaults, or `crew:bayard` drifting off `fast` onto `mid-tier` without cause.

## History

- **2026-12-25**: Proposed (unbuilt) ahead of Step 6 isolated alignment and axiom review after independent review of post-`v2.0.1-rc.28` conformance edits identified flipping the shipped `fast`/`mid-tier` default as a `rule`-class change requiring a decision record before building.
- **2026-12-25 (Step 6 `REVISE` -- held unbuilt)**: Independent Step 6 isolated review (`#issuecomment-8075459739` on `9074a530c`) returned **`REVISE`** (Defects 19.1-19.3: overstated reach of the 2026-12-05 Ida/sub-Ida ruling onto `james.md`, `SURFACE-INIT.md`, `specs/agents/agy-headless.md`, and non-Ida `CORE.md` sessions while omitting `plugins/ida/agents/ida.md:36,77` from Placement; nonexistent `lib/hooks/session_start.py` cited as `read` instead of `plugins/crew/hooks/handlers.py:970-1045`; unnamed interactive sessions omitted from `CORE.md` Step 5 delivery/leakage; plus note to include `plugins/ida/agents/ida.md:121` among preserved `fast`-tier workflow-organiser refs). Held completely unbuilt pending revision and isolated Step 6 re-review.

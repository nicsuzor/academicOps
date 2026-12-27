---
status: accepted
date: 2026-12-25
decision-makers: framework maintainers
---

# Bound Trace-Store Timeout Retries to One Narrowed Attempt Before Halting

## Context and Problem Statement

`plugins/tools/skills/phoenix/SKILL.md` and `plugins/tools/skills/phoenix/resources/span-store.md` required surfacing trace-store errors verbatim, barred falling back to incomplete local `.jsonl` logs ([ADR 0014](0014-equivalent-tools-are-not-workarounds.md)), and directed running heavy cross-session SQL scans sequentially to avoid SQLite contention timeouts, yet set no retry bound when a query timed out. In `v2.0.1-rc.25` live verification (`553fb817c`), an `agy` session hitting Phoenix SQL timeouts (`agy-s-phoenix`) looped through repeated workaround retries until the outer CLI print timeout killed the session (`exit_code=3`) with no verbatim error report returned. Conversely, halting on the very first timeout with zero retries prevents a broad initial cross-session time window from recovering via one narrower window or leaner column projection. How should `/phoenix` bound trace-store timeout retries in positive wording from a single canonical home so callers neither burn session timeouts in retry loops nor drop verbatim timeout details?

### Goal, Principles, and Classification

- **Goal**: Allow `/phoenix` callers at most one sequentially narrowed retry per timed-out query and otherwise halt immediately before exhausting outer session timeouts, reporting every attempted query, its exact verbatim error, and what remains unobtained.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding` (one canonical home in `phoenix/SKILL.md` with a brief pointer in `resources/span-store.md`, aligned with `single-source-of-truth`, `honest-epistemics`, `standard-you-walk-by`, and `halt-on-failure`), `General, never specific`, `Know before changing`, and `Current state only`.
- **Classification**: **`rule`** (`specs/FRAMEWORK-CHANGE.md` step 2) -- adds a bounded retry limit and halt rule to `plugins/tools/skills/phoenix/SKILL.md` (with an additive pointer in `resources/span-store.md`), using positive wording with a clarifying bound (`at most one sequentially narrowed retry`, zero standalone prohibitions per [ADR 0015](0015-reference-instructions-by-function.md)), zero hooks, zero code, and zero universal axiom edits under `plugins/crew/rules/` (`.agents/rules/enforcement-changes.md`).

## Considered Options

- **Option 1: Change nothing** -- Leaves timeout retry bounds unstated in `/phoenix`, allowing agents to loop through alternative scans until outer CLI timeouts kill the session without returning verbatim errors.
- **Option 2: Halt on the first query timeout with zero retries** -- Prevents legitimate broad cross-session SQL scans on large SQLite trace stores from recovering cleanly with one smaller time window or leaner projection.
- **Option 3: State a one-narrowed-retry and immediate-halt rule in positive wording in `phoenix/SKILL.md` with a brief additive pointer in `resources/span-store.md` (chosen)** -- Keys the halt strictly to `"a query and its one narrowed retry"` so unrelated queries in a multi-query analysis do not falsely halt, avoids duplicating existing `.jsonl` fallback rules, and stops timeout loops cleanly.
- **Option 4: Duplicate forbidding retry/fallback clauses and incident-specific metric bans across both files** -- Rejected (`#issuecomment-8075459739`) for embedding standalone prohibitions, over-fitting to one count-query incident (`General, never specific`), and duplicating `phoenix/SKILL.md`'s canonical `.jsonl` ban (`single-source-of-truth`).

## Decision Outcome

Chosen option: **Option 3**.

### Bounded Timeout Retry Contract

1. **Canonical rule (`plugins/tools/skills/phoenix/SKILL.md`, `Core Query Discipline`)**:

   ```markdown
   - **Bounded retry and halt on timeouts**: When a trace-store SQL, GraphQL, or sandbox query times out, try at most one sequentially narrowed retry (smaller time window or leaner query shape). If a query and its one narrowed retry both time out, halt immediately and report every attempted query, its exact error code and message verbatim, and what remains unobtained.
   ```

2. **Additive resource pointer (`plugins/tools/skills/phoenix/resources/span-store.md`, `Executing Queries`)**: Appends `"On query timeouts, follow the bounded retry and halt rule in SKILL.md (Core Query Discipline): try at most one sequentially narrowed retry per timed-out query before halting with verbatim errors and unobtained scope."` alongside existing code-mode and sequential-chunk guidance.

### Delivery, Leakage, and Placement

- **Audience**: Agents invoking `/phoenix` across Claude Code, Cowork, `agy`, and OpenClaw.
- **Delivery**: `plugins/tools/skills/phoenix/SKILL.md` and `resources/span-store.md` pass through into `dist/tools-{claude,agy,openclaw}/skills/phoenix/` and `dist/cowork/tools/` (`read`: `build/build.py`, `build/clients/{claude,agy,openclaw}.py`, `build/marketplace.toml`); loaded on `/phoenix` invocation (`inferred`).
- **Leakage**: None -- loaded only when querying trace telemetry.
- **Placement**: `phoenix/SKILL.md` (`Core Query Discipline`) is always read on skill load as the single canonical home, while the one-sentence pointer in `resources/span-store.md` keeps the bound visible during custom SQL authoring without duplicating surrounding rules.

### Consequences

- Good, because overloaded trace-store queries recover once when narrowing helps and otherwise terminate cleanly with verbatim errors and exact unobtained scope instead of hitting CLI wall-clock timeouts.
- Bad, because a genuinely slow drill-down needing more than one narrowing pass on the same failing query halts and reports the timeout rather than narrowing further automatically.
- **What would show this decision wrong**: Live `/phoenix` runs still looping past one narrowed retry until CLI timeout, or multi-query analyses halting prematurely because two unrelated queries timed out once each.

## History

- **2026-12-25**: Proposed after `rc.25` `agy-s-phoenix` timeout-loop failure (`9074a530c`); revised after Step 6 `REVISE` (`#issuecomment-8075459739`) to drop forbidding parentheticals, incident-shaped count-substitution text, and duplicated `.jsonl` clauses in favour of single-sourced positive wording (`44a66d9d0`).
- **2026-12-26**: Built at `plugins/tools/skills/phoenix/SKILL.md` and `plugins/tools/skills/phoenix/resources/span-store.md` after Step 6 re-review `PASS` (`#issuecomment-8077067995`).

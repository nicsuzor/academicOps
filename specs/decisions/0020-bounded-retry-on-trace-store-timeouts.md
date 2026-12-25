---
status: accepted
date: 2026-12-25
decision-makers: framework maintainers
---

# Bound Trace-Store Timeout Retries to One Narrowed Attempt Before Halting

**Implementation status**: **Accepted and built** after independent Step 6 isolated re-review of `44a66d9d0` returned **`PASS`** (PR #3962 `#issuecomment-8077067995`, with non-blocking build Note 20a folded in). Built at [`plugins/tools/skills/phoenix/SKILL.md`](../../plugins/tools/skills/phoenix/SKILL.md):26 (`Core Query Discipline`, single canonical home) with a brief additive positive pointer appended to [`plugins/tools/skills/phoenix/resources/span-store.md`](../../plugins/tools/skills/phoenix/resources/span-store.md):15 (`Executing Queries`, preserving the existing two sentences per Note 20a), and synced in [`specs/README.md`](../README.md):31 (pending Step 10 isolated post-build review on PR #3962). `plugins/crew/rules/**` and `plugins/ida-telegram/**` remain untouched.

## Context and Problem Statement

[`plugins/tools/skills/phoenix/SKILL.md`](../../plugins/tools/skills/phoenix/SKILL.md) and [`plugins/tools/skills/phoenix/resources/span-store.md`](../../plugins/tools/skills/phoenix/resources/span-store.md) already required surfacing trace-store errors verbatim, prohibited falling back to local `.jsonl` files (`SKILL.md:3,12`, grounded under [ADR 0014](0014-equivalent-tools-are-not-workarounds.md):83), and directed running heavy cross-session SQL scans sequentially rather than concurrently to avoid SQLite contention timeouts (`SKILL.md:23`, `resources/span-store.md:15`). Neither file previously set an explicit retry bound when a Phoenix SQL, GraphQL, or sandbox query timed out.

In `v2.0.1-rc.25` live verification (public release commit `553fb817c`), an `agy` run querying a loaded Phoenix store hit repeated SQL timeouts (`agy-s-phoenix` `FAIL`), kept issuing workaround retries and alternative scans until the outer CLI print timeout terminated the session (`exit_code=3`), and failed to return a verbatim timeout report to the caller. Meanwhile, an unbounded `"zero retries"` reading of `halt-on-failure` would prevent a single sensible narrowing retry when an initial wide cross-session time window exceeds server query time limits.

Earlier attempt (`9074a530c`) appended forbidding parentheticals (`"(without launching concurrent scans or multi-step workaround loops)"`, `"(never substituting a different metric for the requested count or falling back to local .jsonl files)"`, and `"rather than looping through further retries or falling back to local .jsonl files"`) across both `SKILL.md` and `resources/span-store.md`, defending them in Step 4 as `"boundary prohibitions"` under [ADR 0015](0015-reference-instructions-by-function.md). Independent Step 6 review (`#issuecomment-8075459739`) returned **`REVISE`** on **Defect 20.1** (forbidding clauses, incident-shaped count-substitution wording breaching [`specs/VISION.md:35`](../VISION.md) and [`plugins/tools/skills/craft/SKILL.md:73`](../../plugins/tools/skills/craft/SKILL.md), and duplicated `.jsonl` fallback restatements breaching [`plugins/crew/rules/environment/single-source-of-truth.md:8`](../../plugins/crew/rules/environment/single-source-of-truth.md) and `specs/VISION.md:34`), plus two precision notes (keep `phoenix/SKILL.md` as the single canonical home with `resources/span-store.md` as a brief positive pointer, and separate `specs/VISION.md` principles from universal axioms).

How should `/phoenix` state a bounded timeout retry and halt rule cleanly in positive wording with one canonical home so agents neither burn session time limits in retry loops nor fail to report verbatim timeout errors and unobtained scope?

### Goal, Principles, Authority, and Classification

- **Goal**: Ensure `/phoenix` callers recover once when narrowing a broad query resolves a timeout, and otherwise halt immediately before exhausting caller timeouts, reporting every attempted query, its exact verbatim error, and what remains unobtained.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding` (single canonical home in `phoenix/SKILL.md`, zero duplicated `.jsonl` fallback restatements), `General, never specific` (covers the full trace-store timeout-loop class without incident-shaped examples), `Know before changing`, and `Current state only`.
- **Universal axioms aligned with**: `halt-on-failure` ([`plugins/crew/rules/soft_deny/halt-on-failure.md:8`](../../plugins/crew/rules/soft_deny/halt-on-failure.md)), `fail-fast` ([`plugins/crew/rules/none/fail-fast.md:8`](../../plugins/crew/rules/none/fail-fast.md)), `honest-epistemics` ([`plugins/crew/rules/environment/honest-epistemics.md:8`](../../plugins/crew/rules/environment/honest-epistemics.md)), and `single-source-of-truth` ([`plugins/crew/rules/environment/single-source-of-truth.md:8`](../../plugins/crew/rules/environment/single-source-of-truth.md)).
- **Classification**: **`rule`** (`specs/FRAMEWORK-CHANGE.md` step 2) -- adds a bounded retry limit and explicit halt gate in `plugins/tools/skills/phoenix/SKILL.md` (with a brief positive pointer in `plugins/tools/skills/phoenix/resources/span-store.md`). Zero edits to universal axioms under `plugins/crew/rules/` (no Step 7 two-reviewer axiom approval required).
- **Authority and merge boundary (`specs/FRAMEWORK-CHANGE.md:32`; [ADR 0008](0008-reserved-decisions-reach-the-user-once.md))**: Authorized within delegated conformance work (`exercise-authority`) once isolated Step 6 re-review returns `PASS`; merging PR #3962 into `dev` remains reserved to the owner.

## Considered Options

- **Option 1: Change nothing** -- Leaves timeout handling unstated in `phoenix/SKILL.md` and `resources/span-store.md`, allowing agents to loop through repeated query retries until external CLI timeouts kill the session without returning verbatim error details. Rejected.
- **Option 2: Clarify `halt-on-failure` with zero retries** -- Directs halting immediately on the very first query timeout with zero narrowing retry. Rejected because legitimate broad time-window scans on large SQLite trace stores can often succeed cleanly with one narrowed window or projected query without violating fail-fast hygiene.
- **Option 3 (chosen and built -- closed Defect 20.1 and both precision notes, folding in Step 6 Note 20a): State the bounded one-narrowed-retry and halt rule in positive wording with `plugins/tools/skills/phoenix/SKILL.md` as its single canonical home and a brief additive positive pointer in `plugins/tools/skills/phoenix/resources/span-store.md`** -- Drops all forbidding parentheticals, incident-shaped count-substitution wording, and duplicated `.jsonl` fallback clauses (already canonical at `phoenix/SKILL.md:12` under ADR 0014:83 and `:3`), keying the halt strictly on `"a query and its one narrowed retry"` so unrelated queries in a multi-query session do not falsely halt:

  - `plugins/tools/skills/phoenix/SKILL.md:26` (`Core Query Discipline` -- single canonical home):

    ```markdown
    - **Bounded retry and halt on timeouts**: When a trace-store SQL, GraphQL, or sandbox query times out, try at most one sequentially narrowed retry (smaller time window or leaner query shape). If a query and its one narrowed retry both time out, halt immediately and report every attempted query, its exact error code and message verbatim, and what remains unobtained.
    ```

  - `plugins/tools/skills/phoenix/resources/span-store.md:15` (`Executing Queries` -- appended additively to preserve the existing two sentences on Phoenix MCP code-mode invocation and sequential multi-chunk sweeps per Note 20a, deferring to `SKILL.md` `Core Query Discipline`):

    ```markdown
    On query timeouts, follow the bounded retry and halt rule in `SKILL.md` (`Core Query Discipline`): try at most one sequentially narrowed retry per timed-out query before halting with verbatim errors and unobtained scope.
    ```

- **Option 4 (earlier `REVISE`d `9074a530c` attempt): Duplicate the rule across both files with forbidding parentheticals for concurrent loops, count substitution, and `.jsonl` fallbacks** -- Rejected after Step 6 `REVISE` (`#issuecomment-8075459739`, Defect 20.1): embeds forbidding clauses failing the owner's prohibition test, over-fits to one count-query incident (`specs/VISION.md:35`, `craft/SKILL.md:73`), and duplicates rules already stated canonically at `phoenix/SKILL.md:3,12,23` (`single-source-of-truth.md:8`, `specs/VISION.md:34`).

## Decision Outcome

Choose **Option 3**. It gives agents one disciplined sequentially narrowed retry while halting cleanly on repeated timeouts in positive wording, keeps `phoenix/SKILL.md` as the single canonical home (`single-source-of-truth.md:8`), aligns with `halt-on-failure`, `fail-fast`, and `honest-epistemics`, and adds zero new prohibitions.

### Enforcement Review (`.agents/rules/enforcement-changes.md`, Step 4)

- **Trigger**: Trace-store SQL, GraphQL, or sandbox query timeouts inside `/phoenix`.
- **Surface**: `plugins/tools/skills/phoenix/SKILL.md` (`Core Query Discipline`, canonical home) and `plugins/tools/skills/phoenix/resources/span-store.md` (`Executing Queries`, brief positive pointer). Zero hooks, zero executable code, zero edits to `plugins/crew/rules/**` or `plugins/ida-telegram/**`.
- **Scope**: Enforces trace-store query failure hygiene only, never domain analysis substance.
- **Lightest-first & ADR 0015 positive-wording check (zero new prohibitions)**:
  - Instruction prose is the lightest layer because judging how to narrow a broad time window or query shape on one retry is qualitative judgment.
  - Under the owner's prohibition test and [ADR 0015](0015-reference-instructions-by-function.md):32-38, Option 3 uses pure positive wording with a clarifying bound (`at most one sequentially narrowed retry`) and introduces **zero new prohibitions** (no ADR 0015 three-part prohibition case is needed). Reporting every attempted query, its exact error code and message verbatim, and what remains unobtained covers the full class alongside loaded `honest-epistemics`; sequential heavy scans remain at `SKILL.md:23` and the local `.jsonl` prohibition remains canonically at `SKILL.md:12` (ADR 0014:83) and `:3`.
  - Zero cross-plugin or unauthorized MCP references: Phoenix is the skill's own subject under [ADR 0015](0015-reference-instructions-by-function.md):44 Ground 2.

### Delivery, Leakage, and Placement Review (`specs/FRAMEWORK-CHANGE.md`, Step 5)

- **Enforcement map check**: Checked `specs/enforcement/`; this repository has no separate deployment enforcement map file.
- **Audience**: Any agent invoking the `/phoenix` skill across Claude Code, Cowork, `agy`, and OpenClaw.
- **Delivery** (each path marked `observed`, `read`, or `inferred`):
  - `plugins/tools/skills/phoenix/SKILL.md` and `plugins/tools/skills/phoenix/resources/span-store.md`: passed through into `dist/tools-{claude,agy,openclaw}/skills/phoenix/` and `dist/cowork/tools/` (`read`: `build/build.py:117,202-217,317`, `build/marketplace.toml:17-21`, `build/clients/claude.py:15`, `build/clients/agy.py:18`, `build/clients/openclaw.py:6`); loaded on `/phoenix` invocation (`inferred` post-build runtime compliance until live verification).
- **Leakage**: **None** -- `/phoenix` is loaded only on skill invocation; sessions that do not query trace telemetry are unaffected.
- **Placement**: Keeping the canonical bounded-retry rule in `plugins/tools/skills/phoenix/SKILL.md` (`Core Query Discipline`, always read on skill load) with a single positive pointer in `plugins/tools/skills/phoenix/resources/span-store.md` (`Executing Queries`, which already defers to `SKILL.md` at `:15`) honours `single-source-of-truth.md:8` while keeping the bound visible when writing custom SQL.

### Consequences

- Good, because timeout failures on overloaded trace stores terminate cleanly with verbatim errors and exact unobtained scope instead of exhausting session wall-clock limits.
- Good, because one sequentially narrowed retry still lets overly broad initial scans recover cleanly while positive wording and single-home placement eliminate prohibition bloat and rule duplication.
- Bad, because a genuinely slow multi-step drill-down that needs more than one narrowing pass on the same failing query must halt and report the timeout rather than keep narrowing automatically.
- **What would show this decision wrong**: Post-build live `/phoenix` runs still looping past one narrowed retry until CLI timeout, or valid multi-query analyses halting prematurely because two unrelated queries timed out once each.

## History

- **2026-12-25**: Proposed (unbuilt) ahead of Step 6 isolated alignment and axiom review after independent review of post-`v2.0.1-rc.28` conformance edits classified the bounded timeout retry cap as a `rule`-class mechanism requiring Step 6 review before building and flagged the ambiguous `"or a second query"` phrasing for alignment with `"a query and one narrowed retry"`.
- **2026-12-25 (Step 6 `REVISE` -- held unbuilt)**: Independent Step 6 isolated review (`#issuecomment-8075459739` on `9074a530c`) returned **`REVISE`** (Defect 20.1: forbidding parentheticals, incident-shaped count-substitution clause, and duplicated `.jsonl` fallback restatements failing the owner's prohibition test and `single-source-of-truth`; plus notes to keep `phoenix/SKILL.md` as single canonical home with a brief pointer in `resources/span-store.md` and separate `specs/VISION.md` principles from universal axioms at `:22`). Held completely unbuilt pending revision and isolated Step 6 re-review.
- **2026-12-25 (revised in place to close Step 6 Defect 20.1 and both precision notes -- unbuilt, pending isolated Step 6 re-review)**: Rewrote the bounded retry and halt rule cleanly in positive wording (dropping the forbidding parentheticals, the incident-shaped count-substitution clause, and the duplicated `.jsonl` fallback clauses) and updated Step 4 to drop the prohibition-exception defense (Defect 20.1); made `plugins/tools/skills/phoenix/SKILL.md` (`Core Query Discipline`) the single canonical home with a brief positive pointer in `plugins/tools/skills/phoenix/resources/span-store.md` (`Executing Queries`); and separated `specs/VISION.md` principles from universal axioms (`halt-on-failure`, `fail-fast`, `honest-epistemics`, `single-source-of-truth`). Synced `specs/README.md:31`. Remains `status: proposed` and completely unbuilt pending isolated Step 6 re-review.
- **2026-12-26 (Step 6 re-review PASS & Stage 3 build)**: Independent Step 6 isolated re-review of `44a66d9d0` (PR #3962 `#issuecomment-8077067995`) returned **`PASS`** with non-blocking Note 20a. Built Option 3 at `plugins/tools/skills/phoenix/SKILL.md:26` (`Core Query Discipline`) and appended the brief positive pointer additively to `plugins/tools/skills/phoenix/resources/span-store.md:15` (preserving both existing sentences per Note 20a), flipped status to `accepted`, and synced `specs/README.md:31`. Left `plugins/crew/rules/**` and `plugins/ida-telegram/**` untouched. Awaits Step 10 isolated post-build review before merge.

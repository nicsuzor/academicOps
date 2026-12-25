---
status: proposed
date: 2026-12-25
decision-makers: framework maintainers
---

# Bound Trace-Store Timeout Retries to One Narrowed Attempt Before Halting

**Implementation status**: **Proposed -- held unbuilt after Step 6 isolated review returned `REVISE` (PR #3962 `#issuecomment-8075459739` on `9074a530c`), pending revision and isolated Step 6 re-review before building per [`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md):12,32.** Zero skill or resource edits for this decision are built.

## Context and Problem Statement

[`plugins/tools/skills/phoenix/SKILL.md`](../../plugins/tools/skills/phoenix/SKILL.md) and [`plugins/tools/skills/phoenix/resources/span-store.md`](../../plugins/tools/skills/phoenix/resources/span-store.md) require surfacing trace-store errors verbatim and prohibit falling back to local `.jsonl` files (`SKILL.md:12`), and instruct running heavy cross-session scans sequentially to reduce SQLite contention timeouts (`SKILL.md:23`). Neither file sets an explicit retry bound when a Phoenix SQL, GraphQL, or sandbox query times out.

In `v2.0.1-rc.25` live verification (public release commit `553fb817c`), an `agy` run querying a loaded Phoenix store hit repeated SQL timeouts (`agy-s-phoenix` `FAIL`), kept issuing workaround retries and alternative scans until the outer CLI print timeout terminated the session (`exit_code=3`), and failed to return a verbatim timeout report to the caller. Meanwhile, an unbounded `"zero retries"` reading of `halt-on-failure` would prevent a single sensible narrowing retry when an initial wide cross-session time window exceeds server query time limits.

How should `/phoenix` bound retries on trace-store timeouts so agents neither burn session time limits in retry loops nor fail to report verbatim timeout errors and unobtained scope?

### Goal, Principles, Authority, and Classification

- **Goal**: Ensure `/phoenix` callers recover once when narrowing a broad query resolves a timeout, and otherwise halt cleanly before exhausting caller timeouts, reporting every attempted query, its exact verbatim error, and what remains unobtained.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `General, never specific`, `Know before changing`, and `halt-on-failure` / `fail-fast` / `honest-epistemics`.
- **Classification**: **`rule`** (`specs/FRAMEWORK-CHANGE.md` step 2) -- adds a bounded retry limit and explicit halt gate in `plugins/tools/skills/phoenix/SKILL.md` and `plugins/tools/skills/phoenix/resources/span-store.md`. Zero edits to universal axioms under `plugins/crew/rules/` (no Step 7 two-reviewer axiom approval required).
- **Authority and merge boundary (`specs/FRAMEWORK-CHANGE.md:32`; [ADR 0008](0008-reserved-decisions-reach-the-user-once.md))**: Authorized within delegated conformance work (`exercise-authority`) once Step 6 passes; merging PR #3962 into `dev` remains reserved to the owner.

## Considered Options

- **Option 1: Change nothing** -- Leaves timeout handling unstated in `phoenix/SKILL.md` and `resources/span-store.md`, allowing agents to loop through repeated query retries until external CLI timeouts kill the session without returning verbatim error details. Rejected.
- **Option 2: Clarify `halt-on-failure` with zero retries** -- Directs halting immediately on the very first query timeout with zero narrowing retry. Rejected because legitimate broad time-window scans on large SQLite trace stores can often succeed cleanly with one narrowed window or projected query without violating fail-fast hygiene.
- **Option 3 (chosen): Allow at most one narrowed retry per timed-out query, then halt immediately with verbatim errors and unobtained scope** -- Adds one aligned rule in both `plugins/tools/skills/phoenix/SKILL.md` (`Core Query Discipline`) and `plugins/tools/skills/phoenix/resources/span-store.md` (`Executing Queries`):

  - `plugins/tools/skills/phoenix/SKILL.md`:

    ```markdown
    - **Halt on repeated timeouts**: When a trace-store SQL, GraphQL, or sandbox query times out, narrow the time window or query shape at most once (without launching concurrent scans or multi-step workaround loops). If a query and its one narrowed retry both time out, **halt immediately** and report every attempted query, its exact error code and message verbatim, and what remains unobtained (never substituting a different metric for the requested count or falling back to local `.jsonl` files).
    ```

  - `plugins/tools/skills/phoenix/resources/span-store.md`:

    ```markdown
    - **Halt on repeated timeouts**: If a query and one narrowed retry both time out, halt immediately and report every attempted query, its verbatim timeout error, and the unobtained scope rather than looping through further retries or falling back to local `.jsonl` files.
    ```

Note: Both locations key the halt strictly on `"a query and its one narrowed retry"` (avoiding ambiguity across unrelated queries in a multi-query session) and stay general to the timeout-loop class rather than quoting incident-specific workaround examples (`craft/SKILL.md:65`).

## Decision Outcome

Choose **Option 3**. It gives agents one disciplined narrowing attempt while stopping runaway timeout loops cleanly under `halt-on-failure`, preserving verbatim error reporting and unobtained-scope honesty.

### Enforcement Review (`.agents/rules/enforcement-changes.md`, Step 4)

- **Trigger**: Trace-store SQL, GraphQL, or sandbox query timeouts inside `/phoenix`.
- **Surface**: `plugins/tools/skills/phoenix/SKILL.md` and `plugins/tools/skills/phoenix/resources/span-store.md`. Zero hooks, zero executable code, zero edits to `plugins/crew/rules/**` or `plugins/ida-telegram/**`.
- **Scope**: Enforces trace-store query failure hygiene only, never domain analysis substance.
- **ADR 0015 three-part written case for boundary prohibitions**:
  1. _What it prevents_: Runaway multi-step timeout retry loops that exhaust session/CLI timeouts (`exit_code=3`), silent substitution of an unrelated metric for an unobtained count, and fallback to incomplete local `.jsonl` files (already grounded by [ADR 0014](0014-equivalent-tools-are-not-workarounds.md):83).
  2. _Why it is certainly needed_: Directly observed in `v2.0.1-rc.25` live verification (`agy-s-phoenix` `FAIL` hitting CLI `print_timeout` after repeated timeout retries without returning a verbatim error report).
  3. _Why a tool permission cannot enforce it_: Tool permissions cannot distinguish a legitimate narrowed follow-up query from an unbounded timeout-workaround loop or detect semantic substitution of one metric for another.

### Delivery, Leakage, and Placement Review (`specs/FRAMEWORK-CHANGE.md`, Step 5)

- **Audience**: Any agent invoking the `/phoenix` skill across Claude Code, Cowork, `agy`, and OpenClaw.
- **Delivery** (each path marked `observed`, `read`, or `inferred`):
  - `plugins/tools/skills/phoenix/SKILL.md` and `plugins/tools/skills/phoenix/resources/span-store.md`: passed through into `dist/tools-{claude,agy,openclaw}/skills/phoenix/` and `dist/cowork/tools/` (`read`: `build/build.py`, `build/clients/{claude,agy,openclaw}.py`); loaded on `/phoenix` invocation (`inferred`).
- **Leakage**: **None** -- `/phoenix` is loaded only on skill invocation; sessions that do not query trace telemetry are unaffected.
- **Placement**: Placing the primary rule in `phoenix/SKILL.md` (always read on skill load) with a matching one-sentence summary in `resources/span-store.md` (read before custom SQL) ensures callers writing raw SQL see the bound at both decision points.

### Consequences

- Good, because timeout failures on overloaded trace stores terminate cleanly with verbatim errors and exact unobtained scope instead of exhausting session wall-clock limits.
- Good, because one narrowed retry still lets overly broad initial scans recover cleanly.
- Bad, because a genuinely slow multi-step drill-down that needs more than one narrowing pass on the same failing query must halt and report the timeout rather than keep narrowing automatically.
- **What would show this decision wrong**: Post-build live `/phoenix` runs still looping past one narrowed retry until CLI timeout, or valid multi-query analyses halting prematurely because two unrelated queries timed out once each.

## History

- **2026-12-25**: Proposed (unbuilt) ahead of Step 6 isolated alignment and axiom review after independent review of post-`v2.0.1-rc.28` conformance edits classified the bounded timeout retry cap as a `rule`-class mechanism requiring Step 6 review before building and flagged the ambiguous `"or a second query"` phrasing for alignment with `"a query and one narrowed retry"`.
- **2026-12-25 (Step 6 `REVISE` -- held unbuilt)**: Independent Step 6 isolated review (`#issuecomment-8075459739` on `9074a530c`) returned **`REVISE`** (Defect 20.1: forbidding parentheticals, incident-shaped count-substitution clause, and duplicated `.jsonl` fallback restatements failing the owner's prohibition test and `single-source-of-truth`; plus notes to keep `phoenix/SKILL.md` as single canonical home with a brief pointer in `resources/span-store.md` and separate `specs/VISION.md` principles from universal axioms at `:22`). Held completely unbuilt pending revision and isolated Step 6 re-review.

---
status: proposed
date: 2026-12-27
decision-makers: framework maintainers
---

# Remove the Fail-Fast Axiom and Simplify Failure-Handling Rules

**Implementation status**: **Proposed and unbuilt** on `feat/v2-conformance` (PR `#3962`), ahead of the two independent Step 7 axiom reviews required by [`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) (one alignment and axiom review, and one reviewer briefed to argue for leaving the axioms unchanged, neither seeing the other's verdict). Zero edits to `plugins/crew/rules/**`, `plugins/crew/CORE.md`, tests, or other instructions are included in this proposal. Once accepted and built, this record replaces the earlier reserved-axiom clarification approach in [ADR 0014](0014-equivalent-tools-are-not-workarounds.md); merging PR `#3962` into `dev` remains reserved to the owner.

## Context and Problem Statement

Broad failure-handling axioms written as unconditional halt-on-any-failure and zero-workaround rules collide with legitimate equivalent-tool selection, non-blocking fault continuation, and graceful degradation. Patching those collisions with exception clauses across instructions, decision records, and axioms creates brittle rules that claim checkers and classifiers misapply and agents struggle to interpret consistently across projects.

On 2026-12-27, the owner rejected accumulating exception clauses inside universal axioms, revisited why `fail-fast` was originally introduced (to stop agents from writing custom scripts around MCP servers when checking whether tools worked), affirmed that omitting mention of a broken component remains wrong even when the final answer is right, and authorized removing `fail-fast` and applying five concise, exception-free wording changes on `feat/v2-conformance` (PR `#3962`) after two independent axiom reviews.

How should `academicOps` simplify its universal failure-handling axioms and core instructions so that rules stay short, general, and free of exception clauses while preserving disclosure of failures, respect for check/guard/permission refusals, fault logging, and write-retry safety?

### Goal, Principles, Universal Axioms, Classification, and Authority

- **Goal**: Replace broad, exception-prone failure-handling axiom prose with concise, exception-free universal rules: remove `fail-fast`, preserve mandatory failure disclosure in `standard-you-walk-by`, narrow `halt-on-failure` to explicit check, guard, or permission refusals, let agents carry on with independent work after logging a framework fault once in `exercise-authority`, and place write-retry verification in `plugins/crew/CORE.md`.
- **Principles served ([`specs/VISION.md`](../VISION.md))**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Govern process, not substance`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, `Know before changing`, `Nothing certifies itself`, `Core is small; the rest is replaceable`, and `Current state only`. (Note: [`specs/VISION.md:13`](../VISION.md) also lists `fail fast` as a success criterion; see Consequences for Other Repository Text and Tests.)
- **Related universal axioms** (separate from `VISION.md` principles): `categorical-imperative` (still rejects ad-hoc workarounds and single-use migration scripts), `honest-epistemics` (evidence-bounded claims), `closure` (never infer authorization from silence; halt on conflicts), `single-source-of-truth`, and `proportionate`.
- **Classification**: **`axiom`** ([`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) step 2 -- heaviest class applies: removes one universal axiom and rewords three universal axioms under `plugins/crew/rules/`, alongside one instruction addition to `plugins/crew/CORE.md`). Triggers **Step 7** (cross-project failure pattern, general wording no longer than needed, two independent reviewers who do not see each other's verdicts with one briefed to argue for no change, and explicit owner authorization).
- **Authority and limits**: Explicitly authorized by the owner on 2026-12-27 for these five changes on `feat/v2-conformance` (PR `#3962`) only, gated on both Step 7 reviews passing first. Every other universal axiom remains reserved to the owner. `dev`, `main`, releases or tags, merging PR `#3962`, and live tests are out of scope.

### Current Recorded Position, Earlier Attempts, and What Changed

Current governing text quoted verbatim at `feat/v2-conformance` (`75cd8b32a`):

- [`plugins/crew/rules/none/fail-fast.md:1-8`](../../plugins/crew/rules/none/fail-fast.md) (universal axiom, flattened to `rules/fail-fast.md` and served via `hearsay://rules/axioms`; excluded from `auto-mode.json`):
  - `description` (line 2): `"Everything Must Work. Halt and escalate on any infrastructure failure or conflicting demand."`
  - Body (line 8):
    > Stop immediately when instructions or tools fail or conflict leaving preconditions broken or state uncertain; no workarounds. When directed to take an explicit route, take no alternate route; fix owned route failures or track them to done (reporting alone is insufficient). Retry only transient errors after checking primary state on mutating calls to avoid duplicate effects. Never suppress errors, accept silent failures, or fall back to unauthorized defaults (act on explicit user-chosen or quoted-relayed choices without re-asking).
- [`plugins/crew/rules/environment/standard-you-walk-by.md:1-8`](../../plugins/crew/rules/environment/standard-you-walk-by.md) (universal axiom, `autoMode.environment`, flattened `rules/`, and `hearsay://rules/axioms`):
  - `description` (line 2): `"The standard you walk by is the standard you accept; fix incidental mistakes and stale information immediately or dispatch a worker for complex cleanup."`
  - Body (line 8):
    > The standard you walk by is the standard you accept. When you notice an incidental or unrelated mistake, or information that should be cleaned (deleted, consolidated, or updated), you must fix it rather than leave it broken: do quick cleanup (a few minutes) in the background immediately; if it is complex work, you may dispatch a worker.
- [`plugins/crew/rules/soft_deny/halt-on-failure.md:1-8`](../../plugins/crew/rules/soft_deny/halt-on-failure.md) (universal axiom, `autoMode.soft_deny`, flattened `rules/`, and `hearsay://rules/axioms`):
  - `description` (line 2): `"Halt on failure and report verbatim without workarounds, fallbacks, or bypasses."`
  - Body (line 8):
    > Halt immediately and report verbatim whenever a tool, dependency, MCP server, or validation fails. Fail loud on an unreachable PKB -- never silently fall back (e.g. to local files, CLI fallbacks, or cached assumptions). Never mask errors, swallow failures (`|| true`, `2>/dev/null` on checks), bypass locks, or use `--no-verify`, `--force`, `--override`, or `--skip` past a failing hook, test, or guard refusal; stop and report refusals verbatim. After a transient anomaly, proceed only after directly inspecting primary state, reconciling duplicates, surfacing the anomaly, and confirming preconditions hold.
- [`plugins/crew/rules/allow/exercise-authority.md:13`](../../plugins/crew/rules/allow/exercise-authority.md) (universal axiom, `autoMode.allow`, flattened `rules/`, and `hearsay://rules/axioms`):
  > - _Framework fault_ (a tool, guard, credential, server or instruction fails or conflicts, including a refused tool within your authority): log it once as a fault task with the verbatim error, mark your task blocked on it, and stop quietly until it is fixed.
- [`plugins/crew/CORE.md:1-6`](../../plugins/crew/CORE.md) (plugin startup core injected on qualifying `SessionStart` events; note line 3 already requires quoting tool errors verbatim even if an equivalent tool succeeds, and no write-retry verification rule exists yet):
  > # Crew Core
  >
  > - **Hand back a conclusion and its justification**: In any format; the claim check does the restating. Open with what you were asked and your conclusion, cite every source, report truncated or capped searches (query and cap/boundary) and unchecked sources, quote tool errors verbatim (status code and raw text, even if an equivalent tool succeeds), and name anything not done with its reason. User replies stay plain prose.
  > - **Send back defective reports**: If a report you receive does not hold up on its face, send it back to its author rather than looking up its facts yourself.
  > - **Coordinator work**: For any multi-step coordinator or recurring job, get its steps from the workflow organiser (keeping compositions template-only) on the `fast` tier once (it writes them onto the job's tracking task; for a job without one, the session that sets up the job puts them in its recurring prompt), and follow them on every run until the job's ask changes; add nothing (skip for a single lookup or question, a specific action the user directed for this session, or an urgent request the user supervises in this session).
  > - **Subagents never inherit the parent model**: Set the subagent model option explicitly on every spawn -- defaulting to `mid-tier` (matching task complexity; stepping down to `fast` for roles explicitly assigned to `fast` or checks that use no tools, and reserving `flagship` for hard judgment), and never using `inherit` or omitting it.
- [ADR 0014](0014-equivalent-tools-are-not-workarounds.md)`:63,94-97` (prior decision on equivalent tools):
  - Line 63:
    > Chosen option: **Option 2: Clarify and cut single-tool / broad fallback wording across non-axiom `academicOps` files in place, keeping universal axioms untouched for owner revision**, accepted and built after Step 6 independent alignment and axiom review (`PASS`, PR `#3962` comment `8056067213`).
  - Line 96 (reserved single-sentence clarification proposed for the owner):
    > "Another available tool that does the same job under the same authority and safeguards is not a workaround or fallback."

Earlier attempts:

1. **PR `#3789` (closing `#3429`)**: Tightened `fail-fast.md` after credential-borrowing incidents (`#3429`), adding `"no workarounds"` and `"When directed to take an explicit route, take no alternate route; fix owned route failures or track them to done"`. That wording was broad enough to sweep in legitimate equivalent-tool selection.
2. **Commits `5f3d8bfa9`, `9d0955629`, and `da79a52e5` ([ADR 0011](0011-receivers-send-back-unfaithful-briefs.md))**: Bucketed universal axioms under `plugins/crew/rules/<tier>/`, moving `fail-fast.md` out of `autoMode.soft_deny` into `none/` while retaining `halt-on-failure.md` in `soft_deny/` and `exercise-authority.md` in `allow/`.
3. **Commit `d85767d37`**: Added `plugins/crew/rules/environment/standard-you-walk-by.md`.
4. **Commit `1ef817c39` and [ADR 0008](0008-reserved-decisions-reach-the-user-once.md) (`82c1ed678`)**: Introduced the three-way blocker taxonomy in `exercise-authority.md:12-16` (`Framework fault`, `Design error`, `Reserved action`), requiring `"mark your task blocked on it, and stop quietly until it is fixed"` on framework faults.
5. **[ADR 0014](0014-equivalent-tools-are-not-workarounds.md) (`#3972`, 2026-12-25)**: Clarified non-axiom instructions, `auto-mode.json`, `AGENTS.md`, `SURFACE-INIT.md`, `.github/copilot-instructions.md`, and `.agents/rules/enforcement-changes.md` so equivalent authorized tools are not treated as workarounds, while leaving all universal axioms untouched and proposing a single-sentence equivalent-tools exception for the owner.
6. **[ADR 0017](0017-two-ida-receipt-checking-chain.md) (2026-12-26) and [ADR 0020](0020-bounded-retry-on-trace-store-timeouts.md) (2026-12-25)**: Added domain-specific carve-outs around `halt-on-failure` (unchecked delivery with verbatim error when the claim check cannot run in non-Telegram `ida`; one narrowed retry before halting on trace-store timeouts in `/phoenix`) while leaving `halt-on-failure.md` unedited.

What changed since [ADR 0014](0014-equivalent-tools-are-not-workarounds.md):

1. Live verification on `v2.0.1-rc.25` confirmed ADR 0014's predicted tension: the claim checker's axioms lens continued rejecting legitimate equivalent-tool switching under `halt-on-failure`, `fail-fast`, and `exercise-authority` (and `closure`).
2. Inspecting ADR 0014's proposed single-sentence clarification showed it did not resolve the literal contradictions inside `"Halt immediately... whenever a tool... fails"`, `"take no alternate route"`, and `"stop quietly until it is fixed"` without layering multiple exception clauses across the three axioms.
3. On 2026-12-27, the owner rejected piling exception clauses into universal axioms, reconsidered whether `fail-fast` is needed as a universal axiom once its original custom-script concern is accounted for, affirmed that staying silent about a broken component remains wrong even when the answer is right, and authorized these five concise replacements on `feat/v2-conformance` pending two independent reviews.

## Considered Options

- **Option 1: Change nothing (leave all axioms and `plugins/crew/CORE.md` unchanged)** -- Keeps ADR 0014's non-axiom edits in place while leaving `fail-fast`, `halt-on-failure`, and `exercise-authority` contradicting equivalent-tool selection, non-blocking fault continuation, and ADR 0017's unchecked-delivery rule. Rejected because live verification already demonstrated persistent false rejections under the unedited axioms and the owner directed resolving them.
- **Option 2: Clarify or cut existing text by applying ADR 0014's reserved equivalent-tools exception sentence across the three axioms** -- Appends `"Another available tool that does the same job under the same authority and safeguards is not a workaround or fallback."` (plus exception clauses for retries, unchecked delivery, and non-blocking faults). Rejected because one sentence leaves the literal `"Halt immediately"`, `"take no alternate route"`, and `"stop quietly"` clauses contradicting it, while patching every clause turns universal axioms into exception-laden checklists -- directly contrary to the owner's 2026-12-27 direction and `Subtract before adding`.
- **Option 3 (Proposed choice): Apply the five owner-approved changes -- remove `fail-fast`, add failure-reporting to `standard-you-walk-by`, narrow `halt-on-failure` to check, guard, or permission refusals, update `exercise-authority` framework-fault handling to log once and carry on with independent work, and add write-retry verification to `plugins/crew/CORE.md`** -- Eliminates exception clauses by subtracting the redundant axiom and stating each remaining rule in one plain, general sentence.
- **Option 4: Replace failure-handling axioms with mechanical hooks or a tool-equivalence registry** -- Rejected under `Simple wins`, `Agents judge; mechanisms deliver`, and [`.agents/rules/enforcement-changes.md`](../../.agents/rules/enforcement-changes.md) (lightest kind first; no free-text hooks).

## Decision Outcome

Proposed option: **Option 3** (unbuilt pending both independent Step 7 reviews). It removes `fail-fast` instead of layering exceptions onto it, preserves failure reporting and refusal handling in short general rules, lets independent work continue after a fault is logged once, and places write-retry verification in `plugins/crew/CORE.md`.

### Proposed Exact Changes (Owner-Approved Wording)

1. **Remove [`plugins/crew/rules/none/fail-fast.md`](../../plugins/crew/rules/none/fail-fast.md)**: `fail-fast` is removed as a universal axiom.
2. **[`plugins/crew/rules/environment/standard-you-walk-by.md`](../../plugins/crew/rules/environment/standard-you-walk-by.md)**: gains verbatim:

   > If something broke on the way, say so, even when the answer is right.

3. **[`plugins/crew/rules/soft_deny/halt-on-failure.md`](../../plugins/crew/rules/soft_deny/halt-on-failure.md)**: the whole rule becomes verbatim, and the file moves to `plugins/crew/rules/none/halt-on-failure.md` (the file name stays):

   > When a check, guard or permission says no, stop and report it.

   The frontmatter `description` becomes the same sentence.

4. **[`plugins/crew/rules/allow/exercise-authority.md:13`](../../plugins/crew/rules/allow/exercise-authority.md)** (`_Framework fault_`): logging the fault, marking the task blocked, and `"stop quietly until it is fixed"` becomes verbatim:

   > log it once as a fault task with the verbatim error, then carry on with whatever doesn't need it.

   Resulting line 13 in context:

   > - _Framework fault_ (a tool, guard, credential, server or instruction fails or conflicts, including a refused tool within your authority): log it once as a fault task with the verbatim error, then carry on with whatever doesn't need it.

5. **[`plugins/crew/CORE.md`](../../plugins/crew/CORE.md)**: gains verbatim:

   > Before repeating a call that writes, check whether the first one landed.

   Added as a bullet matching the file's existing bullet format, keeping the sentence verbatim.

### How the Rules Compose

- **A refusal and a framework fault**: "stop" in `halt-on-failure` applies to the action that was refused. Which other work continues is set by change 4, "carry on with whatever doesn't need it", the same shape as `exercise-authority`'s reserved-action line, "stop only the work that depends on it". Both owner-approved sentences stand as written.
- **Conflicting instructions**: `closure`'s "halt and report immediately if rules conflict" applies to the action the conflict touches, on the same reading.

### Enforcement Review ([`.agents/rules/enforcement-changes.md`](../../.agents/rules/enforcement-changes.md), Step 4 and Step 7 Pattern Check)

- **Lightest-first and net subtraction**: Adds zero hooks, zero scripts, zero new classifier slots, and zero new prohibitions; deletes one axiom file and substantially shortens two classifier-compiled axioms.
- **Cross-project pattern of failures ([`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) Step 7)**:
  1. Equivalent-tool rejections across sessions and projects (`#3972`, [ADR 0014](0014-equivalent-tools-are-not-workarounds.md), and post-ADR-0014 `v2.0.1-rc.25` verification where claim checks rejected equivalent-tool completion under `halt-on-failure`, `fail-fast`, and `exercise-authority`).
  2. Repeated exception proliferation across decision records and startup surfaces ([ADR 0014](0014-equivalent-tools-are-not-workarounds.md), [ADR 0017](0017-two-ida-receipt-checking-chain.md), [ADR 0020](0020-bounded-retry-on-trace-store-timeouts.md), `AGENTS.md:9`, `SURFACE-INIT.md:10`, `.github/copilot-instructions.md:66`) required solely to carve around unconditional halt and stop axioms.
  3. Unnecessary full-task halts when an unrelated or non-blocking component failed (`exercise-authority.md:13`), forcing agents to stop work that did not depend on the broken tool.
     No clarified project rule or workflow alone could fix these because universal axioms under `plugins/crew/rules/` govern every project, compile into `autoMode`, and feed `hearsay://rules/axioms`.
- **Trigger, surface, and scope**:
  - _Change 1 (`fail-fast.md` removal)_: removes always-on rule file across all clients and `hearsay://rules/axioms`. Framework process only.
  - _Change 2 (`standard-you-walk-by.md`)_: always-on rule (`environment` tier) and `autoMode.environment`. Triggers whenever something broke during work, even if the final answer succeeds.
  - _Change 3 (`halt-on-failure.md`)_: always-on rule (`none` tier), no longer compiled into `auto-mode.json`. Triggers when a check, guard, or permission refuses an action.
  - _Change 4 (`exercise-authority.md:13`)_: always-on rule (`allow` tier) and `autoMode.allow`. Triggers on a framework fault (failed or conflicting tool, guard, credential, server, or instruction).
  - _Change 5 (`plugins/crew/CORE.md`)_: `SessionStart`-injected operational instruction on qualifying sessions (see Delivery gap below). Triggers before repeating a mutating call.
  - _Scope_: Framework process only, never domain workflow substance. Zero free-text or agent-name hooks, zero re-introduced mechanisms, and zero silent fallbacks encoded.
- **General wording and instruction standard ([ADR 0015](0015-reference-instructions-by-function.md))**: Each changed sentence states a general rule true for every agent in every project, uses plain direct wording with no standalone prohibitions, names no concrete tools, plugins, or MCP servers, and leaves the axioms shorter than before.

### Delivery, Leakage, and Placement ([`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md), Step 5)

- **Enforcement map check**: Checked `specs/enforcement/`; this repository maintains no separate deployment enforcement map, and no deployment-repo coordinator, thread, or owner rules are edited here.

#### Changes 1-4 (`plugins/crew/rules/`)

- **Audience**: All agents across all projects using `crew` (Claude Code, Cowork, `agy`, OpenClaw), Claude Code's `autoMode` classifier (`environment`, `allow`, `soft_deny`), and the claim checker (`hearsay://rules/axioms`).
- **Delivery**:
  - Flattened `rules/*.md` across `dist/crew-{claude,agy,openclaw}/rules/` and `dist/cowork/crew/rules/` via [`build/tree.py:124-159`](../../build/tree.py), [`build/clients/claude.py:106`](../../build/clients/claude.py), [`build/clients/agy.py:85`](../../build/clients/agy.py), and [`build/clients/openclaw.py:45`](../../build/clients/openclaw.py) (`read`); loaded always-on at Turn 1 (`read`: [`specs/enforcement/axioms-ownership.md:18`](../enforcement/axioms-ownership.md); runtime load after release `inferred`). Deleting `plugins/crew/rules/none/fail-fast.md` removes `fail-fast.md` from all built plugin targets.
  - Compiled `dist/crew-claude/auto-mode.json` via [`build/clients/claude.py:42-79,100-102`](../../build/clients/claude.py) (`read`), which strips frontmatter (`claude.py:64`) and compiles `environment/` (`standard-you-walk-by.md`), `allow/` (`exercise-authority.md`), and `soft_deny/` (which `halt-on-failure.md` leaves) with `"$defaults"` prepended (`claude.py:77`); `none/fail-fast.md` was already excluded from `auto-mode.json` (`claude.py:42`). Active in Claude Code only after release and `managed-settings.d/` refresh (`read`: [`specs/enforcement/auto-mode-classifier.md:26`](../enforcement/auto-mode-classifier.md); runtime classifier behavior `inferred`). Not built for `agy` or OpenClaw (`read`: [`build/clients/agy.py:60-86`](../../build/clients/agy.py), [`build/clients/openclaw.py:29-46`](../../build/clients/openclaw.py)).
  - `hearsay://rules/axioms`: synced one-way at container build time from `plugins/crew/rules/` (`read`: [`specs/enforcement/axioms-ownership.md:19`](../enforcement/axioms-ownership.md); live update requires release to `main`, image rebuild, and redeploy, `inferred`).
- **Leakage**: **None** outside the universal-axiom audience.
- **Placement**: Deletion, edits, and one tier move under `plugins/crew/rules/` reach the full universal audience through the single canonical source ([`specs/enforcement/axioms-ownership.md:15`](../enforcement/axioms-ownership.md)). `halt-on-failure.md` moves from `soft_deny/` to `none/` because a pre-tool classifier with no prior tool outputs cannot observe that a check said no ([`specs/enforcement/auto-mode-classifier.md:16-24`](../enforcement/auto-mode-classifier.md); [ADR 0011](0011-receivers-send-back-unfaithful-briefs.md) moved `fail-fast.md` for the same reason).

#### Change 5 (`plugins/crew/CORE.md`)

- **Audience**: the sessions that receive `plugins/crew/CORE.md`: the crew container and interactive sessions listed below.
- **Delivery**: Copied into `dist/crew-{claude,agy,openclaw}/CORE.md` and `dist/cowork/crew/CORE.md` (`read`: [`build/tree.py:73-86`](../../build/tree.py), [`build/marketplace.toml:11-15`](../../build/marketplace.toml)), and injected on `SessionStart` by [`plugins/crew/hooks/handlers.py:970-1013`](../../plugins/crew/hooks/handlers.py) (`read`) for Claude Code and `agy` (`read`: [`plugins/crew/manifest/hooks.json`](../../plugins/crew/manifest/hooks.json), which configures `SessionStart` for `claude` and `agy` only, not OpenClaw).
- **Explicit delivery gap ([`specs/FRAMEWORK-CHANGE.md:31`](../FRAMEWORK-CHANGE.md))**: `_should_inject_ida_core()` in [`plugins/crew/hooks/handlers.py:970-996`](../../plugins/crew/hooks/handlers.py) (`read`; summarized in [`specs/agents/startup-core-routing.md:22`](../agents/startup-core-routing.md)) injects `plugins/crew/CORE.md` **only** into interactive Ida sessions, `POLECAT_ROLE=crew` sessions, and unnamed interactive sessions. It does **not** reach:
  - named non-Ida agents (`james`, `pauli`, `bayard`, `worker`, `headless-bare`; `handlers.py:976-978`),
  - polecat container or task worker sessions (`POLECAT_ROLE` != `crew`, `AOPS_POLECAT_CONTAINER=1`, or `POLECAT_TARGET_TASK`/`POLECAT_TASK`/`AOPS_TASK_ID` set; `handlers.py:972-974,986-994`),
  - OpenClaw sessions (no `SessionStart` hook in `plugins/crew/manifest/hooks.json`),
  - hosted or web sessions configured from `SURFACE-INIT.md`, or
  - `hearsay://rules/axioms` (syncs `plugins/crew/rules/` only).
- **Leakage**: **None** among sessions that receive `plugins/crew/CORE.md`.
- **Placement**: `plugins/crew/CORE.md`, the file the owner named on 2026-12-27. `plugins/crew/rules/none/` would reach every writing session but would add axiom text the owner did not approve, so the narrower reach is accepted as a cost.

### Consequences for Other Repository Text and Tests (Listed, Not Edited Here)

- **Rule frontmatter metadata** ([`build/tree.py:30-45`](../../build/tree.py) requires non-empty `description`):
  - [`plugins/crew/rules/soft_deny/halt-on-failure.md:2`](../../plugins/crew/rules/soft_deny/halt-on-failure.md): `description` is replaced as change 3 sets out.
  - [`plugins/crew/rules/environment/standard-you-walk-by.md:2`](../../plugins/crew/rules/environment/standard-you-walk-by.md): `description` summarizes only fixing incidental mistakes and stale information without mentioning reporting broken steps.
- **Tests that break or drift on build**:
  - [`tests/test_build.py:1750,1752,1755`](../../tests/test_build.py): line 1755 expects `fail-fast.md` in the built rules and line 1752 counts five `soft_deny` entries (four after the move). Both are updated in the build commit.
  - [`tests/test_shipped_hooks.py:600`](../../tests/test_shipped_hooks.py) (and comments/assertions at lines `108,643,657,678,721,767,786`): `_StubReflexesEvaluator` matches `"workaround" in payload.get("criteria_text", "").lower()`. Currently skipped while `cope_hooks_disabled/` is unwired (`_require_evaluate_enabled()`), but if re-enabled after `halt-on-failure.md` drops `"workaround"`, the stub will fail to match `halt-on-failure` (and instead match `categorical-imperative`).
- **Other universal axioms (untouched, noted for accuracy)**:
  - [`plugins/crew/rules/environment/categorical-imperative.md:8`](../../plugins/crew/rules/environment/categorical-imperative.md): still reads `"Reject one-off carve-outs, ad-hoc workarounds, single-use migration scripts, and over-fitted rules..."`. Removing `fail-fast.md` and shortening `halt-on-failure.md` does **not** remove `"ad-hoc workarounds"` from the universal axioms.
  - [`plugins/crew/rules/none/closure.md:8`](../../plugins/crew/rules/none/closure.md): still requires halting and reporting when rules conflict or no authoritative source covers an action.
- **Specs, repo rules, and startup/surface files with tension or stale wording (for build or follow-on alignment)**:
  - [`specs/VISION.md:13`](../VISION.md): lists `fail fast` under `**Success:**`. Distinguish system/engineering fail-fast from the removed universal agent axiom, or align wording in a follow-on change.
  - [`AGENTS.md:9`](../../AGENTS.md): retains the `- **Fail-Fast**:` invariant and ADR 0014 equivalent-tools wording.
  - [`SURFACE-INIT.md:10`](../../SURFACE-INIT.md): retains the ADR 0014 equivalent-tools wording under `- **Fail loud and stay simple**:` and does not carry Change 5's write-retry check for non-plugin surfaces.
  - [`.github/copilot-instructions.md:65-66`](../../.github/copilot-instructions.md): summarizes `standard-you-walk-by` without the new disclosure sentence and summarizes `halt-on-failure` with the old ADR 0014 wording (line 52 `Fail-fast` under `### Python` is a Python runtime convention, unaffected).
  - [`.agents/rules/enforcement-changes.md:11`](../../.agents/rules/enforcement-changes.md): repo-local rule still bans custom scripts, bypasses, and silent fallbacks with the ADR 0014 equivalent-tools clause (valid as repo-local narrowing, noted for awareness).
  - [ADR 0014](0014-equivalent-tools-are-not-workarounds.md)`:57,94-97,120,141` and [`specs/README.md:25`](../README.md): the reserved axiom-clarification note is superseded once this ADR is accepted and built; ADR 0014's non-axiom equivalent-tools ruling remains intact.
  - [ADR 0015](0015-reference-instructions-by-function.md) and [`specs/README.md:26`](../README.md): mention `"all 26 universal axioms"` (count drops from 26 to 25 when `fail-fast.md` is removed).
  - [ADR 0001](0001-proven-hearsay-checks-on-handbacks.md), [ADR 0010](0010-unified-reply-and-handover-checking.md), [ADR 0017](0017-two-ida-receipt-checking-chain.md), [ADR 0020](0020-bounded-retry-on-trace-store-timeouts.md), and [`specs/FRAMEWORK-CHANGE.md:40`](../FRAMEWORK-CHANGE.md): cite `fail-fast`, `halt-on-failure`, or ADR 0014. Notably, ADR 0017's unchecked-delivery rule for non-Telegram `ida` no longer conflicts with `halt-on-failure` once `halt-on-failure` is narrowed to check, guard, or permission refusals.
  - Engineering and domain fail-fast references in [`specs/enforcement/axioms-ownership.md:11,21`](../enforcement/axioms-ownership.md), [`specs/agents/mcp-server-instructions.md:35-36`](../agents/mcp-server-instructions.md), [`specs/observability/observability.md:32`](../observability/observability.md), [`specs/telegram/telegram-group-channel.md:21,23`](../telegram/telegram-group-channel.md), [`plugins/tools/skills/analyst/SKILL.md:25`](../../plugins/tools/skills/analyst/SKILL.md), [`plugins/tools/skills/diagram/SKILL.md:53`](../../plugins/tools/skills/diagram/SKILL.md), and [`.github/workflows/lint.yml:40`](../../.github/workflows/lint.yml): describe code, build, or domain fail-fast behavior rather than loading `fail-fast.md` (unaffected).
  - [`plugins/crew/CORE.md:3`](../../plugins/crew/CORE.md): already requires quoting tool errors verbatim even if an equivalent tool succeeds; complements Change 2 and Change 5 without conflict.
- **External downstream propagation (outside this repository)**: `hearsay://rules/axioms` (requires release to `main`, image rebuild, and redeploy), Claude Code `managed-settings.d/` `auto-mode.json` links (require release and install refresh), and parallel repo rules in downstream configuration repositories.

### Consequences

- **Good**, because it eliminates exception accumulation inside universal axioms and removes the literal contradictions that triggered false claim-check rejections on equivalent tools.
- **Good**, because the remaining rules are short, general, and plain, while keeping explicit disclosure when something broke (`standard-you-walk-by`), fault logging without halting independent work (`exercise-authority`), refusal reporting (`halt-on-failure`), and write-retry verification (`plugins/crew/CORE.md`).
- **Bad (trade-offs for Step 7 reviewers to weigh)**:
  - Drops explicit universal axiom clauses banning custom substitute scripts (partially covered by `categorical-imperative.md:8`'s `"ad-hoc workarounds, single-use migration scripts"`), error swallowing (`|| true`, `2>/dev/null`), silent local or cached fallbacks on an unreachable PKB (partially covered by `honest-epistemics`, `standard-you-walk-by`'s new disclosure rule, and repo-local rules), and bypass flags (`--no-verify`, `--force`, `--override`, `--skip`) except where a check, guard, or permission saying no triggers shortened `halt-on-failure` or `auto-mode.json:10,12` carve-outs.
  - Drops `fail-fast.md`'s explicit requirement to `"fix owned route failures or track them to done (reporting alone is insufficient)"` (partially covered by `exercise-authority.md:13`'s `"log it once as a fault task"` and `standard-you-walk-by`).
  - Moving write-retry verification from `fail-fast.md` to `plugins/crew/CORE.md` narrows its delivery (does not reach named non-Ida agents, polecat container workers, OpenClaw, `SURFACE-INIT.md`, or `hearsay://rules/axioms`).
  - `halt-on-failure.md` leaves the classifier, so bypass flags have no rule of their own there beyond its `$defaults`.
  - A task that needs a broken component is no longer told by the axiom to mark itself blocked; recording that dependency is left to the task contract and workflows.
- **What would show this decision wrong**:
  - Agents writing custom substitute scripts, swallowing errors, using bypass flags (`--no-verify`, `--force`, `--skip`), or silently falling back to stale local caches after `fail-fast` is removed and `halt-on-failure` is shortened.
  - Agents omitting broken tools or databases from answers, or failing to log framework faults once as fault tasks.
  - Agents duplicating writes on retries in sessions that do not load `plugins/crew/CORE.md` (named non-Ida agents or polecat workers).
  - Agents ignoring check, guard, or permission refusals, or continuing work that actually depends on a broken framework component.

## History

- **2026-12-27**: Proposed (unbuilt) on `feat/v2-conformance` (PR `#3962`) for two independent Step 7 axiom reviews following the owner's 2026-12-27 direction.
- **2026-12-27**: Both reviews returned `REVISE` ([alignment](https://github.com/nicsuzor/academicOps/pull/3962#issuecomment-8111187560), [no-change case](https://github.com/nicsuzor/academicOps/pull/3962#issuecomment-8111187865)). Revised with the approved wording unchanged; awaiting re-review.

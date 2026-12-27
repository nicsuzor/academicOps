---
status: accepted
date: 2026-12-27
decision-makers: framework maintainers
---

# Remove the Fail-Fast Axiom and Simplify Failure-Handling Rules

## Context and Problem Statement

Universal failure-handling axioms written as unconditional halt-on-any-failure and zero-workaround mandates collided with legitimate equivalent-tool selection ([ADR 0014](0014-equivalent-tools-are-not-workarounds.md)), non-blocking fault continuation, bounded trace-store retries ([ADR 0020](0020-bounded-retry-on-trace-store-timeouts.md)), and warning-marked delivery during claim-checker outages ([ADR 0017](0017-two-ida-receipt-checking-chain.md)). In live `v2.0.1-rc.25` verification, the claim checker's axioms lens continued rejecting valid equivalent-tool switching under `halt-on-failure`, `fail-fast`, and `exercise-authority`, and layering exception sentences across those three axioms left literal contradictions (`"Halt immediately... whenever a tool... fails"`, `"take no alternate route"`, `"stop quietly until it is fixed"`).

On 2026-12-27, the owner rejected accumulating exception clauses inside universal axioms, revisited why `fail-fast` was originally introduced (stopping custom scripts around MCP servers when testing whether tools worked), affirmed that staying silent about a broken component remains wrong even when the final answer is right, and authorized removing `fail-fast` and applying five concise, exception-free changes under `plugins/crew/rules/` after two independent Step 7 axiom reviews. Across two pre-build review rounds, the owner approved updated wording for Changes 3, 4, and 5 -- scoping `halt-on-failure` to `"stop that action and report it"`, restoring `"mark whatever needs it as blocked"` in `exercise-authority`, and placing write-retry checking in its own one-line universal rule file (`plugins/crew/rules/none/check-before-retrying-writes.md`) rather than `plugins/crew/CORE.md` so it reaches every customization-inheriting agent -- and accepted that moving and shortening `halt-on-failure.md` takes it out of `autoMode.soft_deny` and stops naming `--no-verify`.

How should `academicOps` simplify its universal failure-handling axioms so rules remain short, general, and free of exception clauses while preserving failure disclosure, respect for check/guard/permission refusals, fault logging with dependent-work blocking, and universal write-retry safety?

### Goal, Principles, Classification, and Step 7 Basis

- **Goal**: Replace broad, exception-prone failure-handling axiom prose with five owner-approved universal-rule changes under `plugins/crew/rules/` (`-124` net body words; total universal-rule file count unchanged at 26; `plugins/crew/CORE.md` and every other universal axiom untouched), superseding [ADR 0014](0014-equivalent-tools-are-not-workarounds.md)'s reserved axiom-clarification proposal and the 2026-12-26 equivalent-tools exception proposal.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Govern process, not substance`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, `Know before changing`, `Nothing certifies itself`, `Core is small; the rest is replaceable`, and `Current state only`.
- **Classification**: **`axiom`** (`specs/FRAMEWORK-CHANGE.md` step 2 and step 7) -- removes one universal axiom, adds one one-line universal axiom in its place, and rewords three universal axioms under `plugins/crew/rules/`. Cleared by explicit owner authorization and two independent Step 7 reviewers (`PASS` from both the alignment reviewer and the leave-axioms-unchanged advocate on `5d77eaafd`) addressing a cross-project class of claim-check rejections, exception proliferation across ADRs `0014`/`0017`/`0020`, and unnecessary full-task halts on non-blocking faults that no project rule or workflow alone could override (`hearsay://rules/axioms` and `autoMode`).

## Considered Options

- **Option 1: Change nothing** -- Leaves `fail-fast`, `halt-on-failure`, and `exercise-authority` contradicting equivalent-tool selection, non-blocking fault continuation, and [ADR 0017](0017-two-ida-receipt-checking-chain.md)'s unchecked-outage delivery across `rules/*.md`, `auto-mode.json`, and `hearsay://rules/axioms`.
- **Option 2: Add [ADR 0014](0014-equivalent-tools-are-not-workarounds.md)'s exception sentence to existing axioms, or place Change 5 in `plugins/crew/CORE.md`** -- Layering carve-outs onto unconditional halt clauses turns axioms into exception-laden checklists contrary to the owner's 2026-12-27 direction; placing Change 5 in `CORE.md` (`946cd36ed`, `842709312`) misses named write-performing agents (`james`, `pauli`, `bayard`, `worker`), polecat task containers, OpenClaw, and `hearsay://rules/axioms` (`_should_inject_ida_core` in `plugins/crew/hooks/handlers.py`).
- **Option 3: Apply the five owner-approved universal-rule changes under `plugins/crew/rules/`, leaving `plugins/crew/CORE.md` and all other axioms untouched (chosen)** -- Removes `fail-fast.md`, adds broken-step disclosure to `standard-you-walk-by.md`, moves and shortens `halt-on-failure.md` in `rules/none/`, updates `exercise-authority.md`'s framework-fault clause, and adds standalone `rules/none/check-before-retrying-writes.md`.
- **Option 4: Replace failure-handling axioms with mechanical hooks or a tool-equivalence registry** -- Rejected under `Simple wins`, `Agents judge; mechanisms deliver`, and `.agents/rules/enforcement-changes.md`.

## Decision Outcome

Chosen option: **Option 3**.

### Exact Owner-Approved Changes (`plugins/crew/rules/`)

1. **Removed `plugins/crew/rules/none/fail-fast.md`**: `fail-fast` is removed as a universal axiom.
2. **[`plugins/crew/rules/environment/standard-you-walk-by.md`](../../plugins/crew/rules/environment/standard-you-walk-by.md)**: gained verbatim at the end of its body (frontmatter `description` left unchanged):

   > If something broke on the way, say so, even when the answer is right.

3. **[`plugins/crew/rules/none/halt-on-failure.md`](../../plugins/crew/rules/none/halt-on-failure.md)** (moved from `plugins/crew/rules/soft_deny/halt-on-failure.md`, keeping the filename and leaving `autoMode.soft_deny`): both frontmatter `description` and body read verbatim:

   > When a check, guard or permission says no, stop that action and report it.

4. **[`plugins/crew/rules/allow/exercise-authority.md`](../../plugins/crew/rules/allow/exercise-authority.md)** (`_Framework fault_`): replaced `"log it once as a fault task with the verbatim error, mark your task blocked on it, and stop quietly until it is fixed."` verbatim with:

   > log it once as a fault task with the verbatim error, mark whatever needs it as blocked, then carry on with the rest.

5. **Added [`plugins/crew/rules/none/check-before-retrying-writes.md`](../../plugins/crew/rules/none/check-before-retrying-writes.md)** (`trigger: always_on`, heading `## Check Before Retrying Writes`, `plugins/crew/CORE.md` untouched): both frontmatter `description` and body read verbatim:

   > Before repeating a call that writes, check whether the first one landed.

### Rule Composition and Other Repository Text

- **Refusal vs. framework fault**: Change 3 (`"stop that action and report it"`) and Change 4 (`"log it once as a fault task with the verbatim error, mark whatever needs it as blocked, then carry on with the rest"`) compose directly in the shipped rule text without relying on an undelivered ADR gloss, and reconcile [ADR 0017](0017-two-ida-receipt-checking-chain.md)'s unchecked delivery when the claim checker cannot run.
- **Untouched universal axioms**: `plugins/crew/rules/none/closure.md` (`"halt and report immediately if rules conflict or no authoritative source covers an action"`) and `plugins/crew/rules/environment/categorical-imperative.md` (`"Reject one-off carve-outs, ad-hoc workarounds, single-use migration scripts..."`) remain untouched and un-reinterpreted; a residual literal tension remains between `closure.md` and `exercise-authority.md`'s retained `"(a tool, guard, credential, server or instruction fails or conflicts...)"` parenthetical when instructions conflict, reserved to future owner revision.
- **Follow-on surface alignment (outside this axiom build)**: `tests/test_build.py` and `specs/README.md` are aligned on `dev` (`89602c570`). Follow-on non-axiom alignment remains open for `AGENTS.md` (`Fail-Fast` bullet), `SURFACE-INIT.md` (`Fail loud` bullet and missing write-retry rule for non-plugin pasted sessions), `.github/copilot-instructions.md` (`standard-you-walk-by` and `halt-on-failure` summaries), `specs/VISION.md` (`fail fast` under `Success`), and skipped `tests/test_shipped_hooks.py` (`"workaround"` stub text).

### Delivery, Leakage, and Placement

- **Audience**: All customization-inheriting agents loading `crew` across Claude Code, Cowork, `agy`, and OpenClaw (`headless-bare` sets `inheritCustomizations: false`), Claude Code's `autoMode` classifier (`environment` for Change 2, `allow` for Change 4; `autoMode.soft_deny` drops from `5` to `4` entries including `"$defaults"` as Change 3 moves to `none/`), and `hearsay://rules/axioms`.
- **Delivery**: Flattened `rules/*.md` across `dist/crew-{claude,agy,openclaw}/rules/` and `dist/cowork/crew/rules/` via `build/tree.py` (`flatten_rules`, validating `description` and `trigger: always_on`) and `build/clients/{claude,agy,openclaw}.py` (`read`; verified in `tests/test_build.py` and `make build`; post-release runtime load `inferred`), with `fail-fast.md` absent from all `dist/` targets (`observed`); `dist/crew-claude/auto-mode.json` compiled by `build/clients/claude.py` excluding `none/` rules (`observed` in build output; active after release and `managed-settings.d/` refresh, `inferred`); `hearsay://rules/axioms` synced one-way from `plugins/crew/rules/` on container image rebuild and redeploy (`read`: `specs/enforcement/axioms-ownership.md`; live refresh `inferred`).
- **Leakage**: None outside the universal-axiom audience; `check-before-retrying-writes.md` is a 12-word conditional inert on non-writing turns.
- **Placement**: `plugins/crew/rules/` is the sole canonical home reaching every customization-inheriting agent and `hearsay://rules/axioms` (`CORE.md` omits named non-Ida agents, polecat task workers, and OpenClaw); `halt-on-failure.md` and `check-before-retrying-writes.md` sit in `none/` because Claude Code's stripped pre-tool classifier sees no prior tool outputs (`specs/enforcement/auto-mode-classifier.md`).

### Consequences

- Good, because universal failure rules stay short (`-124` net words), general, and free of exception clauses, eliminating false claim-check rejections on equivalent tools while keeping broken-step disclosure, action-scoped refusal stops, fault logging with dependent-work blocking, and universal write-retry checks.
- Bad, because explicit universal-axiom clauses naming custom substitute scripts (partially covered by `categorical-imperative`), error-swallowing (`|| true`, `2>/dev/null`), silent local/cached PKB fallbacks (partially covered by `honest-epistemics`, `standard-you-walk-by`, and repo rules), `"fix owned route failures or track them to done"`, and `--no-verify` inside `autoMode.soft_deny` (shown to and accepted by the owner; still noted in `auto-mode.json` allow carve-outs) are removed, residual `closure.md` vs. `exercise-authority.md` conflict wording remains until owner revision, and non-plugin `SURFACE-INIT.md` surfaces await follow-on sync.
- **What would show this decision wrong**: Agents writing custom substitute scripts, swallowing check errors, passing bypass flags (`--no-verify`, `--force`, `--skip`), silently falling back to stale local caches, omitting broken tools from answers, duplicating writes on retries, ignoring check/guard/permission refusals, or hitting `hearsay` conflict rejections between `exercise-authority.md` and `closure.md`.

## History

- **2026-12-27 (proposals & reviews)**: Proposed (`946cd36ed`, revised at `842709312` to move `halt-on-failure.md` to `none/`) after the owner directed removing `fail-fast` rather than adding exceptions; after Step 7 reviews flagged `CORE.md`'s delivery gap for write-performing agents and literal tension between unqualified `halt-on-failure`, unblocked `exercise-authority`, and `closure.md`, revised to the owner's newly approved wording for Changes 3, 4, and 5 (`5d77eaafd`), passing both independent Step 7 reviews (`#issuecomment-8113073020`, `#issuecomment-8113073490`).
- **2026-12-27 (built & merged)**: Applied Changes 1--5 under `plugins/crew/rules/` with `tests/test_build.py` and `specs/README.md` updated (`fd6a1ec58`), and merged to `dev` in PR `#3962` (`89602c570`).

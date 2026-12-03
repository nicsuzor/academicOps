---
status: "proposed"
date: 2026-12-03
decision-makers: ["user"]
---

# Dispatcher Chooses the Polecat Model and Halts on Launch Error

## Context and Problem Statement

The dispatch skill told the dispatcher to pass "the deployment's required `environment` settings" without naming `AGY_MODEL` or where the model comes from, so `agy` polecat launches without a model failed with `"there is no default model"`. When that launch error occurred in live sessions, the dispatcher retried with an abstract tier name (`pro`) instead of halting and reporting verbatim, which caused the container to exit 1 because `agy` requires a concrete model ID. Who chooses a polecat's model, where does it come from, and how must the dispatcher behave on a launch error?

## Considered Options

- **Change nothing**: keep "the deployment's required `environment` settings" and existing parenthetical failure note.
- **Caller names the model in its brief**: split model selection between callers and the dispatcher.
- **Clarify existing text only**: tell the dispatcher to read `Polecat dispatch policy` for `AGY_MODEL`, and explicitly forbid retrying or substituting a fallback on launch error.

## Decision Outcome

Chosen option: **Clarify existing text only** (class: `instruction`). Callers are not trusted to choose where work goes and must carry no instructions duplicating the dispatcher's (user, 2026-12-01).

- **Model selection**: Callers supply no model, and the dispatcher ignores one if they do. The dispatcher picks the concrete model for the task's complexity and importance from the PKB note whose title begins `Polecat dispatch policy`, and passes it as `AGY_MODEL` in the launch tool's `environment` argument (the variables the worker container starts with, not the dispatcher's own session environment). If the policy gives none, it halts and reports.
- **No retry on launch error**: On any immediate launch error from `polecat_run_container`, the dispatcher halts immediately without retrying or substituting a fallback model, and reports the task ID and error verbatim.

### Delivery and Leakage

- **Audience**: Sessions with the `sara` plugin installed that invoke `sara:dispatch`.
- **Delivery**: `plugins/sara/skills/dispatch/SKILL.md` is built into the `sara` plugin (`make build`) and loaded just-in-time when `dispatch` is invoked (read in repo source). `specs/agents/sara.md` documents the contract; `sara` is excluded from polecat containers.
- **Leakage**: None. JIT skill loading reaches only sessions running `dispatch`, not polecat workers or non-dispatching sessions.
- **Placement**: `plugins/sara/skills/dispatch/SKILL.md` (with `specs/agents/sara.md` for the spec) reaches the whole dispatcher audience with zero leakage; `crew:CORE.md` would leak to all crew/polecats, and `sara.md` would inject skill mechanics at session start.

### Consequences

- Good, because one agent owns model selection, concrete models stay in deployment PKB config rather than this public repo, and launch failures surface immediately instead of masking into invalid-model container crashes.
- Bad, because the dispatcher needs read access to the deployment's PKB dispatch policy.

## History

- 2026-12-01: Proposed as ADR-0005 on PR #3787 (`fix/sara-dispatch-env-lookup`) for `AGY_MODEL` lookup and in-session tiering.
- 2026-12-03: Rebased onto `dev` as ADR-0025; extended with explicit no-retry-on-launch-error clarification after observed dispatch traces showed a quiet retry with an abstract tier name following `"no default model"`.

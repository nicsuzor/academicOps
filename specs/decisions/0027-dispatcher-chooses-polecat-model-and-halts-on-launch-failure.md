# Dispatcher Chooses the Polecat Model and Halts on Launch Failure

## Context and Problem Statement

The `sara` dispatch skill (`plugins/sara/skills/dispatch/SKILL.md`) previously instructed the dispatcher to pass "the deployment's required `environment` settings" without naming `AGY_MODEL`, stating where the model policy lives, or defining `environment` as the worker container's startup environment. Because the external polecat launcher (`polecat-mcp`) supplies no default model, `agy` launches fail when no `AGY_MODEL` is passed. In addition, although `halt-on-failure` and `plugins/sara/skills/dispatch/SKILL.md` already required halting and reporting the task ID and error verbatim on launch failure, that requirement sat in parentheses in the skill and `plugins/sara/agents/sara.md` asked only for "launched or failed, and the settings you chose" without naming the verbatim error.

This change updates what the `sara` agent and its `dispatch` skill are told to do, adding no new rule or enforcement mechanism beyond existing `halt-on-failure` and `fail-fast`.

## Considered Options

- **Change nothing**: Leave "the deployment's required `environment` settings" in `plugins/sara/skills/dispatch/SKILL.md` and keep the parenthetical failure clause. Launches continue to fail with no model, and buried failure wording risks being missed.
- **Caller supplies the model in every brief**: Require callers to always choose and pass a concrete model ID. Splits policy ownership across callers and leaks deployment model IDs into caller briefs.
- **Server or image default model**: Configure a fallback default model in the polecat launcher or container image. Violates `fail-fast` and `halt-on-failure` by masking missing configuration with a silent fallback.
- **Dispatcher resolves `AGY_MODEL` from policy and halts verbatim on failure**: Update `plugins/sara/skills/dispatch/SKILL.md`, `plugins/sara/agents/sara.md`, and `specs/agents/sara.md` so the dispatcher always sets `AGY_MODEL` in `environment` (the worker container's startup variables) from the PKB note whose title begins `Polecat dispatch policy` -- defaulting to Hydrogen for the task's complexity and importance, honouring an explicit model or tier/alias (`flash` and `flash-lite` mapped to Hydrogen; in-session tiers `flash`, `flash_lite`, `pro` excluded) when requested, and halting if no matching policy note exists or yields a model -- while making the launch-failure halt-verbatim clause unparenthetical and aligned in `sara.md`.

## Decision Outcome

Chosen option: **"Dispatcher resolves `AGY_MODEL` from policy and halts verbatim on failure"**, because it keeps one owner for polecat model selection, keeps deployment-specific model IDs out of this public repository, honours explicit caller/task model requests while defaulting to Hydrogen, and surfaces existing `fail-fast` and `halt-on-failure` instructions prominently without new mechanism or rule restatement.

### Consequences

- Good, because `sara` always supplies `AGY_MODEL` on launch and public files carry no deployment-specific model IDs.
- Good, because missing policy notes and failed launches surface immediately without fallback defaults or buried wording.
- Bad, because `sara` requires read access to the deployment's `Polecat dispatch policy` PKB note at dispatch time, and installed clients must refresh caches to pick up the change.

## History

- 2026-12-03: Proposed as ADR-0027.
- 2026-12-05: Updated for `beta` to reflect Hydrogen default with explicit caller/task model override and `flash`/`flash-lite` alias resolution.

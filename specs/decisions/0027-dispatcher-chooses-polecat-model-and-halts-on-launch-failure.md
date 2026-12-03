---
status: "proposed"
date: 2026-12-03
decision-makers: ["user"]
---

# Dispatcher Chooses the Polecat Model and Halts on Launch Failure

## Context and Problem Statement

The `sara` dispatch skill (`plugins/sara/skills/dispatch/SKILL.md`) instructs the dispatcher to pass "the deployment's required `environment` settings" without naming `AGY_MODEL`, stating where the model preference lives, or defining `environment` as the worker container's startup environment. Because the polecat launcher supplies no default model, `agy` launches fail when no model is passed. In addition, when a launch fails, the agent definition (`plugins/sara/agents/sara.md`) does not explicitly forbid retrying with another model, allowing a dispatcher to mask the failure by retrying quietly instead of halting and reporting verbatim.

This change is classified as **instruction or feature**: it updates what the `sara` agent and its `dispatch` skill are told to do, adding no new rule or enforcement mechanism beyond existing `halt-on-failure`, `fail-fast`, and `.agents/rules/model-tiers.md`. It serves `specs/VISION.md` goals **Fail fast**, **Simple wins**, and **General, never specific**, and axioms `categorical-imperative`, `data-boundaries`, `halt-on-failure`, and `single-source-of-truth`.

## Considered Options

- **Change nothing**: Leave "the deployment's required `environment` settings" in `plugins/sara/skills/dispatch/SKILL.md` and leave failure handling implicit in `sara.md`. Launches continue to fail with no model, and failed launches risk quiet retries.
- **Caller supplies the model in the brief**: Have callers choose and pass the model to `sara`. Splits one decision across callers and dispatcher, duplicates instructions, and leaks deployment model choices into caller briefs.
- **Server or image default model**: Configure a fallback default model in the polecat launcher or container image. Violates `fail-fast` and `no-fallbacks` by masking missing configuration.
- **Clarify existing dispatcher instructions**: Update `plugins/sara/skills/dispatch/SKILL.md`, `plugins/sara/agents/sara.md`, and `specs/agents/sara.md` so the dispatcher alone chooses the model for the task's complexity and importance from the PKB note whose title begins `Polecat dispatch policy`, passes it as `AGY_MODEL` in the launch `environment` argument (the worker container's startup variables), ignores any caller-supplied model, and halts and reports verbatim on launch failure without retrying.

## Decision Outcome

Chosen option: **"Clarify existing dispatcher instructions"**, because it keeps one owner for polecat model selection, keeps deployment-specific model IDs out of this public repository, and enforces fail-fast reporting on launch errors with minimal prose and no new mechanism.

### Delivery and Leakage

- **Audience**: Sessions running the `sara` dispatcher agent and its `/dispatch` skill (`plugins/sara`).
- **Delivery**:
  - `plugins/sara/skills/dispatch/SKILL.md`: read when `sara` executes `/dispatch` (observed in `plugins/sara/skills/dispatch/SKILL.md`).
  - `plugins/sara/agents/sara.md`: read when the `sara` agent is invoked (observed in `plugins/sara/agents/sara.md`).
  - `plugins/sara/CORE.md`: injected at `SessionStart` by `plugins/sara/hooks/handlers.py` (observed in `plugins/sara/hooks/handlers.py`); unchanged, carrying only the caller pointer to hand task IDs to `sara`.
  - Polecat worker containers do not install `plugins/sara` (read in `specs/agents/sara.md`).
- **Leakage**: None into polecat worker containers. Within sessions that install `plugins/sara`, `sara.md` and `dispatch/SKILL.md` load only on `sara` / `/dispatch` invocation.
- **Placement**: `plugins/sara/skills/dispatch/SKILL.md` for model lookup and `AGY_MODEL` in `environment`, and `plugins/sara/agents/sara.md` for the agent-level no-retry halt contract (aligned in `specs/agents/sara.md`). Placing this in `CORE.md` or `crew` would leak dispatcher mechanics to callers; placing defaults in `polecat-mcp` would violate `data-boundaries` and `no-fallbacks`.

### Consequences

- Good, because one agent owns polecat model selection and public files carry no deployment values.
- Good, because failed launches surface immediately rather than being masked by fallback retries.
- Bad, because `sara` requires read access to the deployment's `Polecat dispatch policy` PKB note at dispatch time.

### Falsification

This choice is wrong if `sara` launches running the updated plugin still fail for missing `AGY_MODEL`, or if `sara` retries a failed launch with a fallback model instead of halting and reporting verbatim.

## History

- 2026-12-03: Proposed as ADR-0027 (superseding the unmerged ADR-0005 draft on `fix/sara-dispatch-env-lookup`, rebased onto `dev` with explicit no-retry on launch failure). Effect not measured yet.

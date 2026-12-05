---
status: "proposed"
date: 2026-12-03
decision-makers: ["user"]
---

# Polecat Model Selection: Hydrogen Default, Named Model Honoured, and Halt on Launch Failure

## Context and Problem Statement

The `sara` dispatch skill (`plugins/sara/skills/dispatch/SKILL.md`) instructs the dispatcher to pass "the deployment's required `environment` settings" without naming `AGY_MODEL`, stating where the model preference lives, or defining `environment` as the worker container's startup environment. Because the polecat launcher supplies no default model, `agy` launches fail when no model is passed. In the observed incident, the launch failed with `"there is no default model"`, and the dispatcher's retry with the abstract tier `pro` made the container exit 1 because `agy` requires a concrete model ID. In addition, although `halt-on-failure` and `plugins/sara/skills/dispatch/SKILL.md` already require halting and reporting the task ID and error verbatim on launch failure, that requirement sits in parentheses in the skill and `plugins/sara/agents/sara.md` asks only for "launched or failed, and the settings you chose" without naming the verbatim error. Trace diagnosis of why the dispatcher bypassed existing halt rules sits on a separate learning investigation.

This change is classified as **instruction or feature**: it updates what the `sara` agent and its `dispatch` skill are told to do, adding no new rule or enforcement mechanism beyond existing `halt-on-failure`, `fail-fast`, and `.agents/rules/model-tiers.md`. It serves `specs/VISION.md` goals **Fail fast**, **Simple wins**, **Subtract before adding**, and **General, never specific**, and axioms `categorical-imperative`, `data-boundaries`, `fail-fast`, `halt-on-failure`, and `single-source-of-truth`.

## Considered Options

- **Change nothing**: Leave "the deployment's required `environment` settings" in `plugins/sara/skills/dispatch/SKILL.md` and keep the parenthetical failure clause. Launches continue to fail with no model, and buried failure wording risks being missed.
- **Caller supplies the model in the brief**: Have callers choose and pass the model to `sara`. Splits one decision across callers and dispatcher, duplicates instructions, and leaks deployment model choices into caller briefs.
- **Server or image default model**: Configure a fallback default model in the polecat launcher or container image. Violates `fail-fast` and `halt-on-failure` by masking missing configuration with a silent fallback.
- **Clarify or cut existing text**: Sharpen `plugins/sara/skills/dispatch/SKILL.md`, `plugins/sara/agents/sara.md`, and `specs/agents/sara.md` so the dispatcher always passes a model as `AGY_MODEL` in `environment` (the worker container's startup variables), honours a model (or tier/alias such as `flash-lite` or `flash`) named by the caller or task (resolving aliases or tiers from the PKB note whose title begins `Polecat dispatch policy`), otherwise uses the policy note's Hydrogen default for the task's complexity and importance (halting and reporting if no such note exists or yields a model), and surfaces existing `halt-on-failure` wording prominently by making the skill's halt-verbatim clause unparenthetical and aligning `sara.md` to return the verbatim error on failure.

## Decision Outcome

Chosen option: **"Clarify or cut existing text"**, because it ensures the dispatcher always passes `AGY_MODEL`--defaulting to Hydrogen while honouring a caller- or task-named model--keeps deployment-specific model IDs out of this public repository, and sharpens existing `fail-fast` and `halt-on-failure` instructions with minimal prose and no new mechanism or rule restatement.

### Delivery and Leakage

Checked against `specs/ENFORCEMENT-MAP.md` (Shared baseline, Fail fast stale-plugin warning, Halt on failure, and Data boundaries):

- **Audience**: Sessions running the `sara` dispatcher agent and its `/dispatch` skill (`plugins/sara`).
- **Delivery**:
  - **Source and build**: `plugins/sara/skills/dispatch/SKILL.md` and `plugins/sara/agents/sara.md` are packaged into `dist/sara-claude`, `dist/sara-agy`, and `cowork/` (`specs/build-and-install.md`, read).
  - **Host/client caches**: Claude Code installs from `main`'s `.claude-plugin/marketplace.json` into `~/.claude/plugins/cache/<marketplace>/sara/<version>/`; `agy` installs from release tarballs; local edits remain invisible until `make install-dev` or release publish refreshes the cache (`specs/build-and-install.md`, read; stale-plugin warning in `specs/ENFORCEMENT-MAP.md`, read).
  - **Container images**: Baked into the image at build time; `specs/agents/sara.md` reaches worker checkouts via mounted workspace `HEAD` (`specs/build-and-install.md`, `specs/polecat/polecat-system.md`, read).
  - **Runtime loading**: `plugins/sara/CORE.md` is injected at `SessionStart` by `plugins/sara/hooks/handlers.py` (observed) and is unchanged. `sara.md` and `dispatch/SKILL.md` load their bodies when `sara` or `/sara:dispatch` is invoked; `sara.md` declares no `tools:` allowlist (observed), so `sara` inherits the caller session's MCP/PKB read tools when available (inferred; if absent, `fail-fast` requires halting).
- **Leakage**:
  - **Installed sessions**: Frontmatter `name` and `description` of `sara.md` and `dispatch/SKILL.md` are exposed as ambient routing metadata in every session where `plugins/sara` is installed, and `/sara:dispatch` is invocable from any such session (`plugins/sara/agents/sara.md`, `plugins/sara/skills/dispatch/SKILL.md`, observed).
  - **Polecat worker containers**: Unknown / conflicting specs -- `specs/agents/sara.md` states "Polecat containers never install it", whereas `specs/polecat/polecat-system.md` states that on `agy` "every plugin except those meant only for crew containers is installed in its plugin directory and loads in every session" (read; matches `specs/ENFORCEMENT-MAP.md` Shared baseline noting spec disagreement).
- **Placement**: `plugins/sara/skills/dispatch/SKILL.md` for model lookup, missing-policy halt, and `AGY_MODEL` in `environment`, and `plugins/sara/agents/sara.md` to return verbatim error text on launch failure (aligned in `specs/agents/sara.md`). `always_on` axioms including `halt-on-failure` already install into `rules/*.md` for Claude and `agy` (`build/clients/claude.py`, `build/clients/agy.py`, observed), so no rule restatement belongs in `sara.md`. Placing dispatch mechanics in `CORE.md` or `crew` would leak them to callers; placing defaults in `polecat-mcp` would violate `data-boundaries`, `fail-fast`, and `halt-on-failure`.

### Consequences

- Good, because one agent owns polecat model selection and public files carry no deployment values.
- Good, because missing policy notes and failed launches surface immediately without fallback defaults or buried wording.
- Bad, because `sara` requires read access to the deployment's `Polecat dispatch policy` PKB note at dispatch time, and installed clients must refresh caches to pick up the change.

### Falsification

This choice is wrong if `sara` launches running the updated plugin still fail for missing `AGY_MODEL`, or if `sara` retries a failed launch with a fallback model instead of halting and reporting verbatim.

## History

- 2026-12-03: Proposed as ADR-0027 (superseding the unmerged ADR-0005 draft on `fix/sara-dispatch-env-lookup`, rebased onto `dev` with sharpened halt-verbatim wording). Effect not measured yet.
- 2026-12-05: Updated the model-selection rule so the dispatcher defaults to Hydrogen while honouring a caller- or task-named model, and always passes `AGY_MODEL`.

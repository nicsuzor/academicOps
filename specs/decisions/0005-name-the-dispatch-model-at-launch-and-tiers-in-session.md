---
status: "accepted"
date: 2026-12-01
decision-makers: ["user"]
---

# Name the Dispatch Model at Launch and Only Tiers In-Session

## Context and Problem Statement

Polecat task launches run `agy`, which has no default model, and the polecat service refuses a launch that names none. The dispatch skill told dispatchers to pass "the deployment's required `environment` settings" without saying which setting or where its value lives, so launches were refused. Separately, the supervisor chooses models for its own subagents inside a session or polecat, where concrete model names go out of date quickly and each harness uses its own aliases (agy's differ from Claude Code's). Where should model preferences live so every dispatcher reads the same value, and what does the supervisor need to choose in-session?

## Considered Options

- Concrete model names in the framework's skills or agent definitions
- The model for each launch from the deployment's polecat dispatch policy in the PKB; in-session, tiers only, mapped to the harness's own aliases
- A server, image, or launcher default model

## Decision Outcome

Chosen option: "The model for each launch from the deployment's polecat dispatch policy in the PKB; in-session, tiers only, mapped to the harness's own aliases", because the dispatcher already works where the PKB is reachable, both polecat launch tools' `environment` descriptions already name that record, and the supervisor needs no lookup: the harness lists the models it can run.

- **At launch**: the dispatch skill passes `AGY_MODEL` in the launch tool's `environment` argument (environment variables inside the container), from the brief or else the deployment's polecat dispatch policy; with neither, it halts.
- **In-session**: the supervisor names a tier (`fast`, `mid-tier`, `flagship`) per `.agents/rules/model-tiers.md` and passes its harness's alias for that tier.

### Consequences

- Good, because one record serves every dispatcher, and this public repository carries no deployment values.
- Good, because tier choice inside a polecat needs no PKB or repository access and does not go stale when models are renamed.
- Bad, because a dispatcher without PKB access cannot launch unless its brief names the model.

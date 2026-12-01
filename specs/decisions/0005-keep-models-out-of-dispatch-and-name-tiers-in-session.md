---
status: "accepted"
date: 2026-12-01
decision-makers: ["user"]
---

# Keep Models Out of Dispatch and Name Only Tiers In-Session

## Context and Problem Statement

Polecat task launches run `agy`, which has no default model. The dispatch skill told dispatchers to pass "the deployment's required `environment` settings" without naming them, and launches were refused. A first fix had the dispatcher pass `AGY_MODEL` in the launch's `environment`, taken from the caller's brief or else a PKB record. That splits one decision across the caller, the dispatcher, and the container's environment. Separately, the supervisor chooses models for its own subagents, where concrete model names go stale and each harness uses its own aliases. Where do model choices live?

## Considered Options

- The caller names the model in its brief and the dispatcher passes it in the launch's `environment`
- The dispatcher looks the model up and passes it in the launch's `environment`
- No launch carries a model; it is deployment configuration in a file or PKB note. In-session, agents name only tiers, using the harness's own aliases

## Decision Outcome

Chosen option: "No launch carries a model; it is deployment configuration in a file or PKB note. In-session, agents name only tiers, using the harness's own aliases", because callers are not trusted to choose where work goes and should carry no instructions that duplicate the dispatcher's, and the model is not injected into the container as an environment variable (user, 2026-12-01).

- **Dispatch**: the dispatcher passes `task_id`, `repo` and `dispatcher` only, and ignores any model a caller supplies. The dispatcher alone chooses the surface that matches the task's complexity.
- **In-session**: the supervisor names a tier (`fast`, `mid-tier`, `flagship`) per `.agents/rules/model-tiers.md` and passes its harness's alias for that tier, with no PKB or repository lookup.

### Consequences

- Good, because each choice has one owner, and this public repository carries no deployment values.
- Good, because tier choice inside a polecat does not go stale when models are renamed.
- Bad, because launches depend on the deployment reading its model from that file or note; a launch service that still requires a model per launch refuses these launches until it does.

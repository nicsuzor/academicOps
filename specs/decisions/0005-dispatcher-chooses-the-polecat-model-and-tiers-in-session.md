---
status: "proposed"
date: 2026-12-01
decision-makers: ["user"]
---

# Dispatcher Chooses the Polecat Model; Name Only Tiers In-Session

## Context and Problem Statement

The dispatch skill told the dispatcher to pass "the deployment's required `environment` settings" without saying which, or where they come from, and dispatch launches were reported refused for lacking a model. A first fix let the caller's brief name the model, which split one decision between the caller and the dispatcher. Separately, the supervisor chooses models for its own subagents, where concrete model names go stale and each harness uses its own aliases. Who chooses a polecat's model, where are the preferences kept, and how does the supervisor choose in-session?

## Considered Options

- The caller names the model in its brief and the dispatcher passes it on
- The dispatcher alone chooses the model from the deployment's polecat dispatch policy and passes it to the launcher by the existing route

## Decision Outcome

Chosen option: "The dispatcher alone chooses the model from the deployment's polecat dispatch policy and passes it to the launcher by the existing route". The user ruled that callers are not trusted to choose where work goes, must carry no instructions that duplicate the dispatcher's, and that the existing way of launching a polecat with a particular model stands (user, 2026-12-01).

- **Dispatch**: callers supply no model, and the dispatcher ignores one if they do. The dispatcher picks the model for the task's complexity and importance from the PKB note whose title begins `Polecat dispatch policy`, the one place the model preferences for polecat dispatch are kept. It passes the model as `AGY_MODEL` in the launch tool's `environment` argument, which is the set of variables the worker container starts with, not the dispatcher's own environment.
- **In-session**: the supervisor names a tier (`fast`, `mid-tier`, `flagship`) per `.agents/rules/model-tiers.md` and passes its harness's option for that tier. No PKB or repository lookup is needed.

### Consequences

- Good, because one agent owns the choice, and this public repository carries no deployment values.
- Good, because tier choice in-session does not go stale when models are renamed.
- Bad, because the dispatcher needs read access to the deployment's dispatch policy.

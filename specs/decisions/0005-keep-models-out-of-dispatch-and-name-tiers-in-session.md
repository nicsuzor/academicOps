---
status: "proposed"
date: 2026-12-01
decision-makers: ["user"]
---

# Keep Models Out of Dispatch Briefs and Name Only Tiers In-Session

## Context and Problem Statement

The dispatch skill told the dispatcher to pass "the deployment's required `environment` settings" without naming them, and dispatch launches were reported refused for lacking a model. A first fix had the caller's brief name the model and the dispatcher pass it, which split one decision between the caller and the dispatcher. Separately, the supervisor chooses models for its own subagents, where concrete model names go stale and each harness uses its own aliases. Who chooses a polecat's model, and how does the supervisor choose in-session?

## Considered Options

- The caller names the model in its brief and the dispatcher passes it on
- The dispatcher alone chooses the model for the task's complexity from the deployment's polecat dispatch policy, and the skill gives only that instruction
- One fixed model in the worker image's configuration file, with nothing chosen per launch

## Decision Outcome

Chosen option: "The dispatcher alone chooses the model for the task's complexity from the deployment's polecat dispatch policy, and the skill gives only that instruction", because callers are not trusted to choose where work goes and must carry no instructions that duplicate the dispatcher's (user, 2026-12-01). The policy is a file or PKB note outside this repository. How the model is passed is the launch tool's own contract, not restated in the skill.

- **Dispatch**: callers supply no model or surface, and the dispatcher ignores one if they do.
- **In-session**: the supervisor names a tier (`fast`, `mid-tier`, `flagship`) per `.agents/rules/model-tiers.md` and passes its harness's option for that tier, with no PKB or repository lookup.

Status is "proposed" until the user confirms this option over the fixed-model option.

### Consequences

- Good, because one agent owns the choice, and this public repository carries no deployment values.
- Good, because tier choice inside a polecat does not go stale when models are renamed.
- Bad, because the dispatcher needs read access to the deployment's dispatch policy.

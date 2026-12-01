# Govern Process, Not Substance

- Status: Proposed
- Date: 2026-12-01
- Decider: Nic (Claude project "Prime: academicOps framework manager", 2026-12-01 10:20 and 11:47 Brisbane)

## Context and Problem Statement

Plugin text kept growing to cover each new circumstance: always-loaded axioms, skill rules and hooks that predict what a user will do and inject an instruction for it. Just-in-time delivery appeared as a mechanism category in [enforcement.md](../enforcement/enforcement.md) and a writing rule in `crew:craft`, not as a stated framework principle. Nic asked that concise, just-in-time instructions be a mandate, and then named the move he wants as dominant:

> "rely on modular, composable workflows as the primary way to deliver those instructions. The 'agents all the way down' principle, played out, means we don't try to predict what any future user will want to do in order to create instructions to inject for every circumstance. All we need to do in the _plugin_ is tell agents where to find information and how to use it (including in guiding other agents). [...] we govern process, not substance. Substance belongs to user workflows, which we provide in a template, replaceable, generic seed version only."

The question is where to state it so it governs both the framework's authors and its running agents, without adding a parallel rule.

## Considered Options

- Sharpen the existing statements: the rule `runtime-workflow-composition` (workflows decide at run time), the crew `CORE.md` workflows line, and the enforcement spec, whose framework-workflow enforcement line and substance-versus-process test already apply the split to rules.
- Add a new universal axiom.
- Add a just-in-time line to the `proportionate` axiom.

## Decision Outcome

Chosen option: sharpen the existing statements, because each already holds part of the principle. The rule is its one full statement; the crew core carries a one-sentence orientation for running agents; the spec points to the rule. A new axiom would be a second full statement beside the rule. The `proportionate` option is deferred, not rejected, because another open change already edits that axiom.

No hook, check, or mechanism is added and no plugin content is moved.

### Consequences

- Good, because new circumstances are met by a user's workflow, not by growing plugin text.
- Good, because just-in-time delivery has a stated principle and a named carrier.
- Bad, because plugin content that carries substance (fixed roles, domain skills, the axiom set) conflicts with the principle until it moves to seed workflows.

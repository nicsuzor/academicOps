# Govern Process, Not Substance

- Status: Proposed
- Date: 2026-12-01
- Decider: Nic (Claude project "Prime: academicOps framework manager", 2026-12-01 10:20 and 11:47 Brisbane)

## Context and Problem Statement

Plugin text kept growing to cover each new circumstance: always-loaded axioms, skill rules and hooks that predict what a user will do and inject an instruction for it. Just-in-time delivery existed only as a mechanism category in [enforcement.md](../enforcement/enforcement.md) and a writing rule in `crew:craft`, never as a framework mandate. Nic asked that concise, just-in-time instructions be a mandate, and then named the move he wants as dominant:

> "rely on modular, composable workflows as the primary way to deliver those instructions. The 'agents all the way down' principle, played out, means we don't try to predict what any future user will want to do in order to create instructions to inject for every circumstance. All we need to do in the _plugin_ is tell agents where to find information and how to use it (including in guiding other agents). [...] we govern process, not substance. Substance belongs to user workflows, which we provide in a template, replaceable, generic seed version only."

The question is where that principle is stated so that it governs both the people changing the framework and the agents running it, without adding a parallel rule beside the existing ones.

## Considered Options

- Sharpen existing text: the academicOps rule `runtime-workflow-composition` (binds work on the framework), the crew `CORE.md` workflows line (loaded at session start for every crew agent), and the enforcement spec's governing principle (design intent).
- Add a new universal axiom.
- Add a line to the `proportionate` axiom (the earlier just-in-time proposal).

## Decision Outcome

Chosen option: sharpen existing text, because each of the three already states half of the principle (workflows decide at run time; enforcement covers process rules, not workflow substance), and the principle is a statement about what plugins may contain, which binds the framework's authors and is relayed to running agents through the always-loaded crew core. A new axiom would load into every third-party project a rule about how academicOps itself is built, and the axioms are themselves a candidate for moving substance out. The `proportionate` line is held with the slimming plan and academicOps#3815.

Deltas against what existed:

1. **`.agents/rules/runtime-workflow-composition.md`**: retitled "Process, not substance"; the first bullet now states the principle in Nic's words; the hardcoding ban follows from it; adds "Concise, and just in time" (composed workflows are the primary carrier; always-loaded text holds only what every turn needs).
2. **`plugins/crew/CORE.md`**: the workflows line says the plugin tells agents where to find information and how to use it, that substance comes from composed workflows, loaded when the work reaches them, and that agents brief other agents by composing their workflow, not by restating rules.
3. **`specs/enforcement/enforcement.md`**: the governing principle opens with what agents all the way down means when played out, and frames the existing process/substance enforcement line as that principle applied to rules.

No hook, check, or mechanism is added, and no plugin content is moved.

### Consequences

- Good, because new circumstances are met by a user's workflow, not by growing plugin text.
- Good, because just-in-time delivery becomes a stated mandate with a named carrier.
- Bad, because existing plugin content that carries substance (fixed roles, domain skills, Nic-specific rules, the axiom set) now conflicts with the stated principle until it is moved to seed workflows; that move is separate work Nic has not yet decided.

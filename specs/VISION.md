---
title: Goals and design principles
---

# Goals and design principles

What academicOps is for and the principles every change to it is judged against. Read it before designing or reviewing any change. It states the end state, never current status or history.

## What it is for

academicOps lets a knowledge worker delegate execution to AI without delegating judgment. Execution keeps getting cheaper; what does not go away is the worker's need to know that the work is right and that it is the right work. The framework is the structure that holds AI work to the standards of academic integrity at the moments that matter, even when the person is not watching.

It is also a research instrument. It is used daily for real academic work, and where its quality assurance breaks down is the evidence for how it changes.

Two commitments follow:

- **Planning is the value.** Most errors are prevented by deciding the right work, at the right size, before an agent starts. Review checks afterwards; planning prevents.
- **Academic quality is judged, not tested.** Academic errors are costly, hard to see and often irreversible. They are caught by independent review with a clear purpose and by a person at the points of decision, not by tests.

## What success looks like

1. **Nothing lost.** Ideas reach the right place from any input; tasks are tracked; knowledge surfaces when it is needed.
2. **Fit for purpose.** Work serves the person it was made for, judged qualitatively.
3. **Right work, done well.** Quality is assured at boundaries, not by controlling every step of execution.
4. **Fail fast.** Problems show at once; nothing fails silently.
5. **No babysitting.** The framework runs without constant maintenance and survives neglect.

It must work for one person with fragmented time and a high cognitive load, across devices, with private data, to publication standard, and without extensive configuration.

## What it is not

Not an autonomous researcher. Not a replacement for expert judgment. Not speed at the cost of quality. Not coordination machinery that costs more than it saves.

## Design principles

1. **Simple wins.** A working simple system beats an elegant complex one. Every component earns its keep: agents use it without being forced, it removes real friction, and it survives neglect. The framework's recurring failure is coordination machinery that costs more than the problem it solves.
2. **Subtract before adding.** Each line of instruction dilutes every other line. When agents miss a rule, first suspect that it is unclear or buried: sharpen or cut it before writing more ([enforcement escalation rules](enforcement/enforcement.md#escalation-rules)).
3. **General, never specific.** A change must make sense as a rule for the whole class of situations, at the level where it belongs (axiom, plugin, project rule or workflow). A fix shaped around one incident, one user, one tool or one harness is the wrong fix ([categorical imperative](../plugins/ida/skills/axioms/categorical-imperative.md)).
4. **Govern process, not substance.** The plugins tell agents where to find information and how to work with it. What to do in a particular class of work lives in a replaceable workflow, delivered at the step that needs it.
5. **Agents judge; mechanisms deliver.** Judgment belongs to capable agents with clear instructions. Code does deterministic work: storing, searching, routing, isolating. Nothing mechanical rules on the quality of work or matches free text to decide ([enforcement](enforcement/enforcement.md)).
6. **Say what and why, not how.** Give an agent a clear job, its acceptance criteria and a task sized to its capability; leave execution to the harness, which keeps improving.
7. **Authority is what was asked.** An agent acts within the user's ask and standing rules. Fixing what is broken needs no permission, and an agent's own failure is something broken: the fix to its cause goes through the change workflow, lightest kind first, without waiting to be told. Otherwise a new feature, mechanism or rule is proposed, not built ([do one thing](../plugins/ida/skills/axioms/do-one-thing.md)).
8. **Know before changing.** Take the design from its authoritative sources, never from code or agents' notes ([which is authoritative](meta/doc-taxonomy.md)), and start from the subject's decision record, so a rejected option is never proposed again without new evidence ([ADR-0021](decisions/0021-decide-framework-changes-in-a-strategic-record-reviewed-before-and-after-building.md)).
9. **Nothing certifies itself.** Work is ready when someone who did not make it has reviewed it, and a change to how agents behave is proven where it runs.
10. **Core is small; the rest is replaceable.** Task management, memory and review are the core. Domain skills last only until a better outside tool exists, and the framework should shrink as outside tools improve.
11. **Current state only.** Instructions and specs say what is true now. Why it changed lives in the subject's decision record and in git ([decision records](meta/architectural-decision-records.md), [repository change workflow](../plugins/ida/skills/library/workflows/wf-code-task-base.md), [memory curation](../plugins/ida/skills/remember/SKILL.md)).

---
status: "proposed"
date: 2026-12-02
decision-makers: ["user", "framework-architect"]
---

# Scope Tasks to One Session and Route Task Creation Through the Custodian

## Context and Problem Statement

Task-authoring, routine-prompt, and subagent-brief instructions permitted unbounded responsibility-for-state phrasing, allowed preconditions on inputs to read as mandatory execution requirements, and allowed agents to create follow-on tasks directly or parent follow-on work under the discovering task. Because a parent task cannot complete while open children remain and ongoing state maintenance cannot finish inside one session, completed reviews and bounded jobs remained stuck as `partial` or blocked, and competing graph-placement rules drifted across skills, agents, and project rules. How should academicOps bound task, prompt, and brief scope, restrict child-task parenting, and govern task creation?

## Considered Options

1. **Change nothing.** Keep existing `direct, separate steps` parenting text, unconstrained goal wording, and direct task creation across skills, agents, and `.agents/rules/headless-workers.md`.
2. **Clarify and tighten existing task-authoring, parenting, and routing instructions.** Establish three uniform rules across instructions, project rules, and specs without new mechanisms: (a) every task body, routine or scheduled prompt, and subagent brief states a bounded job one agent finishes in one session with its end defined, never responsibility for maintaining a state, wording input preconditions as what to judge and splitting longer-term targets into governing parents with session-sized tasks; (b) a task is a child only when the parent cannot finish without it in the same session, placing follow-on work under the governing parent linked to the result; and (c) task creation routes through the custodian (`pauli`), whose definition carries and applies both rules.
3. **Add mechanical enforcement hooks or server-side checks.** Block non-custodian callers from creating tasks, reject child parenting outside same-session checks via hooks, or mechanically screen prompt phrasing before dispatch.

## Enforcement Options Pass

Evaluated lightest-first under [`specs/enforcement/enforcement.md`](../enforcement/enforcement.md) (`rule` classification):

- **Doctrine only**: Insufficient -- existing universal axioms (`do-one-thing`, `single-source-of-truth`, `exercise-authority`) did not prevent contradictory parenting and direct-creation instructions across skills and project rules.
- **Instructions** (`imperative`, **chosen**): Lightest effective tier -- ambiguous and conflicting instructions caused the failure class. Tightening existing task-authoring, parenting, and routing instructions (and updating `.agents/rules/headless-workers.md`, affected skills, agent definitions, and specs) resolves the cause across the whole class with zero runtime overhead.
- **JIT injection**: Rejected -- injecting scoping or parenting reminders on every turn adds token cost to unrelated work before clarifying instructions (`enforcement.md` escalation rule 2).
- **Structural**: Rejected -- judging single-session achievability, input-guard phrasing, and same-session necessity requires qualitative semantic judgment (`judgment-non-delegable`); blocking by caller name relies on changeable agent identity (`enforcement.md`) and lacks post-instruction failure evidence (escalation rules 5–6). Existing server validation keeping parents open while children remain open stays unchanged, making strict same-session parenting necessary.
- **Process & Post-hoc**: Retained via existing workflow review lenses and session trace / graph reconciliation without adding new review stages or hooks.
- **Enforcement map**: No universal axiom or enforcement mechanism changes, so [`specs/ENFORCEMENT-MAP.md`](../ENFORCEMENT-MAP.md) remains untouched.

## Decision Outcome

Chosen option: **Option 2 ("Clarify and tighten existing task-authoring, parenting, and routing instructions")**, because unclear and conflicting instructions are the root cause and Option 2 resolves the entire failure class at the lightest effective tier (`instructions`) while serving [`specs/VISION.md`](../VISION.md) (_Planning is the value_, _Simple wins_, _Subtract before adding_, _General, never specific_, _Say what and why, not how_, _Current state only_).

Specifically:

1. **One-session bounded jobs**: Task bodies, routine/scheduled prompts, and subagent briefs define a single-session job with an achievable end, never ongoing responsibility for a state; preconditions on inputs are worded as what to judge; longer-term targets live on governing parents cut into session-sized tasks.
2. **Same-session child rule**: A task is a child only when its parent cannot be completed without it in the same session. Follow-on work a task's result calls for goes under the governing parent, linked to the result, never under the task that discovered it.
3. **Custodian routing**: All task creation routes through the custodian (`pauli`), whose agent definition carries both rules above; skills, workflows, agent definitions, and `.agents/rules/headless-workers.md` route task creation through her rather than creating tasks ad hoc. Affected existing records and specs (`ADR-0008`, `specs/enforcement/task-contract.md`, `specs/agents/reify.md`, `specs/meta/naming-and-decisions.md`) are updated in place during build.

### Consequences

- Good, because completed reviews and single-session jobs close cleanly once their deliverables finish, without open follow-on children blocking release.
- Good, because scoping tasks, routines, and briefs to one session prevents perpetual `partial` holds and surfaces misconfigured inputs as explicit findings.
- Good, because centralizing task creation in the custodian enforces both scoping and parenting rules at one boundary without hooks, scripts, or added token bloat.
- Bad, because agents with PKB access must route follow-up task creation through the custodian instead of minting tasks directly, adding one routing handoff when follow-on work is warranted.
- Bad, because instruction-tier rules depend on agent comprehension rather than structural blocking; compliance must be observed in live runs before any escalation is considered.

### Falsification

This decision is failing if, across observed sessions after deployment, tasks, routine prompts, or subagent briefs continue to assign ongoing state responsibility or frame input guards as session blockers, follow-on work continues to be parented under completed discovery/review tasks, or agents routinely bypass the custodian to create tasks directly.

## History

- 2026-12-02: Proposed after unbounded routine/brief phrasing and follow-on child-task creation blocked parent completion across reviewed tasks.

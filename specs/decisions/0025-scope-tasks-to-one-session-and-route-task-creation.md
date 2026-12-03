---
status: "proposed"
date: 2026-12-02
decision-makers: ["user", "framework-architect"]
---

# Scope Tasks to One Session and Route Task Creation Through the Custodian

## Context and Problem Statement

Task-authoring, routine-prompt, and subagent-brief instructions permitted unbounded responsibility-for-state phrasing, allowed preconditions on inputs to read as mandatory execution requirements, and allowed agents to create follow-on tasks directly or parent follow-on work under the discovering task. Because a parent task cannot complete while open children remain and ongoing state maintenance cannot finish inside one session, completed reviews and bounded jobs remained stuck as `partial` or blocked. Meanwhile, existing decisions split routing and follow-ups across surfaces: [ADR-0008](0008-isolate-container-workers-and-compose-their-instructions-before-dispatch.md) states that "The worker creates no tasks and writes no task status. Follow-up work it finds goes in its final output message for the crew to place. A crew worker in a session with knowledge-base access creates follow-up tasks only when work cannot be finished in that session", and [ADR-0009](0009-search-before-minting-and-file-settled-facts-in-place.md) replaced fixed custodian routes in universal skills with "leaving routing to the composed workflow, which since 2026-11-28 decides who does what." How should academicOps bound task, prompt, and brief scope, restrict child-task parenting, and govern task creation across PKB-connected and isolated surfaces?

## Considered Options

1. **Change nothing.** Keep existing `direct, separate steps` parenting text, unconstrained goal wording, and direct crew task creation across skills, agents, and `.agents/rules/headless-workers.md`.
2. **Clarify and tighten existing task-authoring, parenting, and routing instructions.** Establish three rules across agent definitions, skills, workflow templates, project rules, and specs without new mechanisms: (a) every task body, routine or scheduled prompt, and subagent brief states a bounded job one agent finishes in one session with its end defined, never responsibility for maintaining a state, wording input preconditions as what to judge and placing longer-term targets on governing parents cut into session-sized tasks; (b) governing parents (enduring components or multi-session initiatives) hold session-sized tasks and follow-on work across sessions, while a session-scoped task takes a child task only when that parent task cannot finish without it in the same session, placing follow-on work under the governing parent linked to the result; and (c) task creation routes through `pauli` across agent definitions and PKB-connected project rules while universal skills and templates route through the custodian role or composed workflow and isolated PKB-less container workers still create no tasks and return follow-up candidates in their final output for placement.
3. **Add mechanical enforcement hooks or server-side checks.** Block non-custodian callers from creating tasks, reject child parenting outside same-session checks via hooks, or mechanically screen prompt phrasing before dispatch.

## Enforcement Options Pass

Evaluated lightest-first under [`specs/enforcement/enforcement.md`](../enforcement/enforcement.md) (`rule` classification):

- **Doctrine only**: Insufficient -- existing universal axioms (`do-one-thing`, `single-source-of-truth`, `exercise-authority`) did not prevent contradictory parenting and direct-creation instructions across skills and project rules.
- **Instructions** (`imperative`, **chosen**): Lightest effective tier -- ambiguous and conflicting instructions caused the failure class. Tightening existing task-authoring, parenting, and routing instructions (including `.agents/rules/headless-workers.md`, affected skills, agent definitions, and specs) resolves the cause across the whole class with zero runtime overhead.
- **JIT injection**: Rejected -- injecting scoping or parenting reminders on every turn adds token cost to unrelated work before clarifying instructions (`enforcement.md` escalation rule 2).
- **Structural**: Rejected -- judging single-session achievability, input-guard phrasing, and same-session necessity requires qualitative semantic judgment (`judgment-non-delegable`); blocking by caller name relies on changeable agent identity (`enforcement.md`) and lacks post-instruction failure evidence (escalation rules 5-6). Existing server validation keeping parents open while children remain open stays unchanged, making strict same-session parenting necessary.
- **Process & Post-hoc**: Retained via existing workflow review lenses and session trace / graph reconciliation without adding new review stages or hooks.
- **Enforcement map**: No universal axiom or enforcement mechanism changes, so [`specs/ENFORCEMENT-MAP.md`](../ENFORCEMENT-MAP.md) remains untouched.

## Decision Outcome

Chosen option: **Option 2 ("Clarify and tighten existing task-authoring, parenting, and routing instructions")**, because unclear and conflicting instructions are the root cause and Option 2 resolves the failure class at the lightest effective tier (`instructions`) while serving [`specs/VISION.md`](../VISION.md) (_Planning is the value_, _Simple wins_, _Subtract before adding_, _General, never specific_, _Say what and why, not how_, _Current state only_) and reconciling [ADR-0008](0008-isolate-container-workers-and-compose-their-instructions-before-dispatch.md) and [ADR-0009](0009-search-before-minting-and-file-settled-facts-in-place.md).

Specifically:

1. **One-session bounded jobs**: Task bodies, routine/scheduled prompts, and subagent briefs define a single-session job with an achievable end, never ongoing responsibility for a state; preconditions on inputs are worded as what to judge; longer-term targets live on governing parents cut into session-sized tasks.
2. **Same-session child rule**: Governing parents (enduring components or multi-session initiatives) hold session-sized tasks and follow-on work across sessions. A session-scoped task takes a child task only when that parent task cannot be completed without it in the same session. Follow-on work a task's result calls for goes under the governing parent, linked to the result, never under the task that discovered it.
3. **Custodian routing by surface and boundary**:
   - **Agent definitions & PKB-connected project rules**: `pauli`'s agent definition states that task creation comes to her and carries rules 1 and 2; agents that create tasks route task creation through `pauli`, and `.agents/rules/headless-workers.md` distinguishes PKB-connected sessions (routing follow-up creation through `pauli`) from isolated containers.
   - **Universal skills & workflow templates**: Preserve runtime workflow composition and craft entity abstraction (`ADR-0009`) by naming the graph-custodian role or composed workflow for task creation rather than hardcoding persona names inside universal skills/templates, while `/q`, `/decompose`, `/remember`, `/reify`, and `/craft` enforce rules 1 and 2.
   - **Isolated container workers**: Preserve `ADR-0008`'s two-surface distinction: PKB-less container workers create no tasks and return follow-up candidates in their final output message for the crew and custodian to place under rule 2. `ADR-0008` (routing crew follow-up task creation through the custodian under rule 2), `ADR-0009` (noting the custodian-bound task-creation boundary alongside workflow-governed intake), and affected specs (`specs/enforcement/task-contract.md`, `specs/enforcement/workflow.md`, `specs/agents/reify.md`, `specs/agents/face-ida-triage-and-tracked-requests.md`, `specs/workflows/graph-valuation.md`, `specs/meta/naming-and-decisions.md`, `specs/polecat/spec-partial-work-tight-loop-delivery.md`) are updated in place alongside this decision.

### Consequences

- Good, because completed reviews and single-session jobs close cleanly once their deliverables finish, while multi-session initiatives remain cleanly structured under governing parents.
- Good, because scoping tasks, routines, and briefs to one session prevents perpetual `partial` holds and surfaces misconfigured inputs as explicit findings.
- Good, because centralizing task creation in `pauli` (at agent/project boundaries) and the custodian role (in universal skills/templates) applies rules 1 and 2 without violating isolated-worker constraints or runtime workflow composition.
- Bad, because PKB-connected sessions must route follow-up task creation through `pauli` / the custodian instead of calling `create_task` directly, adding a routing handoff when follow-on work is warranted.
- Bad, because instruction-tier rules depend on agent comprehension rather than structural blocking; compliance must be observed in live runs before any escalation is considered.

### Falsification

This decision is failing if, across observed sessions after deployment, tasks, routine prompts, or subagent briefs continue to assign ongoing state responsibility or frame input guards as session blockers, follow-on work continues to be parented under completed discovery/review tasks, or agents routinely bypass the custodian to create tasks directly.

### Basis in the user's rulings

The user's rulings of 2026-12-03 08:51 Brisbane: "when an agent created the instructions for the dashboard assessment, it wrote confusing instructions that led the agent to think it was responsible for ensuring the state of the dashboard was correct. that's not something it can do in one session ... its job was only to review and launch some fixes, after which its task was done. but another task with a longer term target should be cut into tasks that can be done in one session anyway." and "a child task exists only for the reason above: that it has to be done in the same session to satisfy the parent task. agents should be using pauli to create tasks, and pauli should know that tasks like 'fix x' dont belong as children of the 'review x' task, because 'review x' is complete as soon as the review is completed."

- Rule 1 states the first ruling. It covers routine and scheduled prompts because the instructions in the ruling were a recurring routine's stored prompt. Wording input guards as what to judge is a reading of it: in that case a guard written as a requirement is what made the agent treat a finding as a reason to hold the task open.
- The governing-parent part of rule 2 is a reading of "a longer term target should be cut into tasks that can be done in one session": the target those tasks are cut from is their governing parent. The child rule is the second ruling as worded.
- Rule 3 states "agents should be using pauli to create tasks".

## History

- 2026-12-02: Proposed after unbounded routine/brief phrasing and follow-on child-task creation blocked parent completion across reviewed tasks; effect not measured.
- 2026-12-03: The enforcement map's delivery and leakage check found that a Worker template told isolated workers, which have no knowledge base, to route task creation. It now has them name follow-on work in their report. Agents told to route through `pauli` now halt when she cannot be reached.

---
title: Face-Ida Triage and Tracked-Request Workflow
status: ready
---

# Face-Ida Triage and Tracked-Request Workflow

This specification defines the consolidated workflow and triage contract for the user-facing agent persona ("Face Ida"). It replaces scattered, contradictory instructions regarding in-session handling, delegation, and ask tracking. Under this architecture, the user-facing agent never executes substantive work directly, delegates every request to an internal subagent twin ("Sub-Ida"), and performs an explicit upfront triage decision in clean Argdown prose per `premise-check` evaluating whether an ask can be resolved ad-hoc in-session or requires an asynchronously tracked task. Tracked requests flow exclusively through the standard intake and dispatch pipeline (`/q` -> `/reify` -> `/dispatch`), which reifies repo-scoped epic tasks just before dispatch and sends them to polecat containers that receive the task's instructions as their prompt, ensuring verified results are returned to the user through dedicated delivery tasks assigned to the user-facing agent where channel reporting is required, while retiring ad-hoc task tracking via the legacy tracking command.

## User stories

### US-1 Upfront Triage and Delegation Contract

As a researcher, I want incoming session requests evaluated at intake to classify whether they are ad-hoc in-session queries or asynchronously tracked tasks, so that the non-execution boundary is preserved and work is routed to the appropriate execution surface with explicit, auditable reasons.

- **AC-1.1** Given an incoming user request, when the user-facing agent receives it, then the agent executes no substantive work (no repository searches, file edits, diagnostics, code runs, or multi-step lookups) directly in its main context.
- **AC-1.2** Given an incoming request, when the user-facing agent prepares to delegate, then it makes an explicit triage classification:
  - `ad-hoc in-session`: The request is an immediate clarification, conversational reasoning, or lookup answerable within the active session turn without background workers; in-session knowledge inquiries and lookups route to the custodian (`pauli`) rather than executing ad-hoc without consulting the knowledge route.
  - `tracked task`: The request requires work beyond the immediate turn or session (code modifications, multi-step investigations, background executions, external pull requests, or evaluations).
- **AC-1.3** Given a triage classification, when the user-facing agent delegates to Sub-Ida, then the delegation message is a single clean Argdown-only payload per `ida:premise-check` (no parallel prose summary bolted onto a trailing block) opening with `Ask:` carrying the verbatim, unmodified user prompt (`<message-id>`) and the chosen triage classification (`ad-hoc in-session` or `tracked task`) as a named main conclusion with its roll-up (`<+ [Triage classification]: ...`), followed by an argument block (`# Triage classification` / `<Triage classification>`) whose named premises, standalone rule (`-- ... --`), and named conclusion sit above the full claim statements.

### US-2 Subagent Twin Verification and Execution Routing

As a researcher, I want delegated triage classifications verified against the originating prompt before execution starts, so that misclassified requests are caught and routed correctly without manual intervention.

- **AC-2.1** Given a delegation message from the user-facing agent, when Sub-Ida receives it, then Sub-Ida verifies the triage justification against the verbatim user prompt before starting work:
  - If the request was classified as `ad-hoc in-session` but requires background execution, code changes, or multi-step analysis, Sub-Ida flags the misclassification and escalates it to the tracked task pipeline.
  - If the request was classified as `tracked task` but is a simple query answerable immediately in-session without side effects, Sub-Ida resolves it directly in-session and notes the over-tracking defect.
- **AC-2.2** Given a validated `ad-hoc in-session` request, when executed in session:
  - Then the internal delegate conducts the lookup or analysis in-session and returns a verified report with a standard premise-check argument to the user-facing coordinator;
  - Then pure lookups and questions proceed directly without task creation on the graph and without pull/dump ceremonies (`wf-lookup`);
  - Then Personal Knowledge Base inquiries and graph operations route to the custodian, while general web searches and non-PKB lookups are resolved directly by the internal delegate;
  - Then when in-session execution requires task tracking, strictly one outer task is placed via `pauli` (`/q`) on behalf of the session, downstream delegates never create tasks directly, and only the user-facing coordinator runs the session handover dump sequence.
- **AC-2.3** Given a validated `tracked task` request, when Sub-Ida executes, then Sub-Ida routes the request through the intake (`/q`) and dispatch (`/dispatch`) pipeline. `/q` places repo-scoped tasks on the graph (strictly one per repo, consolidated across open and closed tasks, situated under their governing component or initiative epic with zero leaf `serves` edges while Strategic Value Carriers wire `serves` directly to priced targets). To maintain single-assignee boundaries and ensure headless workers never hold user delivery obligations:
  - Where user channel reporting or interactive delivery is required, `/q` wires a closed-loop terminal delivery task assigned to the user-facing agent (`assignee: ida`, dependent on the worker task or epic) to deliver the completed artifact to the user.
  - The custodian (`pauli`) puts the task on the graph and hands it to `bayard`, who runs `/reify` just before Sub-Ida hands the task to the dispatcher, composing workflows onto a single combined task body as instructions a worker can complete without further knowledge from the PKB.
  - `/dispatch` dispatches the reified repo-scoped epic tasks to polecat containers, which have no plugins and no PKB access and receive the full task as their prompt.
- **AC-2.4** Given a completed subagent report, when the user-facing agent receives it, then the agent runs administrative-law formal compliance review on the face of the record per `premise-check` (zero _de novo_ fact-checking), relays strictly checked conclusions with their qualifiers, applies attention-protection brevity rules (bottom-line first, at most 3 bullets unless detail was requested), and communicates the result or task confirmation to the user.

### US-3 Retirement of Legacy `/mine` Ask Tracking

As a user, I want all tracked requests to flow through the unified intake and reification pipeline instead of the legacy `/mine` ask-tracking command, so that all persistent tasks share uniform graph placement, valuation, and delivery semantics.

- **AC-3.1** Given any user request requiring asynchronous tracking, when captured, then it is routed through the standard intake (`/q`), reification (`/reify`), and dispatch (`/dispatch`) pipeline rather than being filed as an ad-hoc tracked task via `/mine <ask>`.
- **AC-3.2** Given task tracking and sweeping:
  - The `/mine` skill is deleted outright from the repository;
  - Task sweeping is handled by standard truth maintenance (`/reconcile`) and scheduled daily review (`/decide` / `/daily`), which surface delivery tasks assigned to the user-facing agent.

## Design

### 1. Architectural Motivation and Context

Prior to this specification, instructions governing the user-facing agent and related skills contained scattered and contradictory directives:

1. Agent instructions stated that the main context only reviews reports, reads the knowledge base, and talks to the user, but lacked clear criteria for distinguishing in-session execution from asynchronous task dispatch, and did not state that in-session knowledge inquiries and lookups route to the custodian (`pauli`) rather than executing ad-hoc without consulting the knowledge route.
2. Intake and dispatch skill instructions stated that task dispatch was reserved solely for real code changes, conflicting with complex research, multi-repo comparisons, or workflow sweeps that require asynchronous tracking without modifying code.
3. Legacy ask tracking created a parallel, bespoke tracking mechanism (`ida-tracked` tag, `ida_held` status) that bypassed standard graph placement, valuation, and reification.
4. User-facing agents frequently drifted into performing work directly or failed to communicate why a task was being dispatched rather than answered immediately.

This specification consolidates these practices into a single, cohesive workflow governed by upfront triage, inter-agent reasons verification, standard intake reification, and closed-loop delivery.

### 2. Consolidated Triage Contract

When an inbound user message arrives, the user-facing agent executes the following two-phase sequence:

```mermaid
flowchart TD
    UserPrompt["Inbound User Prompt"] --> FaceTriage["Face-Ida Triage Decision<br/>(Ad-hoc in-session vs Tracked task)"]
    FaceTriage --> ConstructPayload["Construct Single Argdown-Only Payload:<br/>Ask (verbatim), Named Main Conclusion + Roll-Up,<br/>and Triage Classification block + claims"]
    ConstructPayload --> DelegateTwin["Delegate to Sub-Ida Twin (ida:ida)"]
    
    DelegateTwin --> TwinCheck{"Twin Verification:<br/>Justification matches prompt?"}
    TwinCheck -- Misclassified --> CorrectRoute["Correct Classification & Log Defect"]
    TwinCheck -- Verified --> ExecuteBranch{"Classification"}
    CorrectRoute --> ExecuteBranch
    
    ExecuteBranch -- "ad-hoc in-session" --> InSessionExec["Execute Lookup / Reasoning / Draft in Session"]
    InSessionExec --> TwinReport["Return Premise-Check Report to Face-Ida"]
    TwinReport --> FaceRelay["Face-Ida Verifies Logic & Communication Rules<br/>--> Relays Answer to User (<= 3 bullets)"]
    
    ExecuteBranch -- "tracked task" --> Pipeline["Standard Tracking Pipeline:<br/>1. /q (Intake, One Task per Repo, ida Delivery Task if needed)<br/>2. /reify (Compose Instructions Just Before Dispatch)<br/>3. /dispatch (Polecat Seeded with the Instructions)"]
    Pipeline --> TaskReport["Return Task ID & Status Report to Face-Ida"]
    TaskReport --> FaceConfirm["Face-Ida Confirms Task ID & Title to User"]
```

#### 2.1 Triage Classification Standard

The triage choice is strictly bounded:

1. **`ad-hoc in-session`**:
   - **Definition**: Any request that can be completely resolved within the immediate turn and session context without launching background workers, modifying code repositories, or running multi-stage analytical sweeps. Pure lookups and questions require no task or dump ceremony (`wf-lookup`); worker dispatch (`/dispatch`) requires no task or dump ceremony (`wf-dispatch`).
   - **Examples**: Direct conversational questions; clarification of requirements; lookups in accessible documentation; summarizing a single note or file; drafting an immediate response.
   - **Execution Surface**: Executed entirely by Sub-Ida in-session. When in-session execution requires task tracking, strictly one outer task is routed through `pauli` as governed by `wf-interactive`; Sub-Ida and downstream delegates never create tasks directly on the graph.

2. **`tracked task`**:
   - **Definition**: Any request that cannot be answered immediately in-session, requires persistent tracking across turns or sessions, modifies repository code or configurations, executes long-running background tasks, or spans multiple sub-tasks.
   - **Examples**: PR reviews and sweeps across multiple repositories; building or refactoring tools; comparing CI test suites; generating complex analytical datasets; any multi-file code change.
   - **Execution Surface**: Handled by Sub-Ida via `/q` -> `/reify` -> `/dispatch` (dispatching to polecats seeded with the full reified task).

#### 2.2 Delegation Payload Format

The delegation message from Face Ida to Sub-Ida is a single clean Argdown-only payload per `ida:premise-check` (never a parallel prose summary bolted onto a trailing block, and never wrapped in a monolithic `argdown` code fence), opening with the verbatim unmodified user prompt and chosen route followed by a non-circular triage argument:

```argdown
Ask: (<message-id>) <verbatim, unmodified user prompt>

[Route <message-id>]: Route <message-id> as <ad-hoc in-session | tracked task>.
  <+ [Triage classification]: <message-id> routes as <ad-hoc in-session | tracked task>.

# Triage classification

<Triage classification>

(1) [Prompt asks for concrete work]
(2) [Execution surface required]
-- Work requiring repository mutations, background execution, or multi-stage verification cannot complete safely inside one conversational turn and belongs in the persistent task pipeline (`tracked task`), whereas a self-contained single-turn lookup with no external side effects resolves directly in-session (`ad-hoc in-session`). Hidden dependencies or narrower scope constraints could flip the required surface, so Sub-Ida audits this classification against the verbatim ask before acting. --
(3) [Triage classification]

[Prompt asks for concrete work]: The verbatim user prompt (<message-id>) asks to <concrete requested work, e.g., modify repository files and open a PR | answer an immediate lookup from accessible docs>.

[Execution surface required]: Fulfilling that ask requires <multi-file repository mutations and background verification | only an in-turn lookup with zero repository side effects>.
```

#### 2.3 Sub-Ida Twin Verification

Upon receiving the delegation message, Sub-Ida (`ida:ida`):

1. Reads the referent prompt and evaluates whether Face Ida's classification holds under the triage criteria.
2. If verified, executes the designated pathway (ad-hoc in-session execution without child task creation, or `/q` -> `/dispatch` for tracked tasks). Pure lookups and questions proceed without task creation or pull/dump ceremonies (`wf-lookup`).
3. If defective (e.g. Face Ida attempted to run a complex PR sweep ad-hoc in-session, or created a tracked task for a trivial conversational question):
   - Corrects the routing to the appropriate pathway;
   - Records the defect in the return Argdown report under `premise-check`.

### 3. Tracked Request Lifecycle and Closed-Loop Delivery

Tracked requests flow through the `/q` -> `/reify` -> `/dispatch` pipeline. Triage, capture, and reification all happen on the framework (`ida`) side, because the polecat container has no plugins and no PKB access:

1. **Intake (`/q`)**:
   Sub-Ida routes task capture through `pauli` (`/q`) onto the strategic task graph under the governing component or initiative parent, enforcing single-session bounded jobs, the same-session child-task rule, the one-task-per-repo rule, and mandatory consolidation search (`include_done: true`), with zero leaf `serves` edges on child tasks (reserving `serves -> target` links for Strategic Value Carriers). To enforce the **Dropped Means Not Delivered** invariant within the single-assignee task model:
   - Headless workers cannot hold user delivery obligations.
   - Where user channel reporting is required, `/q` ensures an explicit delivery task node assigned to the user-facing agent (`assignee: ida`, `needs: [<worker-tasks>]`) exists.
2. **Reification (`/reify`)**:
   Just before dispatch, the custodian (`pauli`) puts the task on the graph and hands it to `bayard`, who composes workflows from the 3-tier template library onto a single combined task body by default, written as instructions the worker can complete without further knowledge from the PKB.
3. **Dispatch (`/dispatch`)**:
   Sub-Ida dispatches ready, reified repo-scoped epic tasks to polecat containers calibrated to task complexity and importance, each seeded with the full task as the prompt.
4. **Container Execution**:
   Inside the isolated container the worker runs no `/pull`, `/reify`, or `/dump`, claims nothing, and writes no task status. It follows its instructions in its one repository with incremental `git push` checkpoints and delivers pull requests and artifacts; as the container is reaped, the polecat service writes the completed task to the PKB.
5. **Delivery to User**:
   When the working task completes, any dependent return task assigned to `ida` becomes unblocked. The user-facing agent (or scheduled daily triage) processes the result, checks the premise, and communicates the deliverable to the user on the originating channel.

### 4. Retirement and Deletion of `/mine`

1. **Unified Intake Over Dedicated Tracking**:
   User requests requiring persistent tracking are processed exclusively through the unified `/q` -> `/reify` -> `/dispatch` pipeline, with explicit return-to-user tasks assigned to `ida` where channel delivery is required.
2. **Supersession of Bare Sweeps**:
   The bare sweep form (`/mine` without arguments), which previously scanned for `ida-tracked` tags and unparented tasks, is superseded by standard truth maintenance (`/reconcile`) and scheduled daily note triage (`/decide` and `/daily`). Because all tracked asks now carry explicit return-to-user tasks assigned to `ida`, they are naturally surfaced during regular reconciliation passes without requiring a dedicated tracking tag or separate CLI command.
3. **Outright Deletion**:
   Per the current-state-only rule, the `/mine` skill is deleted outright rather than retained in a deprecated state.

## Regulatory Experiment Record

- **Hypothesis:** Requiring the user-facing agent to perform explicit upfront triage (`ad-hoc in-session` vs `tracked task` supported by a Toulmin Argdown reasons block), delegate all substantive work to Sub-Ida, verify the triage justification before execution, and route tracked requests through `/q` -> `/reify` -> `/dispatch` with dedicated return-to-user delivery tasks assigned to `ida` (retiring `/mine <ask>`) will eliminate dropped user requests, maintain the non-execution boundary, and provide uniform graph valuation without parallel ad-hoc tracking tags.
- **What moved:**
  - Deleted legacy `/mine` skill outright; task sweeping handled via `/reconcile` and daily review (`/decide`, `/daily`).
  - Replaced ambiguous ask routing in `plugins/ida/agents/ida.md` with the consolidated Face-Ida triage contract (ad-hoc vs tracked classification, Toulmin Argdown reasons block, Sub-Ida twin verification).
  - Explicitly specified closed-loop delivery tasks (`assignee: ida`) for tracked user requests in `plugins/ida/skills/reify/SKILL.md` and `specs/agents/face-ida-triage-and-tracked-requests.md`.
  - Updated affected row coordinates in `specs/ENFORCEMENT-MAP.md`.
- **On what evidence:** User directive on 2026-10-29 (Telegram msg 719): "you know where we have instructions that ida can't do substantive work and must delegate to a sub-ida? i want a revision that clarifies and consolidates workflows for the ida facing the user: yes, everything goes to sub-ida; but before that, ida face makes a decision about whether the task is simple enough to run ad-hoc in-session or needs a tracked task. This replaces the /mine practice of requiring face idas to track user requests; instead, user requests that need tracking (anything that can't be answered immediately from within the session) go through the /q, /reify, /dispatch process, with either a top-level task (if there are child tasks) or a child task assigned to ida to return the result to the user. Ida twin (subagent ida) will have to check the face ida's justification for her choice against my actual prompt in the delegation message, which must carry a reasons block like every other delegation and response message between agents."
- **Observation / What will show it worked:**
  - User-facing Ida never executes substantive work (lookups, file edits, diagnostics, PR sweeps) directly in main context.
  - Every inbound user request is triaged with an explicit classification and Toulmin Argdown reasons block in the delegation payload to Sub-Ida.
  - Sub-Ida verifies the triage justification against the verbatim prompt, catching and correcting misclassifications before executing.
  - Tracked tasks flow through `/q` -> `/dispatch` and include explicit delivery tasks assigned to `ida` where channel return is required.
  - Zero instructions direct Face-Ida to track user requests via `/mine <ask>`.
- **Kill / Escalation Criteria:** If user-facing agents continue to execute substantive work in the main session or omit reasons blocks in delegations, escalate to Level 3 JIT injection reminders on `UserPromptSubmit` or Level 4 structural tool restrictions. If delivery tasks fail to be created during reification, add a graph invariant check in `/reify`.

## Open questions

None. The design resolves the trade-offs identified in the originating directive, establishing unambiguous boundaries between in-session reasoning and durable asynchronous tracking.

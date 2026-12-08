---
name: q
type: command
description: Capture natural-language asks and situate them on the task graph as repo-scoped tasks under governing component or initiative parents, wire value-chain links on Strategic Value Carriers, and consolidate similar work. Use for strategic intake, task capture, and situating new asks. Exclude starting worker execution on queued tasks or expanding an objective into sub-objectives.
allowed-tools: [Skill, mcp__services__*]
---

# /q -- Strategic Intake & Graph Placement

Situate natural-language asks on the task graph: parented, connected, and valued at intake. When the composed workflow tracks durable deliverables as tasks, use the task pipeline; let the composed workflow decide whether tasks are opened and where plans, designs, and deliverables live. Answer in-turn questions and lookups directly without queueing tasks.

## 1. Search and Consolidate

1. **Intake preparation**: Intake and related-work search run with the verbatim ask and source identifiers; avoid pre-delegation lookups or bundled sweep work when handing intake to the graph-maintenance role.
2. **Search existing graph**: Search open and closed tasks (`include_done: true`) plus related targets before minting any task.
3. **Evaluate outcome**:
   - _Consolidate or resume_: Extend an open or in-progress task covering the topic or repository scope rather than creating a duplicate.
   - _Reopen or close_: Reopen a closed task needing follow-up (`queued` for directed work, or `ready` only when held at an external or explicit user-reserved boundary). If the deliverable already shipped and the user is informed, mark tracking and work tasks `done` rather than holding them open to verify user installation or deployment.
   - _Mint a new task_: Create a task (`type: "task"`, never `type: "epic"`) parented under its governing enduring component parent (`status: "ready"`, weighted via `serves` to `type: target`) or multi-session initiative (`parent: <parent_id>`) with zero leaf `serves` edges. Never mint a new task that adds no concrete deliverable or decision beyond existing nodes (such as a bare list line or a request to open a chat thread); attach to an existing node or skip capture.
     - Place session-sized tasks and follow-on work under their governing parent (component or initiative); parent a child task under a session-scoped task only when that parent cannot be completed without it in the same session. Place follow-on work a task's result calls for (such as a fix found by a review) under the governing parent linked to the result (`needs` or pointer), never under the task that found it, and never create notes or other non-task node types under a task (link them via `[[wikilink]]` or `source` instead).
     - If an architectural subsystem lacks a component parent, create and weight it first; parent minor isolated tweaks under the project's general infrastructure parent with zero leaf `serves` edges.
     - Do groundwork first (PKB, then live repository host and traces): set `status: "queued"` for ready agent work, reserve `ready`/`inbox` for held or blocked items, and set `status: "review"` (`assignee: "user"`) only after groundwork and a reasoned recommendation are recorded and an invariant boundary or explicitly user-reserved pre-action hold remains.
4. **Workflow-directed delivery**: When the composed workflow requires reporting results back on a channel, add a dependent delivery task under the governing parent (`needs: [<repo-task-id>]`, zero `serves` edges) as the workflow specifies. Executor responsibility ends once the task's own deliverables are shipped.

## 2. Multi-Repository Scoping

When an ask spans multiple repositories, create strictly one repo-scoped task (`type: "task"`, `project` set per repo) under the shared governing parent (`parent: <parent_id>`) with zero leaf `serves` edges, sequencing repos via `needs`. One task per repository governs isolated container execution, while strategic valuation (`serves`) stays exclusively on the shared parent.

## 3. Value-Chain Links & Metadata

- **Affordable loss**: Flag commitments whose prospective downside violates affordable loss as a priority ask for the user rather than admitting them.
- **Three-Purpose Taxonomy**:
  - `serves`: Points strictly to priced `type: target` nodes (never task-to-task), authored exclusively on Strategic Value Carriers (enduring component parents, multi-session initiatives, or freestanding major external deliverables).
    - Price holistically (`quantum`, `probability`, `effect: helps|harms`, `justification`, `set_by: agent-proposed`); child tasks carry zero `serves` edges and inherit worth via `parent` or `needs`.
  - `needs`: Boolean execution dependency from dependent to prerequisite (no `quantum` or `probability`).
  - Body wikilinks: Record contextual citations and pointers exclusively as markdown wikilinks under `## Context` or `## Pointers` (never duplicate them as formal frontmatter edges).
- **Hubs, ideas, opportunities**: Link foundational capability investments directly to capital stock targets; leave bare ideas without invented links; tag unagreed offers as `classification: opportunity`.
- **Dates & effort**: Record dates as `due` with `deadline_class` (`fake` default, `soft` if accepted, `hard` if explicitly hard or published real-loss; never from urgency). Record `effort` when stated or known.
- **Groundwork & decisions**: User direction to perform, settle, or deliver work (including outcome-review phrasing) authorizes execution, route choices, and delivery (`status: "queued"` for concrete agent steps) rather than creating held goals or `status: "review"` tasks.
  - Settle unknowns before filing; reserve pre-action holds or `status: "review"` (`assignee: "user"`) strictly for completed-groundwork items hitting an invariant boundary (external audience, unruled merge, unbounded cost) or an explicitly user-reserved hold/choice.
  - Keep competing options inside one scoping task or ADR until chosen, reifying only the chosen route under the governing parent (linked via `needs` from the scoping task where separate) at `status: "queued"`, and model unknowns as `classification: probe` (`needs: [<probe_task_id>]`).
  - Never write `intent`, `severity`, `stakeholder`, target worth, `set_by: user`, `supports`, `soft_depends_on`, `supersedes`, stored `alternative`/`settles` edges, or leaf `serves` edges.

## 4. Headless Intake (Email, Mobile Capture)

1. **Prepare sources**: Read full message/thread bodies, non-banner attachments, and reachable links (note unreachable access boundaries plainly; resolve voice homophones). Never mint user tasks to read, open, or check a source. Scale external lookups to stakes (zero web lookups for obvious boilerplate) and never leak private source or PKB details into external queries.
2. **Classify obligation**:
   - `noise` (automated notices, newsletters, CC copies, unsolicited template outreach): `delete`; create zero tasks.
   - `reference` / FYI: Update an existing blocking task or topic note (`update_body`); create zero user tasks.
   - `opportunity` / unagreed offer: Prepare one decision record (`status: "review"`, `assignee: "user"`, `classification: "opportunity"`, `deadline_class: "fake"` unless accepted) in the private PKB carrying:
     - **summary**: plain-language summary of the ask and concrete response mechanism;
     - **plan fit**: PKB goals or targets it serves or competes with;
     - **people context**: who the people mentioned are, sourced from the PKB, the source, or scrubbed public lookups;
     - **quality judgement**: a sourced judgement of whether the opportunity is worthwhile;
     - **options**: bold options inside the single body (`[Recommended]` rationale, internal-only draft reply (never auto-sent) where helpful, decline option).
   - `action` / accepted commitment: Queue agent groundwork (`queued`) or stage an internal-only draft reply (never auto-sent).
3. **Route captures**: Fold duplicates into existing tasks (`update_body` then `delete`), convert in place via `convert_document(id=<capture-id>, type="task", status="ready"|"inbox")` then `update_task`/`update_body`, synthesize into a canonical note (`update_body` or `create(type="knowledge")`) before deleting, or `delete` discards. Leave uncertain captures untouched for workflow-directed handling.
4. **Record dispositions**: Return an explicit disposition for every candidate item (`task added`, `existing task updated`, or `no task`) with its source ID, destination ID when written, and a one-line reason in the workflow output.

## 5. Task Body & Output

- **Title**: Concise verb-led imperative (e.g., `Implement X`).
- **Body**: Restate terse asks faithfully by meaning and distinctions, preserving directed authorization; keep exact user words with message IDs only in `## Ask` as the immutable referent and leave unresolved ambiguity open.
  - Scope every task body (and any routine or scheduled prompt) to a job one agent finishes in one session with its end stated, never ongoing responsibility for keeping a state correct. Word any guard or precondition on inputs as what to inspect and judge (reporting gaps as findings) rather than external state the worker must make true, and cut longer-term targets into session-sized tasks under a governing parent.
  - Bound `Goal`, `Acceptance`, and deliverables strictly to outcomes the assigned worker delivers and checks before releasing `done`, excluding external post-exit acts (review, CI, PR merge, host deployment, user approval) unless that stage itself is the task's authorized scope.
  - Reference only durable or committed inputs and deliverables (never ephemeral `scratch` or local-only container paths).
- **Output**: Return captured `[TASK-ID]`, `[TASK-TITLE]`, and parent (`[PARENT-ID]: [PARENT-TITLE]`) as `- Captured [TASK-ID] - [TASK-TITLE] (under [PARENT-ID]: [PARENT-TITLE])`.

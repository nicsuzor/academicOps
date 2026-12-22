---
name: decompose
description: Expand one situated objective into an abstract graph of sub-objectives, decision branches, implied prerequisites, and alternate paths, each a node bound to no executor. Use as soon as an objective is on the graph, so other objectives' tasks can intersect with its parts. Exclude direction across the whole graph or binding one node to an executor and workflow.
---

# /decompose -- Expand an objective into an abstract graph

**Object: one objective.** Produce its sub-objectives, forks, and probes with their edges: nodes stating what must become true, bound to no executor, workflow, or repository plan file. Decompose early so other objectives can intersect with these parts; expand only as far as reliable inference reaches and stop at the first unknown.

State what needs doing, never how. Decompose reads and runs nothing; what the record cannot settle becomes a probe on the graph.

## Workflow

1. **Reconnaissance**: Read the artefacts and search the graph for how the relevant domain or system already works.
   - Check strategic fit upfront: confirm the objective asks the right question against PKB truth, standing rules, and delegated authority; halt and report if it conflicts with a standing rule or agreed decision.
   - List what is settled before naming any unknown; settled facts and answered questions are not nodes or probes.
   - Record each load-bearing premise (whose falsity would change which nodes or forks exist), what settled it, and what it showed; halt and report if any load-bearing premise is false.
   - Verify every pointer between artefacts and the graph both ways; any broken pointer is a finding.
2. **Ground in existing means**:
   - Pull the stage skeleton for this class of work from the workflow template library at stage depth, keeping the **parent backbone workflow** (end-to-end objective stages) distinct from **child leaf workflows** (individual stage executions). Place the objective against each stage (met, partly met, or open); any stage requiring a choice (method, frame, venue) becomes a fork, never a pre-chosen step.
   - **Reverse Reify on mid-flight objectives**: Audit each upstream backbone stage's substantive invariants against existing durable artifacts rather than treating an ad-hoc draft as meeting upstream stages. Add open prerequisite nodes for unmet upstream invariants before downstream nodes, and link already-completed artifacts under `## Pointers` without minting retroactive closed stub nodes.
   - **Capabilities**: For each component, name required tools, services, data, and credentials and check the record. Ground on recorded working capabilities; add a prerequisite node when absent or refused everywhere; mint a probe wired via `needs: [<probe_id>]` when unrecorded (writing its finding back as a capability record).
3. **Expand within reliable inference**:
   - **Objective altitude**: Keep nodes at objective level bounded to shipping the deliverable and informing the user -- never mechanisms, tool-flag probes, or post-release user installation.
   - **Candidate options & stop-at-fork rule**: Keep competing candidate options and evaluation criteria inside the scoping task or ADR body until chosen; when chosen, carry forward only the selected option under the governing parent (linked via `needs` from the scoping task where separate). Separate decision points from validation nodes. Stop expansion on the dependent branch at unresolved unknowns, decision forks, external waits, or reserved-action gates (`exercise-authority`), while non-dependent branches continue: never create nodes for waiting on replies/access/approval, "present reviewed plan for decision" placeholders, or post-fork work before the fork settles. Record any reserved decision on the node preparing or hitting the gate (or on the governing parent when stopped before any child runs).
4. **Resolve unknowns**:
   - **Decide**: Choose the obvious path and record the rationale in one bullet.
   - **Defer**: Mint an empirical probe task (`classification: probe`) and wire dependent nodes via `needs: [<probe_id>]`.
   - **Surface**: When interactive with the user, surface forks one per turn strictly when the user explicitly reserved that choice prior to action (or an unapproved invariant boundary applies); where directed work delegates or implies the choice, evaluate alternatives and select the recommended branch directly without holding downstream work. Carry forward only the selected branch under the governing parent (`needs` for downstream tasks).
5. **Collapse and merge before minting**:
   - **Collapse to session units**: Cut longer-term targets into session-sized job nodes under the governing parent, each stating an achievable single-session end rather than ongoing state responsibility. Fold steps one worker finishes in one session on one surface (same repository, branch, and privilege boundary) into checklist subtasks inside one node; split only across distinct repositories, privilege or host boundaries, author versus independent reviewer, empirical `probe` blockers, or multi-session scope.
   - **Merge into existing work**: Search the graph (`done` tasks and templates included) and extend overlapping nodes instead of minting siblings. Trim candidates overlapping completed work to what remains unanswered, linking context with `[[wikilinks]]` or durable URLs under `## Pointers`; mint nothing if nothing remains and never mint retroactive closed stubs for already-finished work. A node's first execution belongs to that node.
6. **Wire the graph**: Use verb-led titles (`Implement X`), no personal names, and slugged IDs (`<slug>`):
   - **Hierarchy (`parent` / `addSubIssue`)**: For personal work, academic research (including research-software deliverables linked to papers or grants), and principal-owned constitutional/axiom or workflow-doctrine design tasks, place session-sized tasks under a governing PKB component or initiative parent. For software-repository implementation work, place issues under an epic issue on the owning repository (staging cross-cutting or pre-approval deliberations in a private repository before minting scrubbed public issues per `data-boundaries`) via native GraphQL `addSubIssue`. Create a child task under a session-scoped task only when that parent cannot be completed without it in the same session; put follow-on work a task's result calls for under the governing parent linked to the result. Never place notes or other non-task nodes under a task, and add no redundant descendant edges.
   - **Prerequisites & valuation (`needs` / `addBlockedBy`, `serves`)**: Wire execution prerequisites via `needs: [<task_id>]` (PKB) or GraphQL `addBlockedBy` (GitHub Issues) and a convergence node where forks rejoin. Keep zero `serves` edges on decomposed PKB children (`serves` stays exclusively on the parent Strategic Value Carrier pointing strictly to `type: target` nodes), and place contextual citations under `## Pointers`.
7. **Write or redraw the plan view and review before materializing**:
   - Read [references/plan-view.md](references/plan-view.md) and write or redraw the `## Plan` section at the objective's target destination (replacing any earlier one in full), showing planned process and structural dependencies only (no status, assignee, progress, or metrics). Include the optional record layer described there only when reviewing a plan that has started executing.
   - Before materializing any new nodes on the PKB or GitHub Issues, obtain one independent in-session review of the assembled task plan and `## Plan` view (never as a tracked task itself): verify tracker/privacy boundary, parent and unmet Reverse Reify stages (zero retroactive closed stubs), same-session consolidation, and actionable stopping at forks. Revise until the review passes.

## Output Contract

Report to the calling agent, in plain prose: the parent expanded and how many components, forks and probes it now has (and how many candidates were collapsed or merged); each premise and whether it held, failed or became a probe; each needed capability and whether an executor has it; where the plan view was written; the nodes minted and the existing nodes merged into, with IDs; and any blocker that halted the work.

## Constraints

- Abstract outcomes only; no execution methods, mechanisms, or scripts.
- Bind no node to an executor or workflow and write no acceptance criteria.

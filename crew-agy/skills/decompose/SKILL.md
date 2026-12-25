---
name: decompose
description: Expand one situated objective into an abstract graph of sub-objectives, decision branches, implied prerequisites, and alternate paths, each an abstract node describing what must become true. Use as soon as an objective is on the graph, so other objectives' tasks can intersect with its parts. Exclude direction across the whole graph or composing a node's workflow (use the workflow-composition skill).
---

# /decompose -- Expand an objective into an abstract graph

**Object: one objective.** Produce its sub-objectives, forks, and probes with their edges: nodes stating abstract outcomes (what must become true), leaving executor assignment, workflow composition, acceptance criteria, execution methods, scripts, and repository plan files to placement and composition. Decompose early so other objectives can intersect with these parts; expand only as far as reliable inference reaches and stop at the first unknown.

State what needs doing, never how. Decompose runs nothing; what the record cannot settle becomes a probe on the graph.

## Workflow

1. **Reconnaissance**: Read the artefacts and search the graph for how the relevant domain or system already works.
   - Check strategic fit upfront: confirm the objective asks the right question against knowledge-base truth, standing rules, and delegated authority; halt and report if it conflicts with a standing rule or agreed decision.
   - List what is settled before naming any unknown; settled facts and answered questions are not nodes or probes.
   - Record each load-bearing premise (whose falsity would change which nodes or forks exist), what settled it, and what it showed; halt and report if any load-bearing premise is false.
   - Verify every pointer between artefacts and the graph both ways; any broken pointer is a finding.
2. **Ground in existing means**:
   - Pull the stage skeleton for this class of work from the workflow template library at stage depth, keeping the **parent backbone workflow** (end-to-end objective stages) distinct from **child leaf workflows** (individual stage executions). Place the objective against each stage (met, partly met, or open); any stage requiring a choice (method, frame, venue) becomes a fork, never a pre-chosen step.
   - **Reverse Reify on mid-flight objectives**: Audit upstream backbone stages per the task-intake mid-flight rule, adding open prerequisite nodes for unmet invariants before downstream nodes.
   - **Capabilities**: For each component, name required tools, services, data, and credentials and check the record. Ground on recorded working capabilities; add a prerequisite node when absent or refused everywhere; mint a probe linked by a prerequisite edge when unrecorded (writing its finding back as a capability record).
3. **Expand within reliable inference**:
   - **Objective altitude**: Keep nodes at objective level bounded to shipping the deliverable and informing the user -- never mechanisms, tool-flag probes, or post-release user installation.
   - **Candidate options & stop-at-fork rule**: Keep competing candidate options and evaluation criteria inside the scoping task or ADR body until chosen; when chosen, carry forward only the selected option under the governing parent (linked by a prerequisite edge from the scoping task where separate). Separate decision points from validation nodes, and stop dependent branches at forks per the task-intake stop-at-fork rule.
4. **Resolve unknowns**:
   - **Decide**: Choose the obvious path and record the rationale in one bullet.
   - **Defer**: Mint an empirical probe task and link dependent nodes to it with prerequisite edges.
   - **Surface**: When interactive with the user, surface forks one per turn when the user or a standing rule reserves that choice (or an unapproved invariant boundary applies), stopping the dependent branch per the task-intake stop-at-fork rule; where directed work delegates or implies the choice, evaluate alternatives and select the recommended branch directly without holding downstream work. Carry forward only the selected branch under the governing parent (linking downstream tasks with prerequisite edges).
5. **Collapse and merge before minting**:
   - **Collapse to session units**: Cut longer-term targets into session-sized job nodes under the governing parent, each stating an achievable single-session end rather than ongoing state responsibility, consolidated per the task-intake single-session rule.
   - **Merge into existing work**: Search the graph (`done` tasks and templates included) and extend overlapping nodes instead of minting siblings. Trim candidates overlapping completed work to what remains unanswered, linking context with knowledge-base links or durable URLs under `## Pointers`; mint only remaining open work (skipping already-finished work instead of creating retroactive closed stubs). A node's first execution belongs to that node.
6. **Wire the graph**: Use verb-led titles (`Implement X`), no personal names, and slugged IDs (`<slug>`) on trackers that use slug IDs:
   - **Hierarchy**: Place nodes on the tracker and under the parent the task-intake routing rules assign them to. When the agent that briefed you says it coordinates the other crew agents and sends goal and acceptance criteria it locked against the user's words, carry them onto the placed nodes as written (with the user's words and quoted approvals and limits in `## Context`) and report any conflict your searches find with them to the agent that briefed you. Create a child task under a session-scoped task only when that parent cannot be completed without it in the same session; put follow-on work a task's result calls for under the governing parent linked to the result. Keep task children strictly to task nodes (linking notes and other non-task records under `## Pointers`) and keep hierarchy edges minimal (attaching each child only to its immediate parent).
   - **Prerequisites & valuation**: Personal, academic, and audit work lives in the knowledge-base task tracker, while software-repository work lives in the owning repository's issue tracker (single write path per tracker, because their native edge APIs differ). Link execution prerequisites using the active tracker's native blocking/prerequisite edge (following that tracker's guide for exact field or mutation syntax), with a convergence node where forks rejoin. Attach strategic-goal links on the governing parent objective (pointing to target nodes) rather than repeating them on decomposed children, and place contextual citations under `## Pointers`.
7. **Write or redraw the plan view and review before materializing**:
   - Read [references/plan-view.md](references/plan-view.md) and write or redraw the `## Plan` section at the objective's target destination (replacing any earlier one in full), showing planned process and structural dependencies only (no status, assignee, progress, or metrics). Include the optional record layer described there only when reviewing a plan that has started executing.
   - Before materializing a batch of new nodes, run the task-intake pre-mint independent in-session plan review on the assembled plan and `## Plan` view, and revise until it passes.

## Output Contract

Report to the calling agent, in plain prose: the parent expanded and how many components, forks and probes it now has (and how many candidates were collapsed or merged); each premise and whether it held, failed or became a probe; each needed capability and whether an executor has it; where the plan view was written; the nodes minted and the existing nodes merged into, with IDs, naming each minted node as needing its steps composed before dispatch; and any blocker that halted the work.

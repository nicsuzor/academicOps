---
name: decompose
type: command
description: Expand one situated objective into an abstract graph of sub-objectives, decision branches, implied prerequisites, and alternate paths, each a node bound to no executor. Use as soon as an objective is on the graph, so other objectives' tasks can intersect with its parts. Exclude direction across the whole graph or binding one node to an executor and workflow.
---

# /decompose -- Expand an objective into an abstract graph

**Object: one objective.** Produce its sub-objectives, forks, and probes with their edges: nodes stating what must become true, bound to no executor, workflow, or repository plan file. Decompose early so other objectives can intersect with these parts; expand only as far as reliable inference reaches and stop at the first unknown.

State what needs doing, never how. Decompose reads and runs nothing; what the record cannot settle becomes a probe on the graph.

## Workflow

1. **Reconnaissance**: Read the artefacts and search the graph for how the relevant domain or system already works.
   - List what is settled before naming any unknown; settled facts and answered questions are not nodes or probes.
   - Record each load-bearing premise (whose falsity would change which nodes or forks exist), what settled it, and what it showed; halt and report if any load-bearing premise is false.
   - Verify every pointer between artefacts and the graph both ways; any broken pointer is a finding.
2. **Ground in existing means**:
   - Pull the stage skeleton for this class of work from the workflow template library (`/library list`) at stage depth. Place the objective against each stage (met, partly met, or open); any stage requiring a choice (method, frame, venue) becomes a fork, never a pre-chosen step.
   - **Capabilities**: For each component, name required tools, services, data, and credentials and check the record. Ground on recorded working capabilities; add a prerequisite node when absent or refused everywhere; mint a probe wired via `needs: [<probe_id>]` when unrecorded (writing its finding back as a capability record). Defer executor assignment to workflow composition.
3. **Expand within reliable inference**:
   - **Objective altitude**: Keep nodes at objective level bounded to shipping the deliverable and informing the user -- never mechanisms, tool-flag probes, or post-release user installation.
   - **Candidate options & stop rule**: Keep competing candidate options and evaluation criteria inside the scoping task or ADR body until chosen; when chosen, carry forward only the selected option under the governing parent (linked via `needs` from the scoping task where separate). Separate decision points from validation nodes. Stop modelling where the next step depends on an unresolved unknown.
4. **Resolve unknowns**:
   - **Decide**: Choose the obvious path and record the rationale in one bullet.
   - **Defer**: Mint an empirical probe task (`classification: probe`) and wire dependent nodes via `needs: [<probe_id>]`.
   - **Surface**: When interactive with the user, surface forks one per turn strictly when the user explicitly reserved that choice prior to action (or an invariant boundary applies); where directed work delegates or implies the choice, evaluate alternatives and select the recommended branch directly without holding downstream work. Reify only the selected branch under the governing parent (`needs` for downstream tasks).
5. **Collapse and merge before minting**:
   - **Collapse to session units**: Cut longer-term targets into session-sized job nodes under the governing parent, each stating an achievable single-session end rather than ongoing state responsibility; combine two components one worker would execute in one session against the same material into one node, unless the composed workflow separates them, they wait on external approval, or choosing one alters the other.
   - **Merge into existing work**: Search the graph (`done` tasks and templates included) and extend overlapping nodes instead of minting siblings. Trim candidates overlapping completed work to what remains unanswered, linking context with `[[wikilinks]]` under `## Pointers`; mint nothing if nothing remains. A node's first execution belongs to that node.
6. **Wire the graph**: Use verb-led titles (`Implement X`), no personal names, and slugged IDs (`<slug>`):
   - **Hierarchy (`parent`)**: Place session-sized tasks under a governing component or initiative parent. Create a child task under a session-scoped task only when that parent cannot be completed without it in the same session; put follow-on work a task's result calls for under the governing parent linked to the result. Never place notes or other non-task nodes under a task, and add no redundant descendant edges.
   - **Prerequisites & valuation (`needs`, `serves`)**: Wire execution prerequisites via `needs: [<task_id>]` and a convergence node where forks rejoin. Keep zero `serves` edges on decomposed children (`serves` stays exclusively on the parent Strategic Value Carrier pointing strictly to `type: target` nodes), and place contextual citations as `[[wikilinks]]` under `## Pointers`.
7. **Write or redraw the plan view**:
   - Select the user-named `plan-view` template, or discover the single `plan-view`-tagged template with `default: true` (halt loudly if missing, untagged, or ambiguous; never hardcode template IDs).
   - Write or update the plan view at the destination specified by the composed workflow (for example, `## Plan` on the objective's top-level task) with the stage strip, Mermaid dependency flowchart, workflow template colour legend, and descendant summary table -- showing planned process and structural dependencies only (no status, assignee, progress, or metrics).

## Output Contract

Return these fields to calling agents:

- Expanded `[PARENT-ID]` counts (`N` components, `F` forks, `P` probes; `C` collapsed, `M` merged)
- Premises (`<premise> -- held | false | probe TASK-ID`) and unresolved pointers (`<list | none>`)
- Capabilities (`<need> -- recorded on <executor> | absent | probe TASK-ID`)
- Plan view status (`written | redrawn at <destination> via <template-slug>`)
- Minted nodes (`[TASK-ID] - [TITLE] (fork | probe | -)`) and merged candidates (`[EXISTING-ID]: <candidate> (collapsed | overlap | first run)`)
- Halted blocker (`<unresolved blocker>`, if applicable)

## Constraints

- Abstract outcomes only; no execution methods, mechanisms, or scripts.
- Bind no node to an executor or workflow and write no acceptance criteria (deferred to workflow composition).

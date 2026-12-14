---
name: reify
description: Owned by bayard. Bind a situated node or directive to its executor and composed workflow on a combined task body, or return ordered steps for an in-session ask. Use before worker execution, during in-session execution, or on planning requests. Exclude expanding objectives into sub-objectives or starting workers on written tasks.
---

# /reify -- Compose Dispatchable Workflow

Owned by `bayard`. Bind one situated node or directive to an executor class and current workflow templates before worker execution, during in-session execution, or on a planning request. Given a parent container, reify only children ready to run. Write nothing to the graph until placement and composition pass; in-session work writes nothing to the graph.

## In-session ask

For an ask that will run now and is not a tracked task: list template names and descriptions from every source in the order of section 2 (local folder first, never skipped), pick the ones that fit, read only those, and return their steps in order, each naming the evidence it leaves. Write nothing to the graph. Stop; the rest of this skill is for tracked tasks.

## 0. Verify Placement

When targeting a tracked task on the graph (rather than an untracked in-session brief), situate unplaced tasks via the graph-custodian role under an active governing parent (`type: "task"`, never `type: "epic"`) wired per the Three-Purpose Taxonomy before workflow composition.

## 1. Search Existing Graph

For tracked tasks, search open and completed tasks before composing and cite search findings: update existing matching tasks instead of duplicating, continue unfinished matches, and wire `needs` for unfinished prerequisites.

## 2. Compose Workflows

- **Compose the least that serves the ask**: Fast, small tasks are the default. Select only the templates the task's class needs and write only the steps the ask and those templates require. Never add an unrequested step, stage, check, test, review, approval, sign-off, summary, or delivery "for safety": the composed workflow decides what review, verification, delivery, and execution handoff apply.
- **Process scales with risk**: Choose delivery and review from the risk of the repository and the change, as review effort scales to stakes. A small, easily undone change in a repository no outside audience sees takes the short path its own rules allow (edit, run its checks, commit to the default branch where it permits that), with no pull request, review task, or reviewer. Add a pull request or independent review only where the risk calls for it: executable code with consequences, a large or hard-to-undo change, an outside audience, or a rule that names one. A merge ruling says who may merge without the user; it never requires a pull request or review.
- **Single-skill fast-path**: When a task's sole work is `invoke /<skill>`, skip template resolution and report ready.
- **Load order & fast lookup**: Fetch template names and descriptions in one call, then read only the full bodies of the templates you select:
  - **Always first, PKB or not**: _Local_: `.agents/templates/*.md` in the current working folder, if it exists. A local template shadows every template below with the same slug.
  - **PKB connected** (`Project > PKB > Universal`; higher tiers shadow completely, never merge across tiers):
    1. _Project_: PKB `type: "template"` with `project: "<project>"` (strip `<project>-` prefix to get the shadowing slug; ignore foreign projects).
    2. _PKB_: PKB `type: "template"` with `project: null`.
    3. _Universal_: the plugin's own templates, `${CLAUDE_PLUGIN_ROOT}/skills/library/workflows/*.md` (where that variable is not filled in, `skills/library/workflows/` under this plugin's install directory), read with native file tools.
  - **No PKB connected**: Run `printenv BAYARD_WORKFLOWS_DIR`. If it prints a directory, read templates from it; otherwise read the plugin's own templates (above).
    A slug also resolves through a template's `alias` list. Each description opens with who runs it: `Worker:` templates suit a worker container; `Crew:` templates need privileged access and never go to a worker container; `Review:` templates govern review stages when selected by the composed workflow; `Planning:` templates shape decomposition, not a single task.
- **Template interpretation & process evidence**: Translate selected template stages into concise numbered imperative steps in `## Instructions` (never copy template prose), naming the concrete evidence each step leaves so a reviewer can verify it as done, skipped, or done differently. Quality and factual reviews happen only where a template step names them. Invoke skills as `invoke /<skill-name>`; compose agent workflows rather than mechanical scripts for qualitative judgment. When composition has a gap, write nothing incomplete to the graph and ask the supervisor for clarification rather than declining the task.
- **User direction & groundwork-first decisions**: User direction to perform, settle, or deliver work counts as approval across design, architecture, and delivery (`status: "queued"` for agent steps; `done` for already-shipped work once user-informed). Settle unknowns (PKB first, then repository host and traces) and select recommended routes directly without adding class-based holds; set `status: "review"` (`assignee: "user"`) with a recorded recommendation only when groundwork is complete and the work hits an invariant boundary (external audience, unruled merge, unbounded cost) or an explicitly user-reserved pre-action hold/choice.
- **Worker-container executor**: Polecat and worker containers are totally disposable -- nothing written to the container filesystem or throwaway clone persists on exit except what the worker saves to GitHub or the PKB:
  - **Zero shared `scratch` or local handoff**: Interactive-container `scratch` folders belong strictly to interactive containers and are never accessible to polecats. Never reference `scratch` or local container paths as inputs, pointers, or outputs, and never tell a worker it lacks PKB access as a reason to write to a "shared location".
  - **Self-contained task body**: A polecat loads its baked read-only plugin build (no crew-only plugins) and receives the task as its prompt with deployment-configured worker credentials (scoped GitHub push and PKB MCP where provisioned, or reap-time report capture otherwise). Inline needed context in `## Context` and bound steps to workflow-granted privileges.
  - **Durable output & report**: Set `## Output` strictly to durable destinations in GitHub (pushed branches or pull requests) or the PKB (PKB notes/records or the task `## Report`) -- never a container directory or "shared location".

## 3. Write Each Task (Tracked Work Only)

- **One task, one body**: Write one repo-scoped task (50-150 words atomic, <=300 words composite, `## Ask` aside); include review, verification, or delivery tasks only when the composed workflow specifies them.
- **Splitting conditions**: Split only when the work needs (1) a different repository (one task per repo), (2) a wait on something outside the session, or (3) cutting a longer-term target into session-sized tasks; route new task creation through the graph-custodian role. Governing parents (component or initiative) hold session-sized tasks across sessions; a session-scoped task takes a child task only when that parent cannot finish without it in the same session, and follow-on work a task's result calls for goes under the governing parent linked to the result (never under the task that found it).
- **Topology**: Pass `type: "task"` (never `type: "epic"`), wire sequencing via `needs`, keep `serves -> target` exclusively on Strategic Value Carriers (zero leaf `serves` edges), cite pointers as markdown wikilinks under `## Pointers`, and set `status: "queued"`.

Fill the canonical structure:

```markdown
## Ask

[ Verbatim authorising ask with message IDs. Immutable referent; never edit. ]

## Goal

[ End state of a bounded job one agent finishes in one session, naming target repo/system and objective (never ongoing responsibility for a state; cut longer-term targets into session-sized tasks under a governing parent). ]

## Context

[ Self-contained facts, decisions, or committed repo inputs the worker cannot discover itself (omit if none). ]

## Acceptance

[ Numbered observable outcomes (AC1, AC2, ...) bounded to executor deliverables, zero line numbers or narrow code slices. ]

## Instructions

[ The fewest numbered imperative steps the composed templates require, each naming the evidence it leaves, ending with where the output goes. ]

## Output

[ Durable destination in GitHub or the PKB (pushed GitHub branch / PR, PKB note, or task report) -- never a local container path or interactive `scratch` folder. ]

## Report

[ Handback contract: session release contract with evidence per acceptance criterion (worker container: final output message with that evidence). ]

## Appendix: Sources

- Composed from: [ One-line list of workflow templates and skills. ]
```

### Task Writing Invariants

- **Worker-satisfiable outcomes**: Exclude line numbers, narrow code slices, and acts after hand-back (review, CI, merge, deployment, delivery to the user, user installation) unless that act is itself the task's ask. Word any guard or precondition on inputs as what to inspect and judge (surfacing unmet conditions as findings), never an external state requirement the worker must maintain. Add no test requirement unless the repository keeps a test suite and the change is to code that executes.
- **Ask & generality**: Keep `## Ask` verbatim with IDs; restate terse asks faithfully; express Goal and criteria over the full class of the ask. Omit local paths, scripts, tool names, counts, SHAs, and historical provenance.
- **Decisions & splitting boundary**: Keep competing options in the scoping task or ADR; model empirical unknowns as `classification: probe` tasks wired via `needs`. Route follow-up task creation through the graph-custodian role only under the splitting conditions above, placed under the governing parent linked to the result.

## 4. Report

Stop once tasks or the composed in-session steps are returned; the composed workflow decides execution handoff. For tracked tasks, return each task's Title, ID, status, open `needs`, and composed workflows and skills. For in-session asks, return the selected templates and ordered steps with each step's required evidence.

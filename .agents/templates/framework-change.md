---
id: framework-change
title: academicOps framework change
type: template
alias: [aops-wf-framework-change, aops-wf-design-new-component, aops-wf-interactive-instruction-tuning, aops-wf-dev-task]
description: 'Crew: any change to this repository, and any enforcement change (a rule, instruction or mechanism that governs framework agents) -- ground, decide in the record, check delivery and leakage, build, review, merge.'
---

## What this step does

Carries one enforcement change from the ask to a reviewed merge: a change to the academicOps repository, or to a rule, instruction or mechanism that governs framework agents wherever it lives (the framework's plugins, and a deployment's coordinator, thread and agent rule files). Each repository's merge rulings decide whether it goes as a commit or a pull request; every step below applies either way. Each step leaves its mark on the pull request (or, for a change a repository commits directly, on the task), so anyone can check that the process was followed from that record alone.

## Reviews are sized to risk

A small, safe fix takes the short path: it changes no rule, axiom or design decision, only makes something work as already intended or say what it already means. Read `specs/VISION.md`, make the fix, and have one reviewer who did not make it check that it is small, safe and right; post that check on the pull request. A fix that moves agent-facing text also runs step 5, since moving text changes where it is delivered. Every other change follows all the steps below.

## Verdicts

- **PASS**: go on to the next step.
- **REVISE**: fix what the review found and have it reviewed again.
- **FAIL**: stop. Build and merge nothing more; release the task `partial` with the verdict. The change restarts only from a record that answers each reason the FAIL gave, reviewed again by the reviewer who gave it, or by one given the FAIL and its reasons, who rules on each answer. If it cannot be answered, the change is withdrawn and the FAIL is the outcome.

A REVISE or FAIL stands until a reviewer briefed with it passes the revision. No later review, and never the agent that wrote or built the change, sets it aside. Every verdict stays on the pull request.

## Before building

1. **Ground.** Read `specs/VISION.md`, the axioms (`plugins/crew/rules/`) and the subject's decision record. Name the goal and the principles the change serves. If they do not settle the change, stop and report the gap.
2. **Classify** the change by the heaviest class that applies:
   - **instruction or feature**: changes what an agent is told or what a component does, and no rule;
   - **rule**: adds, removes or changes a rule, or a mechanism that holds agents to one. A workflow step that holds agents to a rule, such as a review, is a mechanism;
   - **axiom**: adds, removes or rewords an axiom.
3. **Decide in the record.** Use `/madr` to write the subject's decision record as a strategic document: the problem as a class, the goal and principles it serves, the options (always including "change nothing" and "clarify or cut existing text"), the choice and what it costs, and what would show it wrong. A fix that restores what the record already says names the record and leaves it unchanged. Open the pull request with the record as its first commit.
4. **Rule or axiom:** apply `.agents/rules/enforcement-changes.md` inside the record: lightest kind first, and a cited pattern of failures for anything heavier than instructions.
5. **Delivery and leakage.** For every change to agent-facing text or a mechanism, read the deployment's own enforcement map where the change touches its coordinator, thread and owner rules, then put in the record:
   - **audience**: the sessions the rule is for;
   - **delivery**: every path by which the changed text reaches a session (files loaded at start and their imports, plugins as each client installs or syncs them, pasted project settings, hooks, workflow templates, briefs), each marked observed, read or inferred;
   - **leakage**: each session outside the audience that it reaches, and by what path, or "None";
   - **placement**: the place that reaches the whole audience with the least leakage, and why the other places lose.
     A rule whose audience its placement does not reach is not delivered: find a place that does, or report that none exists.
6. **Alignment and axiom review.** Have a reviewer who did not write the record judge it: it stays within the ask; it serves the named goal and principles; it is general to the class, not shaped around one incident; it is the simplest option; it breaches or restates no axiom or rule; the classification is right; the delivery and leakage check is complete and the placement follows from it. Size its depth to the change's risk. Post the verdict and reasons on the pull request. Build nothing before it passes.

## Axiom changes

7. An axiom change also:
   - shows a pattern of failures across projects that no clarified axiom, project rule or workflow would fix;
   - is worded as general rules true for every agent in every project, leaving the axioms no longer than they need to be;
   - passes two reviewers who do not see each other's verdicts, one briefed to argue for leaving the axioms unchanged;
   - where user direction authorizes the axiom change, build and carry it through steps 8-11 without stopping for wording approval. Only where an axiom change is proposed without user direction (a choice reserved to the user, Exception 4 in `exercise-authority`), put the record, proposed wording, both verdicts and a recommendation on the task (unassigned) for Ida to route, and carry on with any non-gated work.

## Building

8. Build the smallest change the record chose. Write every line of agent-facing text with `/craft`.
9. **Enforcement map.** Where step 5 found that a rule's delivery, leakage or mechanisms on a map change, update that map in the same pull request.

## After building

10. **Full review.** Have a reviewer who did not build the change judge the final diff against the record that passed, the ask, the goals and principles, the axioms, the craft standard for agent-facing text and the delivery and leakage check, and check that each step above left its mark. Size its depth to the change's risk. Post its report on the pull request as a review.
11. **Merge.** Nothing merges, into any branch, the release branch included, before the full review passes. A merge the repository's rulings allow without the user still waits for it.

## Output contract

One pull request (or, where the repository commits directly, the task record), opened with the decision record as its first commit, holding: the goal, principles and class from steps 1 and 2; the delivery and leakage check; the alignment and axiom verdict; the change; the map update, where step 9 applies; and the full review. For an undirected axiom proposal, the record, the proposed wording, both verdicts and a recommendation (unassigned) for Ida to route. For a small, safe fix, the fix and its one check.

## When to include

Every change to the academicOps repository, and every enforcement change (a rule, instruction or mechanism that governs framework agents) in any other repository, on any surface: a deployment's coordinator, thread and agent rule files included. Not the user's own notes and workflows in the knowledge base.

## Adding a new component

### What this step does

Adds a net-new framework capability (hook, skill, script or command). Not for changes to existing components.

### Procedure

1. **Necessity**: Search existing components for the same function; record why they fall short. If one already does the job, stop and say so.
2. **Success criteria**: State what the component must do and how it will be seen working.
3. **Build**: One source of truth; reference existing docs rather than copying them; minimal scope.
4. **Prove**: Executable code: run it end to end (add an integration test where the suite covers that area). A skill: a run following it meets the criteria. Never a test asserting a file's wording.
5. **Indexes**: Reconcile any registry or index the component belongs in.
6. **Commit and push** to the GitHub working branch.

### Hook safety

Hooks load at session start and cannot reload mid-session. Adding one is safe. Removing one: replace the script with a no-op stub (prints `{}`, exits 0) and remove its settings entry in one commit; delete the stub only in a later commit after sessions restart.

## Tuning instructions against a live agent

### What this step does

Verifies a framework feature with a live `agy` or `claude` instance one step at a time, so failures isolate cleanly.

### Protocol

1. **Plan the steps**: from the specs, skills and PKB, list the invariants, then break the task into micro-steps, each with its prompt, expected actions and pass signal.
2. **Stage**: check `$POLECAT_HOME`, `$GEMINI_CONFIG_DIR`, `$AOPS_SESSIONS`, `$PKB_MCP_URL`; `make build` so `./dist/` is fresh; launch the target in its own tmux session per the `debug` skill and wait for a ready prompt.
3. **Loop per step**: send the prompt (`tmux send-keys -l`, then Enter); read the pane and raw transcript. Pass: next step. Deviation: kill the target, work out what in the instructions misled it, fix in place, rebuild, restart, re-test that step.
4. **Close**: check the end-to-end outcome against the spec, record learnings, tear down the sessions.

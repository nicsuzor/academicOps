# Framework Change Guide

Process for carrying an enforcement or repository change in `academicOps` from ask to reviewed merge: a change to this repository, or to a rule, instruction, or mechanism that governs framework agents wherever it lives. Each repository's merge rulings decide whether it goes as a commit or a pull request; every step below applies either way. Record each step's result on the pull request (or, for a change a repository commits directly, on the task).

## Reviews Are Sized to Risk

A small, safe fix takes the short path: it changes no rule, axiom, or design decision, only makes something work as already intended or say what it already means. Read `specs/VISION.md`, make the fix, and have one fresh reviewer check that it is small, safe, and right; post the verdict and its reasons on the pull request. A fix that moves agent-facing text also runs step 5, since moving text changes where it is delivered. Every other change follows all the steps below.

## Verdicts

- **PASS**: go on to the next step.
- **REVISE**: fix what the review found and have it reviewed again.
- **FAIL**: stop. Build and merge nothing more; release the task `partial` with the verdict. The change restarts only from a record that answers each reason the FAIL gave, reviewed again by the reviewer who gave it, or by one given the FAIL and its reasons, who rules on each answer. If it cannot be answered, the change is withdrawn and the FAIL is the outcome.

A REVISE or FAIL stands until a reviewer briefed with it passes the revision. Every verdict stays on the pull request.

## Before Building

1. **Ground.** Read `specs/VISION.md`, the axioms (`plugins/crew/rules/`), and the subject's decision record. Name the goal and the principles the change serves. If they do not settle the change, stop and report the gap.
2. **Classify** the change by the heaviest class that applies:
   - **instruction or feature**: changes what an agent is told or what a component does, and no rule;
   - **rule**: adds, removes, or changes a rule, or a mechanism that holds agents to one. A workflow step that holds agents to a rule, such as a review, is a mechanism;
   - **axiom**: adds, removes, or rewords an axiom.
3. **Decide in the record.** Write the subject's decision record as an architectural decision record (context, considered options, decision outcome, and consequences) serving as a strategic document: the problem as the widest class one rule still serves, tried on cases unlike the reported one, with why it stops there; the goal and principles it serves; the options (always including "change nothing", "clarify or cut existing text", and a rule wider than the one chosen), the choice and what it costs, and what would show it wrong. A fix that restores what the record already says names the record and leaves it unchanged. Keep the record as the standing decision ([ADR 0025](decisions/0025-decision-records-state-the-standing-decision.md)): a change to a decision rewrites its record whole and leaves one dated line per superseded position under `## History`; each element steps 3-7 ask for appears once, as briefly as it can be said; review verdicts, build status, and checklists stay on the pull request (or on the task, for a change committed directly). Open the pull request with the record as its first commit.
4. **Rule or axiom:** apply `.agents/rules/enforcement-changes.md` inside the record: lightest kind first, and a cited pattern of failures for anything heavier than instructions.
5. **Delivery and leakage.** For every change to agent-facing text or a mechanism, read the deployment's own enforcement map where a deployment maintains one and the change touches its coordinator, thread, and owner rules, then put in the record:
   - **audience**: the sessions the rule is for;
   - **delivery**: every path by which the changed text reaches a session (files loaded at start and their imports, plugins as each client installs or syncs them, pasted project settings, hooks, workflow templates, briefs), each marked observed, read, or inferred;
   - **leakage**: each session outside the audience that it reaches, and by what path, or "None";
   - **placement**: the place that reaches the whole audience with the least leakage, and why the other places lose.
     A rule whose audience its placement does not reach is not delivered: find a place that does, or report that none exists.
6. **Alignment and axiom review.** Have a fresh reviewer judge the record: it stays within the ask; it serves the named goal and principles; it is at the widest level that still works, which the reviewer tests by trying a wider statement on cases unlike the reported one; it is the simplest option; it breaches or restates no axiom or rule; the classification is right; the delivery and leakage check is complete and the placement follows from it. Apply this rule to each question a record leaves open and each interpretation an agent adds: settle it first from the axioms and the user's rulings, and name the one that answers it; bring the user what none of them answers, naming what reserves it (their words, or the `exercise-authority` exception); a list entry, draft, or agent review is a pointer to check, not authority. Size its depth to the change's risk. Post the verdict and reasons on the pull request. Build nothing before it passes.

## Axiom Changes

7. An axiom change also:
   - shows a pattern of failures across projects that no clarified axiom, project rule, or workflow would fix;
   - is worded as general rules true for every agent in every project, leaving the axioms no longer than they need to be;
   - passes two fresh reviewers run separately, one briefed to argue for leaving the axioms unchanged;
   - Universal axiom files under `plugins/crew/rules/` are revised only by the user or on explicit user direction; agents never edit axiom files on their own (per [ADR 0014](decisions/0014-equivalent-tools-are-not-workarounds.md) and [ADR 0015](decisions/0015-reference-instructions-by-function.md)). Where user direction authorizes the axiom change, build and carry it through steps 8-11 without stopping for wording approval. Where an axiom change appears needed without user direction, record the decision record, proposed wording, and both verdicts as a reserved action (`exercise-authority`, Exception 4) for the user.

## Building

8. Build the smallest change the record chose. Write every line of agent-facing text to the instruction standard ([ADR 0015](decisions/0015-reference-instructions-by-function.md)) and the authoring standard for agent-facing instructions.
9. **Enforcement map.** Where a deployment maintains an enforcement map and step 5 found that a rule's delivery, leakage, or mechanisms on that map change, update that map in the same pull request.

## After Building

10. **Full review.** Have a fresh reviewer judge the final diff against the record that passed, the ask, the goals and principles, the axioms, the instruction standard ([ADR 0015](decisions/0015-reference-instructions-by-function.md)) and authoring standard for agent-facing text, and the delivery and leakage check, and confirm each step above is done. Size its depth to the change's risk. Post the verdict and its reasons on the pull request as a review.
11. **Merge.** Nothing merges, into any branch, the release branch included, before the full review passes. A merge the repository's rulings allow without the user still waits for it.

## When a Rule Looks Wrong

Agents obey the rules as written and never set a rule aside on their own judgment. When a rule looks wrong, trace it to its source, have the relevant records searched, and correct the rule there through this process.

## Directed Audit vs. Other Work

Directed audit work (acting on the owner's direct instruction) may read and correct specs as it goes, through the steps above. For all other work, proposed changes to upstream repositories still go to that repository's queue for consideration. The two cases do not conflict: direct owner authorization governs the directed audit; every other change follows the queue.

## Adding a New Component

For net-new framework capabilities (hook, skill, script, or command):

1. **Necessity**: Search existing components for the same function; record why they fall short. If one already does the job, stop and say so.
2. **Success criteria**: State what the component must do and how it will be seen working.
3. **Build**: One source of truth; minimal scope.
4. **Prove**: Executable code: run it end to end, adding a test only where [`.agents/rules/tests-verify-behaviour.md`](../.agents/rules/tests-verify-behaviour.md) calls for one. A skill: a run following it meets the criteria. Never a test asserting a file's wording.
5. **Indexes**: Reconcile any registry or index the component belongs in.
6. **Commit and push** to the repository's working branch.

### Hook Safety

Hooks load at session start and cannot reload mid-session. Adding one is safe. Removing one: replace the script with a no-op stub (prints `{}`, exits 0) and remove its settings entry in one commit; delete the stub only in a later commit after sessions restart.

## Tuning Instructions Against a Live Agent

To verify a framework feature with a live interactive agent client one step at a time:

1. **Plan the steps**: from the specs, skills, and knowledge base, list the invariants, then break the task into micro-steps, each with its prompt, expected actions, and pass signal.
2. **Stage**: check the worker-launcher, target-client config, session-archive, and knowledge-base endpoint environment variables (e.g., `$POLECAT_HOME`, `$GEMINI_CONFIG_DIR` for `agy`, `$AOPS_SESSIONS`, `$PKB_MCP_URL`); run `make build` so `./dist/` is fresh; launch the target in its own detached terminal session (e.g., `tmux`, which supports literal key injection and pane capture) and wait for a ready prompt. Before sending any destructive or mutating order in a live test, run the test client against a local loopback knowledge base over a temporary directory in an allowlisted environment with isolated client MCP configs (via [`scripts/isolated_test_kb.py`](../scripts/isolated_test_kb.py)) so neither the client, its subagents, nor prompt hydration can reach the live knowledge base.
3. **Loop per step**: send the prompt (literal key injection followed by Enter, e.g., `tmux send-keys -l`, then Enter); read the pane and raw transcript. Pass: next step. Deviation: kill the target, work out what in the instructions misled it, fix in place, rebuild, restart, re-test that step.
4. **Close**: check the end-to-end outcome against the spec, record learnings, tear down the sessions.

---
status: accepted
date: 2026-12-03
decision-makers: ["framework-owner"]
---

# Decide Framework Changes in a Strategic Record, Reviewed Before and After Building

## Context and Problem Statement

Changes to this repository were being designed while they were built, so a change could be over-specific, out of scope, or at odds with what the framework is for, and nothing caught it until the owner read the finished pull request. The goals and principles every change answers to were spread across the README, the knowledge base, enforcement theory, the axioms and an unadopted draft, so no agent could be held to them.

Rules that agents follow do not all live here. A deployment keeps rule and instruction files in its own repositories, loaded by its coordinators and threads, and those changes had no governing process at all. Within this repository the change workflow checked how a rule is enforced but never where it is delivered: which sessions load it and which sessions it reaches that it is not meant for. That check is a column on the enforcement maps, and no step required it, so rule changes were merged, some into the release branch, without it. A review's FAIL was also treated as a prompt to reword and continue.

How should a change to the framework's code, rules or instructions be decided and checked, wherever the text lives, so that it fits the framework, reaches the sessions it is for and no others, and is seen to have followed the process before it merges?

## Considered Options

1. **Change nothing.** Rely on the axioms, project rules and post-build review already in place.
2. **Clarify existing text.** Add the principles to `.agents/CORE.md` and sharpen the rules that already exist, such as `/learn`'s diagnosis of failures.
3. **One goals page and one change workflow, covering every rule wherever it lives.** Put the goals and principles on one page (`specs/VISION.md`), and route every larger change, here or to agent-facing rules and instructions in any repository agents load, through a single workflow: read the page, decide in the subject's decision record, check the change's delivery and leakage, pass an alignment and axiom review of that record before building, build to the craft standard, and pass a full review before anything merges. Reviews are sized to risk. Rule changes run the enforcement options pass; axiom changes take a heavier path.
4. **A mechanism.** A required check or branch rule that blocks a merge lacking a record, a delivery check or a review, on this repository's release branch and on every repository that holds rules.

## Decision Outcome

Chosen option 3, because the failure is in the order and scope of work, not in a missing rule: the review came after the build, against principles no one had written down in one place, and rules outside this repository were changed with no process at all. A workflow fixes the order and its scope fixes the reach. One page gives the review something to judge against.

- Option 1 leaves the order as it was, and rule changes elsewhere ungoverned.
- Option 2 still reviews nothing before the build and reaches no other repository. `/learn` already finds the cause of a failure, but nothing sent an agent to it after its own failure or carried its finding into a governed change; option 3 keeps `/learn` for diagnosis and adds only that route.
- Option 4 is mechanical enforcement. Before this record the workflow did not ask for the delivery check at all, so no lighter measure has yet failed; the enforcement escalation rules forbid escalating first.

The workflow's scope is this repository and the rules and instructions that govern framework agents wherever they live: the framework's plugins and a deployment's coordinator, thread and agent rule files. Each repository's merge rulings decide whether a change goes as a commit or a pull request; the reviews apply either way. Within that scope it adds three things to the order above: a delivery and leakage check on every change to agent-facing text or to a mechanism (a workflow step that holds agents to a rule, such as a review, is a mechanism); a FAIL that stops the change until a record answers each of its reasons and a review told of the FAIL accepts the answers; and no merge, the release branch included, before the full review passes.

An enforcement map changes in the same change whenever a rule's delivery, leakage or mechanisms on it change, and states the result as current state.

Diagnosing a failure stays with `/learn`. The `academicOps` repository's always-loaded `.agents/CORE.md` (paired with `.agents/rules/enforcement-changes.md`) directs agents working on the aOps projects (`academicOps` and deployment rule files governing framework agents) to `/learn` and this workflow when work they own or directed fails; external non-framework projects receive none of these lines.

The decision record is the strategic document for its subject: the problem as a class, the goal and principles served, the options, the choice and its costs, and what would show it wrong. It states its subject's decision as it currently stands, with earlier positions in its history, as the [decision record spec](../meta/architectural-decision-records.md) sets.

An axiom change is held to more: a pattern of failures across projects, general wording, two blind reviews (one briefed to keep the axioms unchanged), a pull request holding only the proposal, and the owner's approval of the exact wording before it is built. Axioms load into every agent in every project, so a bad one costs the most.

Reviews are sized to risk. A small, safe fix, one that changes no rule, axiom or design decision, gets one light check by someone who did not make it. Any larger change keeps both reviews, before and after building.

### Scope of the framework-change start-up rules (options pass)

1. **Keep global plugin wording.** Carry the framework-change and `/learn` trigger in the core plugin's `CORE.md`, reaching every session with the plugin installed.
2. **Narrow wording in plugin `CORE.md` to aOps projects.** Keeps one plugin file, at the cost of self-scoped delivery leakage into non-aOps sessions.
3. **Place the rules in `.agents/CORE.md` + `.agents/rules/enforcement-changes.md` (Chosen).** Eliminates global plugin delivery leakage into unrelated projects; separate deployment rule repositories follow on with their own startup config via repo PRs.

Chosen option 3 (instructions, repository-scoped): `ida`'s `SessionStart` injects `.agents/CORE.md` only when present in the workspace, so `academicOps` receives the framework-change and `/learn` trigger with zero leakage into non-aOps sessions.

### Delivery and leakage

- **Audience**: agents working on the aOps projects (`academicOps` and deployment rule files governing framework agents).
- **Delivery**: In `academicOps`, `.agents/CORE.md` (carrying the 2-line framework-change and `/learn` trigger and linking `.agents/rules/enforcement-changes.md`) is injected at session start by `plugins/ida`'s `SessionStart` hook (`_get_workspace_core_md` in Claude Code and `agy`, _read_). `specs/ENFORCEMENT-MAP.md` is read on demand (_read_). External deployment rule repositories do not receive these lines from `plugins/ida/CORE.md` and require their own startup configuration via follow-on repo PRs; their local enforcement maps are read on demand.
- **Leakage**: **None** into unrelated projects (non-aOps sessions load zero framework-governance startup lines).
- **Placement**: `.agents/CORE.md` + `.agents/rules/enforcement-changes.md` in `academicOps`, replacing the former `plugins/crew/CORE.md` placement.

### Consequences

- Good, because a misfit is caught when the record is reviewed, before anything is built.
- Good, because a rule placed where it does not reach its audience, or where it reaches sessions it should not, is caught before it merges.
- Good, because every step leaves something on the pull request, so checking the work means checking that the process was followed.
- Good, because the goals and principles have one home that specs, workflows and reviewers point to.
- Bad, because larger changes now take two reviews and a delivery trace. A small, safe fix takes one light check, and a fix that restores what a record already says leaves the record unchanged.
- Bad, because it depends on agents classifying a change correctly and picking this workflow for rule changes outside this repository. The alignment review rules on the classification; a weekly audit counts rule changes merged without a recorded delivery check.
- Bad, because external deployment rule repositories must configure their own `.agents/CORE.md` startup file via follow-on repo PRs rather than inheriting the trigger from `plugins/ida/CORE.md`.
- It is failing if pull requests are still closed as over-specific or out of keeping after passing the alignment review, if small fixes stall on ceremony, or if a rule change merges, anywhere, without a recorded delivery and leakage check. That last is the pattern that would justify option 4.

## History

- 2026-12-02: first recorded with two reviews for every change; the same day the owner chose to size reviews to risk, so a small, safe fix gets one light check (academicOps#3827).
- 2026-12-03: rule changes were merged in a deployment's own rule repository and into this repository's release branch without the delivery and leakage check the owner had asked the enforcement maps to carry, and a review's FAIL was followed by rewording and a pass. The workflow had confined the map to axiom changes and covered this repository only. Scope widened to the rules that govern framework agents wherever they live; the delivery and leakage check became a step; a FAIL now stops the change; no merge, the release branch included, before the full review; agents sent to `/learn` and this workflow after their own failures, which also changed the evidence loop in `specs/enforcement/enforcement.md`. A required check was considered and deferred until the instruction has been tried (academicOps#3851). Not measured.
- 2026-12-03: the owner ruled that the crew `CORE.md` rule-change and fix-the-class rules bind only agents working on the aOps projects, not every crew member in unrelated projects. Narrowed in place in `plugins/crew/CORE.md` as self-scoped instructions while startup config layout is settled separately (academicOps#3855). Not measured.
- 2026-12-06: commit `2510f0ae` deleted the self-scoped rules from `plugins/crew/CORE.md` without updating this record; relocation to `.agents/CORE.md` and `.agents/rules/enforcement-changes.md` (with transition to `accepted`) awaits implementation and acceptance of [ADR-0032](0032-consolidate-core-framework-and-thin-instruction-layer.md).
- 2026-12-06: transitioned to `accepted` upon implementation of [ADR-0032](0032-consolidate-core-framework-and-thin-instruction-layer.md) on `refactor/slim` in PR #3867 (commits `0f31a519c` and `570d4fa64`); framework-change and `/learn` startup trigger placed in `.agents/CORE.md` + `.agents/rules/enforcement-changes.md` with zero non-aOps leakage while external deployment rule repos follow on via repo PRs (prior position: self-scoped wording in `plugins/crew/CORE.md`; not measured).

## Next review

After four weekly audits of merged enforcement changes, counted from the first release carrying the consolidated `ida` plugin and updated `.agents/CORE.md`: keep instructions if no enforcement change merged without a recorded delivery and leakage check and a passing full review; otherwise take option 4.

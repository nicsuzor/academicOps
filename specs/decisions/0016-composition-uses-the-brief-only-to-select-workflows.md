---
status: accepted
date: 2026-12-25
decision-makers: framework maintainers
---

# Every Job Starts from a Composed Workflow; Composition Uses the Brief Only to Select It

## Context and Problem Statement

An evaluation of 88 workflow-composer runs over one day (recorded in deployment evaluation notes outside this repository) found the composer turning caller-supplied status notes, loaded session rules, and its own gates into workflow steps and criteria, attributing steps to workflows that did not supply them, inventing skill names, misplacing stages, writing steps executors could not perform, re-composing already-composed tasks, and refusing requests where its persona and skill disagreed. At the same time, both `/q` and `/reify` could create tasks and write `## Acceptance`, leaving unclear who places and mints a task versus who composes its steps.

On 2026-12-25, the owner directed that the composer `"should actively ignore additional information that he is given about specific processes and should only use the information provided for the purposes of selecting workflows, with specific instructions to only impose the steps required (and all steps required)"`; that user-directed in-session actions and urgently worded in-session requests execute directly without composition while general requests (`"cut a release"`) are composed; and that who decides where a task goes and its objectives, who mints it, and who writes its workflow steps `"has to be clear"`, with the coordinating agent relaying unchanged.

On 2026-12-28, the owner directed that any session given work should first be informed by what the knowledge base holds, then get a workflow with clear high-level acceptance criteria from the composer, then create and dispatch a task if one is required, and only otherwise start the work in session, returning when the criteria are met and through the claim check. On a rejected proposal to add a further startup rule for sessions that skip composition, the owner's instruction was to fix the bug that stops workflows loading.

That bug was one line. `plugins/crew/CORE.md` is the only text every interactive session loads that names the workflow organiser, and it was headed "Coordinator work" and limited to "any multi-step coordinator or recurring job". A session handed a piece of work does not read itself as a coordinator. Of 14 real sessions given multi-step work on 2026-12-28 with no added instruction, 3 asked for a workflow.

How should every session given work come to start from its workflow, how should composition use a brief, and how should task placement, minting, and composition divide responsibilities so each failure class is closed at its source?

### Goal, Principles, and Classification

- **Goal**: Start every job from its workflow, whichever session holds it; restrict the composer to taking from a brief only what selects workflows and imposing every step those workflows require and no other; give task creation exclusively to placement (`/q` and `/decompose`); compose onto placed tasks after minting and before dispatch; and compose recurring jobs once.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `General, never specific`, `Govern process, not substance`, `Say what and why, not how`, `Authority is what was asked`, and `Current state only`.
- **Classification**: **`rule`** (`specs/FRAMEWORK-CHANGE.md` step 2) -- defines an owner-authorized narrowing of how the workflow composer carries out the `do-one-thing` brief check and moves task creation (and pre-mint plan review) exclusively to placement (`/q` and `/decompose`), with zero hooks, zero scripts, and zero universal axiom edits under `plugins/crew/rules/` (grounded in the 88-run evaluation, `.agents/rules/enforcement-changes.md`).

## Considered Options

- **Option 1: Change nothing** -- Retains caller-note contamination in compositions, persona-vs-skill boundary refusals, and two competing creators of tasks and `## Acceptance`.
- **Option 2: Clarify or cut existing wording only** -- Tightens prose without removing task creation from `/reify`, leaving dual task creators and dual `## Acceptance` authors in place.
- **Option 3: Place and mint first (`/q`, `/decompose`), then compose onto each placed task before dispatch (`bayard`, `/reify`), ignoring caller-added process detail during composition (chosen)** -- Lets `/q` reshape work freely (consolidation, splitting, Reverse Reify prerequisites, stop-at-fork) and composes steps onto each resulting task from its recorded ask and `type: workflow` templates.
- **Option 4: Compose first, then mint with the composition** -- Preserves [ADR 0009](0009-reverse-reify-and-reviewed-task-plans.md)'s original order, breaking whenever `/q` splits, consolidates, or inserts prerequisite tasks during placement.
- **Option 5: Amend the `do-one-thing` universal axiom so all receivers ignore caller process detail** -- Rejected because only the composer derives its output strictly from `type: workflow` records so caller process detail cannot enlarge what executes; general receivers must still send authority-enlarging briefs back ([ADR 0011](0011-receivers-send-back-unfaithful-briefs.md)).

For how sessions come to use a workflow at all:

- **Option 6: Leave the startup line to coordinators and have whoever hands over the work add the instruction** -- Works when they remember, and leaves every other session starting without a workflow.
- **Option 7: Widen the existing startup line from coordinators to every session given work (chosen)** -- Repairs the one place that already loads for the whole audience, and adds no rule, hook, or text for a particular kind of work.
- **Option 8: Add the missing steps (documentation, review, tasks) to startup text or agent definitions one by one** -- Rejected by the owner: steps belong in workflows, and copying them out leaves the workflows unloaded.
- **Option 9: Have a hook require or run composition on each prompt** -- Heavier than an instruction, and it would also reach plain questions, which go ahead directly.

## Decision Outcome

Chosen option: **Option 3**, reached by every session through **Option 7**.

### Composition and Placement Contract

1. **Brief use and `do-one-thing` narrowing (`plugins/crew/agents/bayard.md`, `plugins/crew/skills/reify/SKILL.md`)**:
   - The composer takes from a brief or placed task only the ask and purpose (including steps or methods in the user's own words, and goal/acceptance criteria locked against the user's words by a briefing agent that coordinates the other crew agents per [ADR 0017](0017-two-ida-receipt-checking-chain.md)), the subject, who executes, completed stages with artifact pointers, quoted user approvals/exemptions/limits, and any placement report that a reopened or updated task needs re-composition.
   - Caller-added steps, methods, criteria, gates, or status notes are set aside and named in the return so repeated runs on the same ask select the same workflows; briefs whose ask is missing, distorted, or enlarged still go back.
   - `plugins/crew/agents/bayard.md` declares build-only `receiver_check: custom` ([ADR 0011](0011-receivers-send-back-unfaithful-briefs.md)) so client builds omit the generic `do-one-thing` top-of-body prepend that otherwise contradicts setting caller process notes aside.
   - Rules loaded in the composer's own session govern its conduct, not the target task, and `bayard` reads only `type: workflow` records (plus a placed task's body when checking, answering, or writing composed steps onto it), returning non-composition requests unattempted.
2. **Every required step and no other**: Inclusion follows each workflow's `"When to include"` (including `wf-orient` whenever applicable and `wf-reconcile`, whose router `description` exposes catch-up and record-only finished-work criteria checks). Stages already satisfied or covered by prerequisite tasks placement created are not repeated. Uncovered work is written as one step carrying the ask marked covered by no workflow, and `## Appendix: Sources` lists only contributing workflow IDs.
3. **Every session given work composes first (`plugins/crew/CORE.md`)**: The session reads what the knowledge base holds on the ask, gets steps and acceptance criteria from `bayard` before investigating or starting, has a task placed, composed, and dispatched where the steps call for one or the work can't all be done in the session, and otherwise does the work itself. It hands back when each criterion is met, through the claim check, saying how each was met.
4. **Direct paths**: A single lookup or question about the subject (excluding questions about which workflow applies or what a workflow requires, which `bayard` answers from the workflow store), a specific action the user's words direct for the current session, or a request the user words as urgent in their own supervised session returns `"no workflow needed -- execute directly"`. General requests (`"cut a release"`, `"review this"`, `"catch me up"`, `"check whether finished work meets its criteria"`) are composed via `crew:reify` unless urgently worded in-session; placed tasks are composed unless they are a single lookup or specific directed action (written onto the task with `Sources` noting no workflow was needed so claim-time composition does not re-run).
5. **Roles, mint-then-compose order, and compose-once**:
   - **Placement creates tasks**: Only `pauli` (`/q`, and `/decompose` for objective nodes) creates tasks, sets tracker placement, goal, deliverables, and outcome `## Acceptance` (keeping [ADR 0017](0017-two-ida-receipt-checking-chain.md) locked goal/criteria intact when supplied), runs pre-mint review where required ([ADR 0009](0009-reverse-reify-and-reviewed-task-plans.md)), and reports each created, reopened, or acceptance-updated task as needing composition before dispatch.
   - **Composition writes steps onto placed tasks**: `bayard` (`crew:reify`, bound alongside `crew:library` in `bayard.md`) writes `## Instructions`, workflow-required `## Acceptance` additions, and `## Appendix: Sources` onto each placed task, describing any further task for placement rather than creating it. Coordinators (`plugins/ida/agents/ida.md`, `plugins/crew/CORE.md`) relay unchanged and compose before dispatch; executors claiming an uncomposed task compose first (`plugins/crew/agents/james.md`, `plugins/crew/skills/pull/SKILL.md`).
   - **Compose once**: Recurring jobs have their steps composed once onto their tracking task (or recurring prompt) and reuse them until the ask or acceptance changes.

### Delivery, Leakage, and Placement

- **Audience**: Every interactive session given work (`CORE.md`), workflow composer (`bayard`, `/reify`), task placement (`pauli`, `/q`, `/decompose`), and coordinating/executing callers (`ida.md`, `james.md`, `/pull`).
- **Delivery**: `bayard.md` (with `receiver_check: custom` omitting the generic prepend across `claude`, `agy`, and `openclaw`) and `pauli.md` (receiving the `do-one-thing` prepend on `claude` and `agy`) build into `dist/crew-{claude,agy,openclaw}` and `dist/cowork/crew` (`read`: `specs/agents/startup-core-routing.md`; runtime `inferred`); `reify`, `q`, `decompose`, and `pull` skills pass through to all clients (`read`), with `wf-reconcile.md` synced to the workflow store (`observed`); `ida.md` builds across `ida-{claude,agy,openclaw}` (`read`); `plugins/crew/CORE.md` injects on `SessionStart` for interactive Ida, `crew`-role, and unnamed interactive sessions (`observed` on hosted project sessions, otherwise `read`). Named subagents and dispatched task sessions don't get `CORE.md`; they carry composed steps in their brief or task, or compose at claim time through `james.md` and `pull/SKILL.md`.
- **Leakage**: Face Ida loads `ida.md` without briefing crew agents directly (inert), and `CORE.md` reaches sessions asked only a question, which its last sentence sends straight to the answer. Zero edits to universal axioms (`plugins/crew/rules/`).
- **Placement**: Brief filtering and composition rules live in `bayard.md` and `reify/SKILL.md`; minting and `"needing composition"` reporting live in `pauli.md`, `q/SKILL.md`, and `decompose/SKILL.md`; and coordinator relay/compose-once rules sit at the point of use in `ida.md` and `CORE.md`, conforming to [ADR 0015](0015-reference-instructions-by-function.md).

### Consequences

- Good, because each evaluated composition failure class is closed at its source, only placement creates tasks (allowing `/q` to reshape work freely before composition), and `bayard`'s brief-check narrowing no longer collides with top-of-prompt injection.
- Bad, because new tasks take two hops (placement, then composition) before dispatch, and the task server can mark leaf tasks ready immediately after placement -- relying on caller ordering and claim-time composition (`james.md`, `pull/SKILL.md`) to ensure steps exist before work runs.
- Bad, because the owner-directed in-session urgency override can bypass workflow-composed reviews on hard-to-undo general requests worded as urgent in-session (this record does not claim the owner weighed that cost).
- **What would show this decision wrong**: Compositions repeating caller status notes, loaded session rules, or unrequired gates; user-quoted limits or workflow-required steps being dropped; `bayard` creating tasks, reading non-workflow subject files, or bouncing briefs over caller process detail alone; tasks running uncomposed; or recurring jobs re-composing on unchanged asks.

- **What would show the startup line wrong**: Sessions given work starting it without a workflow, plain questions going through composition, or sessions handing back without accounting for their criteria.

## History

- **2026-12-25**: Built across `bayard.md`, `reify/SKILL.md`, `pauli.md`, `q/SKILL.md`, `decompose/SKILL.md`, `ida.md`, `CORE.md`, and [ADR 0009](0009-reverse-reify-and-reviewed-task-plans.md) (`e7e3161e3`, `bc52ae084`, `b12886eb8`), conformed to [ADR 0015](0015-reference-instructions-by-function.md) positive functional wording, reconciled with [ADR 0017](0017-two-ida-receipt-checking-chain.md) locked goal/criteria pass-through, excluded workflow questions and finished-work checks from the single-lookup direct path, added `crew:reify`/`crew:library` own-skill bindings and `wf-reconcile.md` router triggers (`rc.27`), and tightened workflow-only read isolation (`rc.28`).
- **2026-12-26**: Paired with [ADR 0011](0011-receivers-send-back-unfaithful-briefs.md)'s `receiver_check: custom` build-only opt-out on `plugins/crew/agents/bayard.md` (`550d1d7ca`) after `rc.29` `b1c` showed the prepended generic `do-one-thing` paragraph overriding `bayard.md`'s brief check.
- **2026-12-28**: Widened the `CORE.md` line from coordinator and recurring jobs to every session given work, at the owner's direction; until then a session doing its own work was not told to compose.

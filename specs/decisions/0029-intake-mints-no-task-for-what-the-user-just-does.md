---
status: proposed
date: 2026-12-29
decision-makers: framework maintainers
---

# Intake Mints No Task for What the User Just Does

## Context and Problem Statement

On 2026-12-29 the owner cancelled 46 open tasks by name and ruled that they were not tasks (paraphrased from private records per `data-boundaries`). They were of five kinds: an errand or chore the owner simply does, a single purchase, one option of a choice not yet made, a step of a job that already had its own task, and a check an agent thought the owner should make. A first pass over the rest of the graph found 36 more of the same kinds. The owner then directed that the rules which let such tasks be created be found and removed.

The class is wider than those tasks. A task graph is where delegated work and the user's decisions are tracked. Every node that is neither costs the user attention each time the graph is read, ranked or drawn, and the user is the one who has to cull it.

Tasks do not record which instruction made them, so no cancelled task can be traced to one line. Reading the shipped text for what permits the class finds one sentence. The task-intake skill (`plugins/crew/skills/q/SKILL.md`, `## Authority and Headless Intake`) tells an agent reading mail or phone capture to `capture action/drafts`. `action` has no limit: a notice to renew something, a parcel to collect and a form to fill are all "action", so each becomes a task. The same skill already says, for asks in general, to create tasks "only for items adding a concrete deliverable or decision" and never to "assign a task to the user or word it as needing them". The headless sentence is the one place that does not carry those limits.

A second gap sits beside it. `Search first and check fit` lets intake "reopen a closed item only for the same deliverable". A task the user cancelled is closed, so a later run that meets the same mail may reopen it.

### Goal, Principles, and Classification

- **Goal**: The task graph holds work an agent carries out and decisions the user makes, and nothing the user ruled out comes back.
- **Principles served (`specs/VISION.md`)**: `Authority is what was asked` (unattended capture mints only what the user's recorded goals and rulings call for), `Subtract before adding` (sharpen the one sentence instead of adding a rule file), `General, never specific`, `Simple wins`. It keeps the purpose's `nothing lost`: what is not minted is still reported.
- **Classification**: **`rule`** (`specs/FRAMEWORK-CHANGE.md` step 2), because it changes what task intake may mint. No axiom changes.
- **Enforcement review (`.agents/rules/enforcement-changes.md`)**: instructions only, the lightest kind. No hook and no code.

## Considered Options

- **Option 1: Change nothing.** Headless intake keeps minting a task for every actionable message, and the user keeps culling them.
- **Option 2: Clarify existing text (chosen).** Bound `action` in the headless sentence by the limits the skill already states, say where the rest goes, and close the reopen gap in `Search first and check fit`.
- **Option 3: A new rule file or axiom on what a task is.** It would reach every session, most of which never mint. The limits already exist in the skill that mints; the gap is one sentence that omits them.
- **Option 4: A check in the knowledge-base server that rejects such tasks.** Whether something is an errand is a judgment about prose, which code must not make (`Agents judge; mechanisms deliver`).
- **Option 5: Remove email and mobile capture from intake.** It also removes decision records for opportunities and drafts of replies, which nobody asked to lose.

## Decision Outcome

Chosen option: **Option 2**.

1. **Headless capture mints only delegated work, drafts and decisions.** In `## Authority and Headless Intake`, `capture action/drafts` becomes: capture `action` only as work an agent carries out, a draft, or a decision record.
2. **What the user simply does is reported, not minted.** The same bullet says: mint nothing for what the user does themselves (an errand, a chore, a purchase, a notice to act on); give it one line in the run's report, and add it to a list the user already keeps where one fits.
3. **A cancellation by the user is a ruling.** `Search first and check fit` gains: never reopen an item the user cancelled, and never mint another for the same thing.

The examples in item 2 name kinds, not incidents. Which message is an errand stays with the agent's judgment.

### Delivery, Leakage, and Placement

- **Audience**: every session that mints tasks from mail or phone capture without the user present, and every session that searches before minting.
- **Delivery**: `plugins/crew/skills/q/SKILL.md` is built into each client's plugin bundle by `build/build.py` (`read`; runtime `inferred`). It reaches a session when the task-intake skill is loaded: by the knowledge-base keeper, whose definition has it place and mint with that skill (`plugins/crew/agents/pauli.md`, `read`), and by any session that invokes the skill directly (`observed`: a session running the synced 2.2.0 plugin loaded the skill and its text carried the sentence changed here).
- **Leakage**: a session that loads the skill for an ask the user typed reads the headless bullet too, as it does today. The bullet opens "For email or mobile capture", so it does not bind that session. None beyond that.
- **Placement**: the sentence that grants the capture is the one place every minting session reads at the moment it mints. `plugins/crew/CORE.md` loses because it reaches every interactive session and none of the headless workers. A deployment's own email or daily workflows live in its workflow store, outside this repository, and carry their own wording; the owner's deployment corrected those on 2026-12-29.

### Consequences

- Good, because the headless path now carries the same limits as every other intake path, in one sentence, with nothing new to maintain.
- Good, because a user's cancellation holds across later runs.
- Bad, because something the user wanted tracked as a task may be reported in one line and missed. The run's report and the user's own lists are the only record of it.
- Bad, because "what the user simply does" is a judgment, and agents will draw the line differently.
- **What would show this decision wrong**: a headless intake run after this ships mints errand or single-purchase tasks again; a cancelled task comes back; or the user finds that something they needed was reported and lost.

## History

- **2026-12-29**: Proposed after the owner cancelled a batch of tasks that were not tasks and directed that the rules permitting them be removed.

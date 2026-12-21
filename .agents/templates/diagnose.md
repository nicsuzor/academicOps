---
id: diagnose
title: Diagnose a framework fault
type: template
alias: [wf-learn-polecat, aops-wf-instruction-trace]
description: 'Crew: diagnose a framework fault from its record, and trace how a window of the user''s instructions became tasks and which workflows they were composed from.'
---

## What this template does

Diagnoses a framework fault as a bare worker would, with no plugin skills. It carries the diagnosis procedure of the `learn` skill so a polecat can run it.

## Procedure

1. **Gather the record**: Read the instances the task lists. For traced sessions, query Phoenix spans. For a container that died, read the polecat event log and container records through the polecat tools. Anything unreachable is stated as unreachable, never guessed; if nothing at all can be read, stop and release `failed` with what was tried.
2. **Name the fault in active voice**: Name the acting role or component, quote the exact instruction, contract or tool gap that led to the failure, and state the framework defect. An agent's own explanation of why it acted is a story to check against the record, never the cause. Auth failures are configuration failures: stop and report, file nothing.
3. **Generalise**: State the general bug (the mechanism that will produce more like this instance) and the verification miss (the existing control that should have caught the class, and why it did not; search before claiming none exists).
4. **Remedy at the lowest effective tier**: Classify each remedy as a bug fix at source or a recurring local-rule proposal. Tiers, lowest first: project workflow or instruction; user-tier workflow; universal workflow; framework enforcement issue (last resort). Fix or route each remedy as a task or pull request; never leave an unrouted prose proposal. Issues or pull requests outside the owner's GitHub organisation are a reserved action (Exception 1 in `exercise-authority`): draft them scrubbed of names, credentials, private paths and PKB or session IDs, and record them as a reserved action, as `plugins/crew/rules/allow/exercise-authority.md` says (read it there: workers load no rules).
5. **Record**: Return findings (evidence, root cause, verification miss, typed remedy with its destination) in the run report or release summary (or the task's `## Output` destination if named; never write logs into the task body). Knowledge notes never hold bug logs.

## Completion

Release `done` once remedies or follow-ups are recorded and routed; `failed` if the record could not be read.

## Tracing instructions into tasks

**Covers:** showing how the user's instructions turned into tasks on the graph. Starts from a sample of their instructions over a window (default: the last 2 days), and for each one names the tasks created from it and the workflows those tasks were composed from. Select when the user or an agent needs to audit the path from an ask to the graph.

**When not to select:** finding ideas that were never filed; one session's tool calls (use `/phoenix`).

**Input:** a window (default: the last 2 days, AEST). A run brief needs only: "Read `aops-wf-instruction-trace` from the PKB and follow its steps for <window>."

**Output:** the trace table and run report in the release summary (or the task's `## Output` destination if named; never written into the task body). Nothing else on the graph changes.

### Steps

#### 1. Pull and filter instructions

Pull every input prompt, strip agent traffic and thread the asks across the window. Keep each ask's source (Telegram, terminal, agy), its message id or session id, and its UTC and AEST time.

#### 2. Sample

Choose a sample of asks across the whole window that covers each source and each day present. State the sample size, the population size, and how the sample was chosen.

#### 3. Find the tasks each ask produced

For each sampled ask, find the tasks created from it:

- tasks whose body or frontmatter cites the ask's channel message id (`tg <n>`, `Telegram msg <n>`) or the session that received it;
- tasks created in that session, or in sessions it dispatched to, after the ask;
- tasks the agent's reply to the ask names.

Name each task's title, id and status. Give an ask that produced no task the label `no task`, with how it was handled: done in session, answered, or dropped.

#### 4. Name the workflows

For each task found, read its `## Appendix: Sources` section and list the workflow templates and skills it was composed from. Where a task has no such section, record `not recorded`.

#### 5. Report

Include the trace table in the run report:

| Ask (recomposed, with source, id and AEST time) | Tasks (title, id, status) | Workflows |
| - | - | - |

Follow the table with: the sample method from step 2; counts of asks with tasks, with `no task`, and tasks with `not recorded` workflows; and every ask whose matching was uncertain, with the reason.

### Exit criteria

- Every sampled ask has a row.
- Every task cited exists on the graph under the id given.
- No ask is quoted verbatim; each is recomposed by meaning and distinctions and cited by id. Restatements are judged by fidelity to meaning and distinctions.

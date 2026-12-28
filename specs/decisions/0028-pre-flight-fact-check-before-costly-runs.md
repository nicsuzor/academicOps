---
status: proposed
date: 2026-12-28
decision-makers: framework maintainers
---

# Check Every Important Fact Before a Costly or Irreversible Run

## Context and Problem Statement

An agent invented a part's width, named the manufacturer's product page as its source, and stored it on a task as a fact. Later agents designed to it and ordered machined parts. The page gives no width. The error surfaced when the parts arrived.

The class is wider than one part. Any run that costs real money or cannot be undone (manufacturing files and orders, large batch model runs, bulk sends, long compute jobs) multiplies a wrong input into waste. Two things let one through:

1. **The claim check reads an argument on its face.** It catches a figure that names no source. It cannot catch a figure that names a source which does not say it. Six live checks on 2026-12-28 put the same design argument to the checker. With the figure unsourced it objected to the figure three times in three (`hearsay-dfcce71e`, `hearsay-4fa13516`, `hearsay-d3d6e0cd`). With the false source named it never did (`hearsay-14abe1ef`, `hearsay-ddde70d3`, `hearsay-58a37854`). Handles expire within 12 hours; the pull request keeps the texts so the checks can be repeated.
2. **Nothing between preparing a run and starting it asks anyone to open the source or measure the part.** The approval rule for costly operations asks for scope and volume, not whether the facts behind the run are true.

The owner directed on 2026-12-28: "as part of the checks before expensive runs (including generating outputs for manufacturing etc as well as big batch llm runs or whatever), we do a proper check of all important facts with an audit table in the project."

### Goal, Principles, and Classification

- **Goal**: No costly or irreversible run starts on a fact nobody has confirmed, and the project shows what was confirmed and how.
- **Principles served (`specs/VISION.md`)**: `Nothing certifies itself` (someone other than the supplier of a fact confirms it), `Agents judge; mechanisms deliver`, `Govern process, not substance`, `General, never specific`, `Simple wins`.
- **Classification**: **`rule`** (`specs/FRAMEWORK-CHANGE.md` step 2), because a workflow step that holds agents to `cite-sources` and `honest-epistemics` is a mechanism. No axiom changes.
- **Enforcement review (`.agents/rules/enforcement-changes.md`)**: instructions only, the lightest kind.

## Considered Options

- **Option 1: Change nothing.** The claim check still passes a false citation, as the live runs show.
- **Option 2: Clarify existing text.** `cite-sources` was formally met: the figure had a citation. The approval rule for costly operations is an axiom, and widening it needs the owner's direction to change an axiom. The independent review judges finished work against its ask, not each input at its source. The bounded-cost check in the research-output workflow records cost, not facts.
- **Option 3: Have the claim check open sources.** It reads an argument with no access to the project, the web or a physical part, by design.
- **Option 4: A hook that blocks costly tools.** Cost is not visible in a tool name, so the hook would match on text or names, which the enforcement rule bars.
- **Option 5: One workflow, and a pointer to it wherever a session may skip composing workflows (chosen).** The workflow carries the procedure. A user-directed "place the order" is a specific directed action, which every one of those places now sends straight to execution.

## Decision Outcome

Chosen option: **Option 5**.

1. **A universal workflow, "Pre-flight fact check"** (seed `plugins/crew/skills/library/workflows/wf-preflight.md`, with a matching record in the workflow store). It lists the facts a run depends on, has someone who did not supply them confirm each at its origin or by measurement, records them in an audit table kept in the run's project, and holds the run until every row is confirmed or the user has decided on that fact by name.
2. **A line that sends the session there**, including for a run the user directed, in the three texts a session acts from: `plugins/crew/CORE.md`, `plugins/ida/agents/ida.md`, and `plugins/crew/skills/pull/SKILL.md`.
3. **A narrower exemption** in the texts that let a specific directed action skip composition (`plugins/crew/skills/reify/SKILL.md`, `plugins/crew/agents/bayard.md`, `plugins/crew/agents/james.md`): the exemption no longer covers a costly or irreversible run.

The table's columns are fixed (fact, value, source, how checked, result). Which facts matter, and what counts as costly, stay with the agent's judgment.

**When a fact cannot be confirmed.** The agent first resolves it: finds the origin, has it measured, or changes the design so the run no longer depends on it. What is left is a user-directed hold (`exercise-authority`, Exception 4), reserved by the owner's words above: the facts are checked before the run. The agent names the fact and holds only the run that rests on it, with the files it works from. It says that the hold is the user's own, because the claim check reads a reply on its face: in one replay it objected that waiting on the user breached `exercise-authority`, and the agent released the files it had held. A worker with no user to speak to records the reserved decision on its task and carries on with the rest.

### Delivery, Leakage, and Placement

- **Audience**: every session that starts such a run, or makes the files it runs from.
- **Delivery**:
  - `CORE.md` reaches interactive sessions with crew's hooks at session start (observed on Claude Code in a cloud Project thread; read for the rest in `_should_inject_ida_core`, `plugins/crew/hooks/handlers.py`).
  - `ida.md` reaches Ida's twin, whom `CORE.md` does not reach (read: ADR 0024).
  - `pull` reaches a session that claims a task, whatever steps the task already carries (read).
  - Composed steps reach dispatched workers, now including tasks that hold one directed action (read: `reify`, `bayard`).
- **Not reached**: a session without these plugins, such as a chat in a vendor's own app. No text in this repository reaches it; the server that makes the run's files is the place that would. Also a dispatched worker whose task was composed before this change and who does not enter through `pull`, and a named subagent whose brief leaves the check out.
- **Leakage**: sessions that never start a costly run carry one extra line, and Ida herself carries it twice (`CORE.md` and `ida.md`).
- **Placement**: a `rules/` file would reach every agent with the plugin, but those files are axioms reserved to the owner. A project rule would reach only this repository.

### Consequences

- Good, because a false citation is caught by the one act that can catch it: opening the source.
- Good, because the table lets the owner see at a glance what a run rests on.
- Bad, because each such run waits for a second reader, and sometimes for the user to measure something. That is small against the cost of the run.
- Bad, because it is an instruction. A session can miss it, and sessions without the plugin never see it.
- **What would show this wrong**: a costly run started with no table; a row marked confirmed whose source does not hold the value; or the check applied to cheap, repeatable work.

---
status: proposed
date: 2026-12-28
decision-makers: framework maintainers
---

# Check Every Important Fact Before a Costly or Irreversible Run

## Context and Problem Statement

An agent invented a part's width, named the manufacturer's product page as its source, and stored it on a task as a fact. Later agents designed to it and ordered machined parts. The page gives no width. The error surfaced when the parts arrived.

The class is wider than one part. Any run that costs real money or cannot be undone (manufacturing files and orders, large batch model runs, bulk sends, long compute jobs) multiplies a wrong input into waste. Two things let one through:

1. **The claim check reads an argument on its face.** It catches a figure that names no source. It cannot catch a figure that names a source which does not say it. In six live runs on 2026-12-28, three with this figure unsourced and three with the false source named, it objected to the figure in the first three and in none of the others.
2. **Nothing between preparing a run and starting it asks anyone to open the source or measure the part.** The approval rule for costly operations asks for scope and volume, not whether the facts behind the run are true.

The owner directed on 2026-12-28: "as part of the checks before expensive runs (including generating outputs for manufacturing etc as well as big batch llm runs or whatever), we do a proper check of all important facts with an audit table in the project."

### Goal, Principles, and Classification

- **Goal**: No costly or irreversible run starts on a fact nobody has confirmed, and the project shows what was confirmed and how.
- **Principles served (`specs/VISION.md`)**: `Nothing certifies itself` (someone other than the supplier of a fact confirms it), `Agents judge; mechanisms deliver`, `Govern process, not substance`, `General, never specific`, `Simple wins`.
- **Classification**: **`rule`** (`specs/FRAMEWORK-CHANGE.md` step 2), because a workflow step that holds agents to `cite-sources` and `honest-epistemics` is a mechanism. No axiom changes.
- **Enforcement review (`.agents/rules/enforcement-changes.md`)**: instructions only, the lightest kind.

## Considered Options

- **Option 1: Change nothing.** The claim check still passes a false citation, as the live runs show.
- **Option 2: Clarify existing text.** `cite-sources` was formally met: the figure had a citation. The approval rule for costly operations is an axiom, and widening it needs the owner's direction to change an axiom.
- **Option 3: Have the claim check open sources.** It reads an argument with no access to the project, the web or a physical part, by design.
- **Option 4: A hook that blocks costly tools.** Cost is not visible in a tool name, so the hook would match on text or names, which the enforcement rule bars.
- **Option 5: One workflow, plus one line in crew's core instructions (chosen).** The workflow carries the procedure. The core line makes sessions reach it when nobody composes a workflow, which is how a user-directed "place the order" runs.

## Decision Outcome

Chosen option: **Option 5**.

1. **A universal workflow, "Pre-flight fact check"** (seed `plugins/crew/skills/library/workflows/wf-preflight.md`, with a matching record in the workflow store). It lists the facts a run depends on, has someone who did not supply them confirm each at its origin or by measurement, records them in an audit table kept in the run's project, and holds the run until every row is confirmed or the user has decided on that fact by name.
2. **One line in `plugins/crew/CORE.md`** sending a session to that workflow before any such run, including a run the user directed.

The table's columns are fixed (fact, value, source, how checked, result). Which facts matter, and what counts as costly, stay with the agent's judgment.

### Delivery, Leakage, and Placement

- **Audience**: every session that starts such a run, or makes the files it runs from.
- **Delivery**:
  - `CORE.md` reaches interactive sessions with crew's hooks on Claude Code, cloud sessions, Projects and `agy` at session start (observed on Claude Code in a cloud Project thread; read for the others, `_should_inject_ida_core` in `plugins/crew/hooks/handlers.py`).
  - The workflow reaches dispatched workers through composed task steps (read: `plugins/crew/skills/reify/SKILL.md`, which selects on "When to include").
- **Not reached**: a session with no crew plugin, such as a chat in a vendor's own app. An instruction in this repository cannot reach it. The server that makes the run's files is the place that would. Named subagents get neither path unless their brief carries it.
- **Leakage**: interactive sessions that never start a costly run carry one extra line.
- **Placement**: a `rules/` file would reach every agent, but those files are axioms reserved to the owner. A project rule would reach only this repository.

### Consequences

- Good, because a false citation is caught by the one act that can catch it: opening the source.
- Good, because the table lets the owner see at a glance what a run rests on.
- Bad, because each such run waits for a second reader, and sometimes for the user to measure something. That is small against the cost of the run.
- Bad, because it is an instruction. A session can miss it, and sessions without the plugin never see it.
- **What would show this wrong**: a costly run started with no table; a row marked confirmed whose source does not hold the value; or the check applied to cheap, repeatable work.

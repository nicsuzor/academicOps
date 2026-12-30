---
status: proposed
date: 2026-12-29
decision-makers: framework maintainers
---

# Session Exit Saves Normal Tasks Without Resumption Prompts

## Context and Problem Statement

The session exit and handover skill ([`plugins/crew/skills/dump/SKILL.md`](../../plugins/crew/skills/dump/SKILL.md)) accumulated two linked defects:

1. **Multi-bullet resumption-prompt instructions**: Step 5 instructed agents to write a peer-briefing "resumption prompt" in user voice on `partial` or `in_progress` handovers (opening with the ask, goal, requirements, user decisions, and one-line summaries of considered options). When users invoked `/dump` to pause unfinished work and save a task to pick up later, agents wrote multi-paragraph first-person `## Resumption Prompt` and `## Next step` sections directly into task bodies alongside standard intake sections (`## Ask`, `## Goal`, `## Context`, `## Acceptance`, `## Pointers`), duplicating the task body in non-schema prose.
2. **Missing open-task placement path and duplicated ceremony**: Step 2 covered only immediately-closed retroactive wrap-up records and no longer referenced the task-placement skill ([`plugins/crew/skills/q/SKILL.md`](../../plugins/crew/skills/q/SKILL.md)), while restating tracker-boundary, pre-mint review exemption, and stub rules already owned by task placement. Steps 4-6 also repeated tracker status rules, external-summary checks redundant with `## Output`, per-step `Evidence:` boilerplate, and a nine-field handover checklist.

On 2026-12-29, after observing an unfinished task bloated with a `## Resumption Prompt` section on handover (with a literal search and direct reads in the private knowledge base finding three open tasks carrying `## Resumption Prompt` sections), the owner directed removing resumption-prompt instructions from the `dump` skill so it saves normal tasks following normal task-creation procedures, and cutting unnecessary handover clutter.

### Goal, Principles, and Classification

- **Goal**: Session exit and handover persists work, saves or updates any open or wrap-up task through the normal task-placement procedure with standard intake sections only, captures durable facts in canonical records, releases claimed tasks, and emits a concise handover report without resumption prompts or duplicated tracker prose.
- **Principles served ([`specs/VISION.md`](../VISION.md))**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Agents judge; mechanisms deliver`, `Say what and why, not how`, `Authority is what was asked`, and `Current state only`.
- **Classification**: **`instruction or feature`** ([`specs/FRAMEWORK-CHANGE.md`](../FRAMEWORK-CHANGE.md) step 2) -- changes what the `dump` skill tells agents to do at session exit, with no rule, axiom, or hook changes.

## Considered Options

- **Option 1: Change nothing** -- Keeps the four-bullet resumption-prompt instructions and the missing open-task placement route, so interactive handovers keep writing non-schema `## Resumption Prompt` walls of text onto tasks and bypassing task placement.
- **Option 2: Cut resumption prompts and duplicated ceremony from `dump/SKILL.md`, and route task saving through the task-placement skill (chosen)** -- Removes all resumption-prompt instructions, merges redundant summary/next-step ceremony into a concise handover report, trims rules already owned by the task-placement skill and task-graph guide, and directs both unfinished work and untracked wrap-up records through the task-placement skill so tasks carry standard intake sections only.
- **Option 3: Add a task-body schema validator or hook rejecting `## Resumption Prompt` sections** -- Rejected under `Agents judge; mechanisms deliver`, `Subtract before adding`, and [`.agents/rules/enforcement-changes.md`](../../.agents/rules/enforcement-changes.md): removing the instruction that causes the defect fixes the class with zero enforcement code.

## Decision Outcome

Chosen option: **Option 2**.

Rewrite [`plugins/crew/skills/dump/SKILL.md`](../../plugins/crew/skills/dump/SKILL.md) to five concise steps conforming to [ADR 0015](0015-reference-instructions-by-function.md) and the instruction authoring standard (omitting resumption-prompt instructions outright without adding standalone prohibitions):

1. **Emergency stop and routine save**: Retain the emergency-stop sequence (stop immediately, instruct active subagents to return current state, cancel timers and background tasks) and Step 1 (stage specific modified files without bulk-staging, commit, and push or persist deliverables to `## Output`, confirming pushed commits against the remote with any equivalent authorized remote or tracker tool per [ADR 0014](0014-equivalent-tools-are-not-workarounds.md)).
2. **Normal task placement for open and wrap-up work**: Replace the retroactive-only Step 2 with a concise directive routing both unfinished work to pick up later and an untracked interactive single wrap-up record (when repo files changed or a significant operational fault was resolved, exempting routine pings and minor edits) through the task-placement skill and the tracker's task schema, carrying standard intake sections only (releasing a completed wrap-up record `done` with evidence, which needs no composition). Retain the container-worker unassigned-file breach rule (record the breach rather than minting retroactive tasks; release `partial` or `failed` when holding task-tracker access, else report in final output for reconciliation). Leave tracker boundaries, pre-mint review exemptions, and stub rules in [`plugins/crew/skills/q/SKILL.md`](../../plugins/crew/skills/q/SKILL.md).
3. **Durable facts**: Keep the [ADR 0009](0009-reverse-reify-and-reviewed-task-plans.md) repo-versus-knowledge-base canonical routing concisely (fold settled decisions, constraints, verified current state, and corrections with source pointers into the canonical repository doc/decision record or canonical knowledge-base note in place, or include them in the release summary when shared writes are unavailable).
4. **Release claimed tasks, children first**: Refetch current state, tick met `## Acceptance` items in place, and release claimed tasks per the tracker's release guide and [`specs/enforcement/task-contract.md`](../enforcement/task-contract.md) with the handover report as `summary`:
   - `done`: all in-scope criteria verified and delivered to the durable destination in `## Output` (exit without waiting for CI, review, merge, or deployment).
   - `partial`: unfinished in-scope worker acceptance items or an unreachable post-exit criterion remain (finish reachable work, cite the gap in `reason`; never for user-side post-release waits).
   - `failed`: checks, review, or a mandatory workflow precondition failed (record evidence and root cause).
   - `cancelled` if obsolete; `review` only for a prepared reserved decision (`exercise-authority`); leave `in_progress` unreleased only for an active successor.
5. **Concise handover report (no resumption prompt)**: Delete the old Step 5 (`Summary and next step` and all four resumption-prompt bullets) and per-step `Evidence:` boilerplate. Emit concise plain prose stating the ask (or task ID holding `## Ask`), status, outcome with primary evidence for each criterion, pointers to saved artifacts, durable facts, and any existing dependent or follow-up tasks, plus open gaps or broken steps -- saving bulky evidence to a durable place and citing it.

Update the skill frontmatter `description` to match ("filing or updating tasks through task placement" instead of "minting retroactive tasks").

### Delivery, Leakage, and Placement

- **Enforcement map**: Checked `specs/enforcement/`; no separate deployment enforcement map exists (`read`).
- **Audience**: Interactive sessions and container workers running session exit and handover (`dump`, invoked directly or at the end of `pull`).
- **Delivery**: `plugins/crew/skills/dump/SKILL.md` (`read`) builds via `build/build.py`, `build/clients/{claude,agy,openclaw}.py`, and `build/marketplace.py` (`read`) into `dist/crew-{claude,agy,openclaw}/skills/dump/SKILL.md`, `dist/cowork/crew/skills/dump/SKILL.md`, `dist/openclaw/crew/skills/dump/SKILL.md`, and `dist/plugins/crew/skills/dump/SKILL.md` (along with the packaged `dist/crew-{claude,agy,openclaw}.tar.gz`, `dist/cowork/crew-v<version>.zip`, and `dist/openclaw/crew-v<version>.zip` archives; `build/clients/agy.py` `_adapt_skills` strips `ida:`/`crew:` prefixes from `skills/**/*.md`). Its frontmatter description loads at session start as a skill router and its body loads when invoked (`inferred` across clients until plugin updates install). No other shipped file in the repository carries resumption-prompt instructions (`observed` via repository grep).
- **Leakage**: None beyond existing `crew` plugin sessions (its frontmatter description already routes on those sessions; shortening the body reduces token load when invoked). Public/private data-boundary leakage: none.
- **Placement**: Editing `plugins/crew/skills/dump/SKILL.md` in place removes the defective instructions at their single canonical source and delegates task creation to the task-placement skill (`plugins/crew/skills/q/SKILL.md`).

### Consequences

- Good, because handovers save normal tasks through standard intake without duplicated first-person `## Resumption Prompt` sections, and `dump/SKILL.md` shrinks while keeping single-source-of-truth boundaries with task placement and the task-graph guide.
- Bad, because a session releasing a task `partial` without updating the task or filing a follow-up relies on the task body and concise handover report rather than a separate resumption prompt.
- **What would show this decision wrong**: Agents continuing to write `## Resumption Prompt` or `## Next step` handover prose into task bodies at exit, unfinished work being lost on `/dump` because no open task is saved or updated, or container workers minting retroactive tasks instead of recording unassigned-file breaches.

## History

- **2026-12-29**: Initial decision removing resumption-prompt instructions and duplicated ceremony from `plugins/crew/skills/dump/SKILL.md` and routing task creation/updates through the task-placement skill.

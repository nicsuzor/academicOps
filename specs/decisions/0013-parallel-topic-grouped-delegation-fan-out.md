---
status: accepted
date: 2026-12-24
decision-makers: framework maintainers
---

# Fan Independent Asks Out in Parallel to Topic-Grouped Subagents in Ida's Twin

## Context and Problem Statement

Ida and her twin share a single agent definition ([`plugins/ida/agents/ida.md`](../../plugins/ida/agents/ida.md)). While the shared header required keeping components of a multi-topic message distinct, the twin's delegation block originally gave no instruction to dispatch independent topics concurrently or keep dependent steps sequential -- inviting either sequential bottlenecking, stuffing unrelated topics into one subagent context, or face Ida splitting one multi-topic message across multiple twins while a twin launched dependent cross-role steps (`pauli` and `james`) at the same time. How should `plugins/ida/agents/ida.md` direct topic-grouped parallel fan-out inside Ida's twin without breaking [ADR 0011](0011-receivers-send-back-unfaithful-briefs.md)'s anti-micromanagement contract or mis-ordering dependent cross-role work?

### Goal, Principles, and Classification

- **Goal**: Direct face Ida to hand a single multi-topic user message to one twin, and direct Ida's twin to launch genuinely independent topics concurrently in topic-grouped subagents while keeping tightly related work together and running dependent cross-role steps sequentially through clean receipt checks.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Say what and why, not how`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, `Know before changing`, and `Current state only`.
- **Classification**: **`instruction`** (`instruction or feature` under `specs/FRAMEWORK-CHANGE.md` step 2) -- refines persona delegation guidance in `plugins/ida/agents/ida.md` with zero changes to universal axioms (`plugins/crew/rules/`), tool allowlists, hooks, or build code. Instructions alone are the lightest layer because judging topic independence and cross-role dependencies is semantic judgment (`.agents/rules/enforcement-changes.md`).

## Considered Options

- **Option 1: Change nothing** -- Leaves multi-topic fan-out unstated in `## Ida's twin`, allowing sequential bottlenecking or single-subagent context bloat on multi-ask turns.
- **Option 2: Clarify and extend `plugins/ida/agents/ida.md` delegation and briefing guidance in place (chosen)** -- Keeps a multi-topic turn in one twin (`## Ida`), fans genuinely independent topics out concurrently in topic-grouped crew subagents while running dependent cross-role steps sequentially (`## Ida's twin`), and aligns the briefing rule (`splitting only along independent topics or roles`) from one canonical file across Claude Code, `agy`, and OpenClaw.
- **Option 3: Put parallel fan-out rules in `plugins/crew/rules/` or only in `ida.md`'s shared header** -- Placing fan-out in universal rules leaks coordinator framing into leaf receivers (`pauli`, `bayard`, `worker`), while leaving it solely in the shared header invites face Ida to spawn multiple twins for one message instead of one twin fanning out to crew.
- **Option 4: Add fixed concurrency caps, rigid splitting heuristics, or a mechanical topic-splitter hook** -- Violates `Simple wins`, `Say what and why, not how`, `Agents judge; mechanisms deliver`, and `.agents/rules/enforcement-changes.md`.

## Decision Outcome

Chosen option: **Option 2**, because one canonical instruction in `plugins/ida/agents/ida.md` reaches Ida's twin on every client, preserves `do-one-thing`'s split-brief protection without axiom changes, and prevents both sequential bottlenecking and premature dependent launches.

### Delegation Contract on `dev` (`plugins/ida/agents/ida.md`)

1. **One twin per multi-topic user message (`# Ida` and `## Ida`)**: Face Ida sends a single multi-question or multi-topic user message to **one** twin so that twin fans independent topics out in parallel to crew subagents and returns one combined **Argument** covering every topic for face Ida to summarize (spawning separate twins only for separate unrelated user turns, per [ADR 0017](0017-two-ida-receipt-checking-chain.md)).
2. **Parallel independent topics vs. sequential dependent roles (`## Ida's twin`, `Parallel vs. sequential` and `Foreground launch`)**: Ida's twin launches genuinely independent topics concurrently in one turn so each subagent keeps a focused context (passing `run_in_background: false` where accepted on blocking harnesses, which still executes multiple calls in one turn concurrently), while keeping tightly related work together and running dependent steps across roles (`crew:bayard`, `crew:pauli`, `crew:james`) **sequentially** -- waiting for the upstream agent's report to pass a clean receipt check before launching its successor.
3. **Topic/role splitting without micromanagement (`## Ida's twin`, `Minimal brief`)**: Briefs paraphrase only when needed and split only along independent topics or roles, keeping every user limit and adding zero caller-prescribed search lists, tools, or formatting instructions. Under `plugins/crew/rules/none/do-one-thing.md` (`"Never send back a brief merely for ... leaving out whole parts of the ask the sender split off"`), receivers accept topic-split briefs cleanly.

### Delivery, Leakage, and Placement

- **Audience**: Face Ida (for single-twin multi-topic hand-off) and Ida's twin (for parallel topic-grouped crew dispatch) across Claude Code, Cowork, `agy`, and OpenClaw.
- **Delivery**: `plugins/ida/agents/ida.md` (`read`) builds into `dist/ida-claude/agents/ida.md` and `dist/cowork/ida/agents/ida.md` (`build/clients/claude.py`, `read`), `dist/ida-agy/agents/ida.md` and `dist/plugins/ida/agents/ida.md` with `ida.agy.yaml` `tools:` overlay and `ida:`/`crew:` prefix stripping (`build/clients/agy.py`, `read`), and `dist/ida-openclaw/agents/ida.md` (`build/clients/openclaw.py`, `read`). Parallel foreground crew fan-out in one turn is `observed` on Claude Code `2.1.352` and async `agy` `1.6.4` (`rc.23`).
- **Leakage**: None outside `ida`-plugin sessions; `## Ida` and `## Ida's twin` are separated by the line-29 entry discriminator.
- **Placement**: `plugins/ida/agents/ida.md` is the single canonical body for Ida and her twin across all clients, avoiding cross-plugin leakage into `plugins/crew/rules/` and avoiding agent-file duplication.

### Consequences

- Good, because unrelated questions arriving in one turn execute concurrently with focused per-topic contexts while dependent workflow, placement, and verification chains stay strictly ordered.
- Good, because aligning `Minimal brief` (`splitting only along independent topics or roles`) resolves the contradiction that caused an earlier unreviewed edit (`59adf22d`) to be reverted (`9604b1cc3`).
- Bad, because judging whether sub-questions are genuinely independent or tightly coupled remains model-dependent, so an over-eager twin can fragment coupled work or a cautious twin can batch independent topics.
- **What would show this decision wrong**: Live multi-ask traces still serializing independent topics, face Ida spawning multiple twins for a single multi-topic turn, twins launching dependent cross-role steps concurrently before upstream receipt checks clear, or crew receivers rejecting legitimate topic-split briefs.

## History

- **2026-12-24**: Proposed after reverting an unreviewed direct edit (`59adf22d` -> `9604b1cc3`) that contradicted `ida.md`'s `"paraphrasing or splitting only when needed"` parenthetical and lacked dependency bounds.
- **2026-12-25**: Built (`825b21a98`), then refined in place alongside [ADR 0016](0016-composition-uses-the-brief-only-to-select-workflows.md) and [ADR 0017](0017-two-ida-receipt-checking-chain.md) to keep a single multi-topic turn in one twin and require sequential receipt-checked hand-offs for dependent cross-role steps after live runs observed twin-splitting and premature parallel cross-role launches.

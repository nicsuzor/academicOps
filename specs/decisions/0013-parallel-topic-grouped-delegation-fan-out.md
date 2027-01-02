---
status: accepted
date: 2027-01-02
decision-makers: framework maintainers
---

# Fan Independent Asks Out in Parallel to Topic-Grouped Subagents in Ida's Twin

## Context and Problem Statement

Ida and her twin share a single agent definition ([`plugins/ida/agents/ida.md`](../../plugins/ida/agents/ida.md)). Without clear delegation boundaries between Face Ida and Ida's twin, multi-topic requests risk sequential bottlenecking, stuffing unrelated topics into one helper context, Face Ida splitting one multi-topic message across multiple twins, or a twin launching dependent review or execution stages at the same time before upstream checks clear. How should `plugins/ida/agents/ida.md` direct topic-grouped parallel fan-out inside Ida's twin without breaking [ADR 0011](0011-receivers-send-back-unfaithful-briefs.md)'s anti-micromanagement contract or mis-ordering dependent multi-stage work?

### Goal, Principles, and Classification

- **Goal**: Direct Face Ida to hand a single multi-topic user message immediately in the background to one twin, and direct Ida's twin to launch genuinely independent topics concurrently in topic-grouped helper subagents while keeping tightly related work together and running dependent multi-stage steps sequentially through clean receipt checks.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Say what and why, not how`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, `Know before changing`, and `Current state only`.
- **Classification**: **`instruction`** (`instruction or feature` under `specs/FRAMEWORK-CHANGE.md` step 2) -- refines persona delegation guidance in `plugins/ida/agents/ida.md` with zero changes to universal axioms (`plugins/ida/rules/`), tool allowlists, hooks, or build code. Instructions alone are the lightest layer because judging topic independence and stage dependencies is semantic judgment (`.agents/rules/enforcement-changes.md`).

## Considered Options

- **Option 1: Change nothing** -- Leaves multi-topic fan-out unstated in `## Ida's twin`, allowing sequential bottlenecking or single-subagent context bloat on multi-ask turns.
- **Option 2: Clarify and extend `plugins/ida/agents/ida.md` delegation and briefing guidance in place (chosen)** -- Keeps a multi-topic turn in one background twin (`## Face Ida`), fans genuinely independent topics out concurrently in topic-grouped helper subagents while running dependent stages sequentially (`## Ida's twin`), and aligns topic-split briefs from one canonical file across Claude Code, `agy`, and OpenClaw.
- **Option 3: Put parallel fan-out rules in `plugins/ida/rules/` or only in `ida.md`'s shared header** -- Placing fan-out in universal rules leaks coordinator framing into leaf helper subagents, while leaving it solely in the shared header invites Face Ida to spawn multiple twins for one message instead of one twin fanning out to helpers.
- **Option 4: Add fixed concurrency caps, rigid splitting heuristics, or a mechanical topic-splitter hook** -- Violates `Simple wins`, `Say what and why, not how`, `Agents judge; mechanisms deliver`, and `.agents/rules/enforcement-changes.md`.

## Decision Outcome

Chosen option: **Option 2**, because one canonical instruction in `plugins/ida/agents/ida.md` reaches Ida's twin on every client, preserves topic-split brief fidelity without axiom changes, and prevents both sequential bottlenecking and premature dependent launches.

### Delegation Contract (`plugins/ida/agents/ida.md`)

1. **One background twin per multi-topic user message (`## Face Ida, on receiving an incoming user prompt`)**: Face Ida sends a single multi-question or multi-topic user message immediately in the background to **one** twin so that twin composes the workflow, fans independent topics out in parallel to helper subagents, and returns one combined **Argument** covering every topic for Face Ida to summarize (spawning separate twins only for separate unrelated user turns, per [ADR 0017](0017-two-ida-receipt-checking-chain.md)).
2. **Aggressive parallel subagent fan-out vs. sequential dependent stages (`## Ida's twin, on receiving a request`)**: Rather than running sequential searches, record reads, or repo passes in one thread, twin does as much work as possible in parallel subagents -- splitting every independent topic, lookup, record/repo slice, or check into topic-grouped helper subagents launched concurrently in a single turn on explicit complexity-matched models (lighter/faster models for bounded leaf slices, mid-tier default, flagship for hard judgment) and batching `hearsay_verify_claims` checks in parallel when multiple helpers return together. Tightly coupled edits stay together, and genuinely dependent stages (pre-flight audits, implementation, and fresh contextless read-only reviews on real built/rendered outputs) run **sequentially** after upstream receipt checks clear.
3. **Brief strictly with the ask**: Helper and reviewer briefs pass only that slice of the ask, its purpose, and any composed workflow, keeping every user limit and adding zero caller-invented steps, search lists, methods, or formatting instructions ([ADR 0011](0011-receivers-send-back-unfaithful-briefs.md)).

### Delivery, Leakage, and Placement

- **Audience**: Face Ida (for single-twin multi-topic hand-off) and Ida's twin (for parallel topic-grouped helper dispatch) across Claude Code, Cowork, `agy`, and OpenClaw.
- **Delivery**: `plugins/ida/agents/ida.md` (`read`) builds into `dist/ida-claude/agents/ida.md` and `dist/cowork/ida/agents/ida.md` (`build/clients/claude.py`, `read`), `dist/ida-agy/agents/ida.md` and `dist/plugins/ida/agents/ida.md` with default `agy` built-in tool mapping and `ida:` prefix stripping (`build/agents.py` and `build/tools.py`, `read`), and `dist/ida-openclaw/agents/ida.md` (`build/clients/openclaw.py`, `read`). Parallel helper fan-out in one turn is `observed` on Claude Code and `agy`.
- **Leakage**: None outside `ida`-plugin sessions; `## Face Ida` and `## Ida's twin` are separated by the entry discriminator at the top of `plugins/ida/agents/ida.md`.
- **Placement**: `plugins/ida/agents/ida.md` is the single canonical body for Ida and her twin across all clients, avoiding universal-rule leakage into `plugins/ida/rules/` and avoiding agent-file duplication.

### Consequences

- Good, because unrelated questions arriving in one turn execute concurrently with focused per-topic contexts while dependent workflow, pre-flight, and review stages stay strictly ordered.
- Good, because keeping single-twin background dispatch in Face Ida and parallel topic fan-out in twin cleanly separates user responsiveness from helper concurrency.
- Bad, because judging whether sub-questions are genuinely independent or tightly coupled remains model-dependent, so an over-eager twin can fragment coupled work or a cautious twin can batch independent topics.
- **What would show this decision wrong**: Live multi-ask traces still serializing independent topics, Face Ida spawning multiple twins for a single multi-topic turn, twins launching dependent stages concurrently before upstream receipt checks clear, or helper receivers rejecting legitimate topic-split briefs.

## History

- **2026-12-24**: Proposed after reverting an unreviewed direct edit (`59adf22d` -> `9604b1cc3`) that contradicted `ida.md`'s splitting clause and lacked dependency bounds.
- **2026-12-25**: Built (`825b21a98`), then refined alongside [ADR 0016](0016-composition-uses-the-brief-only-to-select-workflows.md) and [ADR 0017](0017-two-ida-receipt-checking-chain.md) to keep a single multi-topic turn in one twin and require sequential receipt-checked hand-offs for dependent stages.
- **2027-01-02**: Updated to current-state `plugins/ida` paths after `plugins/crew` consolidation ([ADR 0027](0027-ida-hooks-outbound-claim-check.md)), pairing immediate background Face-Ida twin launch with concurrent single-turn helper fan-out inside twin ([ADR 0017](0017-two-ida-receipt-checking-chain.md)).

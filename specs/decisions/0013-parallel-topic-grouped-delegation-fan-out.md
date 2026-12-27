---
status: accepted
date: 2026-12-24
decision-makers: framework maintainers
---

# Fan Independent Asks Out in Parallel to Topic-Grouped Subagents in Ida's Twin

## Context and Problem Statement

Ida's twin delegates lookups and workflows to crew subagents (`crew:pauli`, `crew:james`, `crew:bayard`) from a single shared agent definition ([`plugins/ida/agents/ida.md`](../../plugins/ida/agents/ida.md)). While line 31 tells Ida and her twin to break a multi-topic message into distinct components for tracking, threading, and answering, the twin's delegation block (`plugins/ida/agents/ida.md:64-70`, fixed verbatim by [ADR 0011](0011-receivers-send-back-unfaithful-briefs.md)) says nothing about dispatching independent asks concurrently or grouping them by topic. As a class, omitting parallel fan-out guidance invites sequential bottlenecking when multiple independent asks arrive together, or stuffing unrelated topics into one subagent whose context bloats and degrades.

An earlier direct edit (`59adf22d`) rewrote `plugins/ida/agents/ida.md`'s routing sentence without a decision record or review, and was reverted in `9604b1cc3` after PR #3962 review `6488899089` (Defect 2) flagged both the unreviewed divergence from ADR 0011 and an internal contradiction with line 70's `"paraphrasing or splitting only when needed"`.

How should `plugins/ida/agents/ida.md` direct Ida's twin to dispatch independent asks in parallel across topic-grouped subagents without breaking ADR 0011's anti-micromanagement contract, introducing duplicate statements, or over-splitting coupled or dependent work?

**Implementation status**: Accepted and **built** after Step 6 independent alignment and axiom review returned `PASS` (PR #3962 comment `8049578800`). Applied verbatim to `plugins/ida/agents/ida.md:64,70` and synced with [ADR 0011](0011-receivers-send-back-unfaithful-briefs.md) and `specs/README.md`, with zero changes to `plugins/ida/agents/ida.agy.yaml`, `plugins/crew/rules/`, or `build/`. Step 10 full post-build review and live verification on headless Claude Code and `agy` follow.

### Goal, Principles, and Classification

- **Goal**: Extend Ida's twin delegation guidance in one canonical place (`plugins/ida/agents/ida.md:64,70`) so independent asks go out in parallel to separate subagents grouped by topic (keeping tightly related or dependent work together) for context efficiency and lower latency, while preserving ADR 0011's role routing, verbatim user wording, and anti-micromanagement rules across Claude Code, `agy`, and OpenClaw.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding` (extending one existing block in place instead of duplicating a rule, rather than a net word reduction), `General, never specific`, `Say what and why, not how`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, `Know before changing`, and `Nothing certifies itself`.
- **Classification**: **instruction** (`instruction or feature` under `specs/FRAMEWORK-CHANGE.md` step 2) -- modifies only persona delegation prose in `plugins/ida/agents/ida.md` with zero changes to universal axioms under `plugins/crew/rules/`, tool allowlists, hooks, or build transforms. Takes the full decision-record and Step 6 review path rather than the short path because it changes delegation behaviour beyond a wording fix and amends text that [ADR 0011](0011-receivers-send-back-unfaithful-briefs.md) previously fixed verbatim. No Step 7 two-reviewer axiom approval is required; lightest-first enforcement (`.agents/rules/enforcement-changes.md`) is satisfied because instructions alone govern this judgment without hooks or mechanisms.

### Prior Position (ADR 0011) and Difference From the Reverted Attempt

- **Prior ADR 0011 position** ([`specs/decisions/0011-receivers-send-back-unfaithful-briefs.md:48,54`](0011-receivers-send-back-unfaithful-briefs.md), previously matching `plugins/ida/agents/ida.md:64,70` before this build; earlier `:61,67` at `56ba4dd71`, `:57,63` at `b560f3ee1`, `:61,67` at `fdbcafad4`, and `:63,69` at `baf27962`):
  - Routing lead-in (`ida.md:64`):
    > Ida and her twin have restricted read-only knowledge-base tools (for reading a record already named, not for searching) and no shell or web access. When a question needs finding out, route it to the fitting crew role with an explicit model instead of guessing:
  - Anti-micromanagement / briefing lead-in (`ida.md:70`):
    > **Never micromanage the crew.** Pass the user's words and purpose unchanged (paraphrasing or splitting only when needed, keeping every limit, plus any follow-up context or IDs and any steps returned by `crew:bayard`), and add nothing of your own: ...
- **Reverted attempt (`59adf22d`, reverted in `9604b1cc3`)**: rewrote only the routing sentence to:
  > When questions need finding out, send independent asks in parallel to separate subagents grouped by topic so each keeps a focused context instead of bottlenecking through one, routing each to the fitting crew role with an explicit model instead of guessing:
- **What differs from `59adf22d`**:
  1. **Record-first process**: `59adf22d` edited `plugins/ida/agents/ida.md` directly after ADR 0011's Step 10 review with no decision record, goal/principles/options analysis, Step 5 delivery/leakage check, or Step 6 review. This decision followed `specs/FRAMEWORK-CHANGE.md` steps 1-6 first and stayed unbuilt until Step 6 passed (PR #3962 comment `8049578800`).
  2. **Resolves the internal conflict with `ida.md:70`**: PR #3962 review `6488899089` (Defect 2) and revert `9604b1cc3` noted that `59adf22d`'s parallel topic-splitting default contradicted line 70's `"paraphrasing or splitting only when needed"`. This decision updates both lines together, changing line 70's parenthetical to `"paraphrasing only when needed and splitting only along independent topics or roles"` so paraphrasing remains minimal while topic/role splitting is coherent across both sentences.
  3. **Bounds splitting against fragmentation and dependency breaks**: `59adf22d` stated topic-grouped splitting without noting when not to split. This decision adds `"(keeping tightly related or dependent work together)"`, keeping single-topic asks unified and preserving sequential dependencies (such as fetching `crew:bayard`'s steps before dispatching them).
  4. **Covers both single-question and multi-ask turns and audits cross-client delivery**: uses `"When anything needs finding out"` (rather than plural-only `"When questions need finding out"`) and verifies single-source delivery across Claude Code, `agy` (via `ida.agy.yaml`), and OpenClaw before building.

## Considered Options

- **Option 1: Change nothing** -- Keeps ADR 0011's verbatim `plugins/ida/agents/ida.md:64,70`. Leaves Ida's twin with no instruction to fan independent asks out in parallel or group them by topic (`ida.md:31` governs message tracking, threading, and answering, not concurrent subagent dispatch), allowing sequential bottlenecking or single-subagent context bloat on multi-ask turns.
- **Option 2: Clarify and extend existing delegation text in `plugins/ida/agents/ida.md:64,70` (chosen)** -- Extends the twin's single existing routing sentence (`:64`) with bounded parallel topic-grouped fan-out and aligns the immediately following briefing parenthetical (`:70`). One canonical edit reaches Claude Code, `agy`, and OpenClaw with zero duplication, zero axiom changes, and zero build or tool-surface changes.
- **Option 3: Put parallel fan-out guidance in `plugins/ida/agents/ida.md:31` (shared header) or in `plugins/crew/rules/`** -- Rejected for leakage and misplaced scope: line 31 applies to face Ida too, who never dispatches crew subagents (`ida.md:35` spawns only her twin), while a universal rule in `plugins/crew/rules/` would leak into all crew receivers (`pauli`, `james`, `bayard`, `worker`) that do not coordinate user-facing multi-topic fan-out.
- **Option 4: Prescribe rigid splitting heuristics, fixed concurrency limits, or a mechanical topic-splitter hook** -- Rejected under `Simple wins`, `Say what and why, not how`, `Agents judge; mechanisms deliver`, and `.agents/rules/enforcement-changes.md`: judging whether asks are independent and naturally grouped by topic belongs to the twin, not mechanical prose parsing or rigid caps.

## Decision Outcome

Chosen option: **Option 2: Clarify and extend existing delegation text in `plugins/ida/agents/ida.md:64,70`**, accepted and built after Step 6 independent review (`PASS`, PR #3962 comment `8049578800`).

### Exact Wording and Place of the Change

Target file: [`plugins/ida/agents/ida.md`](../../plugins/ida/agents/ida.md) (inside `## Ida's twin`, lines 64 and 70 only; zero edits to lines 66-68, line 31, frontmatter `tools:`, `plugins/ida/agents/ida.agy.yaml`, `plugins/crew/rules/`, or `build/`).

1. **`plugins/ida/agents/ida.md:64`** (replaces ADR 0011's prior routing sentence at [`specs/decisions/0011-receivers-send-back-unfaithful-briefs.md:48`](0011-receivers-send-back-unfaithful-briefs.md)):

   > Ida and her twin have restricted read-only knowledge-base tools (for reading a record already named, not for searching) and no shell or web access. When anything needs finding out, dispatch independent asks in parallel to separate subagents grouped by topic (keeping tightly related or dependent work together) so each keeps a focused context instead of bottlenecking sequentially, and route each to the fitting crew role with an explicit model instead of guessing:

2. **`plugins/ida/agents/ida.md:70`** (replaces only the opening parenthetical of ADR 0011's prior briefing paragraph at [`specs/decisions/0011-receivers-send-back-unfaithful-briefs.md:54`](0011-receivers-send-back-unfaithful-briefs.md); the rest of line 70 is unchanged):

   > **Never micromanage the crew.** Pass the user's words and purpose unchanged (paraphrasing only when needed and splitting only along independent topics or roles, keeping every limit, plus any follow-up context or IDs and any steps returned by `crew:bayard`), and add nothing of your own: no prescribed method (no list of places, sources, or tools to search, what to read, run, or compare, or how to format the reply) and no extra detail, steps, workflows, or constraints beyond the ask and its composed workflow. Quote user approvals verbatim within scope without re-asking. Once a crew agent returns a grounded answer from the authoritative source -- including a grounded "nothing found" stating the targeted queries checked -- accept it and stop rather than sending it back to widen scope or spawning other agents to double-check it. Send weak or incomplete reports (unsupported claims, missing sources, or unanswered parts of the ask) back to their author rather than re-checking facts yourself, stating only what failed or stayed unanswered without prescribing method or wider searches beyond the ask; if mentioning a send-back to the user, state what the report claimed and what failed.

### Interaction With Other Axioms and Rules

- **`do-one-thing` (`plugins/crew/rules/none/do-one-thing.md:10`)**: already states `"Never send back a brief merely for paraphrasing, supplying context or pointers, or leaving out whole parts of the ask the sender split off; sending back is not declining."` Receivers therefore accept topic-split briefs sent in parallel with zero axiom wording changes.
- **Anti-micromanagement (`plugins/ida/agents/ida.md:70`)**: grouping independent asks by topic splits _what_ each subagent owns without adding prescribed method, source lists, or formatting rules.
- **Workflow ordering (`plugins/ida/agents/ida.md:68`)**: `"(keeping tightly related or dependent work together)"` preserves sequential dependencies -- for example, fetching `crew:bayard`'s steps before dispatching them -- while allowing an unrelated lookup ask in the same user turn to run in parallel alongside `crew:bayard`.

### Delivery, Leakage, and Placement (`specs/FRAMEWORK-CHANGE.md` Step 5)

- **Enforcement map check**: Checked `specs/enforcement/`; this repository has no separate deployment enforcement map, and the change modifies `plugins/ida/agents/ida.md` rather than deployment coordinator, thread, or owner rules.
- **Audience**: Ida's twin across all clients shipping the `ida` plugin (Claude Code, `agy`, OpenClaw).
- **Delivery**:
  - **Single canonical body**: [`plugins/ida/agents/ida.md`](../../plugins/ida/agents/ida.md) (`read`) is the sole markdown body for Ida across all clients; no separate `ida.agy.md` file exists.
  - **Claude Code (`ida-claude/agents/ida.md`)**: [`build/clients/claude.py:128-130,139-193`](../../build/clients/claude.py) (`read`) resolves agents for `claude` and writes `ida.md`'s body unchanged (`append_body` is `None` for non-`crew` plugins). Frontmatter `tools:` already grants `Agent` and `SendMessage` (`read`: `plugins/ida/agents/ida.md:14-15`). Runtime parallel fan-out behaviour is **inferred** and requires post-build live verification.
  - **Antigravity (`ida-agy/agents/ida.md`)**: [`build/clients/agy.py:239,269,323-327`](../../build/clients/agy.py) (`read`) runs `resolve_client_agents(agents_dir, "agy")` ([`build/agents.py:60,93-108`](../../build/agents.py), `read`), merging [`plugins/ida/agents/ida.agy.yaml`](../../plugins/ida/agents/ida.agy.yaml)'s `tools:` overlay (`invoke_subagent`, `manage_subagents`, `send_message`; `read`) onto `ida.md`'s frontmatter while carrying `ida.md`'s body through with only `ida:`/`crew:` prefixes stripped (`build/clients/agy.py:269`) and `# Agent System Instructions` prepended (`build/clients/agy.py:323-324`). Runtime parallel fan-out behaviour is **inferred** and requires post-build live verification.
  - **OpenClaw (`ida-openclaw/agents/ida.md`)**: [`build/clients/openclaw.py:44,54-107`](../../build/clients/openclaw.py) (`read`) and [`build/marketplace.toml:39-43`](../../build/marketplace.toml) (`read`) carry `ida.md`'s body through unchanged; runtime behaviour is **inferred**.
- **Leakage**:
  - **Face Ida**: shares `plugins/ida/agents/ida.md`, so `## Ida's twin` appears in face Ida's system prompt; mitigated by `plugins/ida/agents/ida.md:29,35`, which restricts face Ida to `## Ida` (spawning only her twin and never dispatching crew subagents).
  - **Outside `ida` sessions** (`crew` agents, bare polecat workers, `hearsay` rules): **None** (`plugins/ida/agents/ida.md` loads only in `ida` sessions).
- **Placement**: `plugins/ida/agents/ida.md:64,70` inside `## Ida's twin` reaches the entire twin audience across Claude Code, `agy`, and OpenClaw from one file with zero duplication and the least leakage; `ida.md:31` leaks into face Ida's active instructions, `plugins/crew/rules/` leaks into all crew receivers, and splitting face/twin duplicates the agent definition unnecessarily.

### Post-Step-6 Build Checklist (Executed Only After Step 6 PASS)

- [x] Applied the exact wording changes above to `plugins/ida/agents/ida.md:64` and `plugins/ida/agents/ida.md:70`.
- [x] Updated `specs/decisions/0011-receivers-send-back-unfaithful-briefs.md:48,54` (quoted `ida.md` excerpt and `## History`) to reference ADR 0013 so ADR 0011 and `plugins/ida/agents/ida.md` remain in verbatim agreement without changing ADR 0011's receiver-check decision.
- [x] Flipped this record's frontmatter from `status: proposed` to `status: accepted`, updated implementation status and `## History`, and updated `specs/README.md`.
- [ ] Run Step 10 full post-build review and live verification on headless Claude Code and `agy` with several unrelated asks arriving together (tracked separately).

### Consequences

- Good, because independent asks arriving together fan out concurrently instead of bottlenecking sequentially, and topic grouping keeps each subagent's context focused.
- Good, because one canonical edit in `plugins/ida/agents/ida.md` reaches Claude Code, `agy`, and OpenClaw without duplicating instructions, touching `plugins/crew/rules/`, or adding hooks or build complexity.
- Good, because aligning line 70 with line 64 removes the internal contradiction flagged in the reverted attempt (`59adf22d`) while bounding against fragmenting tightly related or dependent work.
- Bad, because the edit adds 28 words to `plugins/ida/agents/ida.md:64` (44 -> 72) and 6 words to `plugins/ida/agents/ida.md:70`'s opening parenthetical (6 -> 12), for +34 words net (1,646 -> 1,680 total), and topic-boundary judgment remains model-dependent: an over-eager twin could split tightly coupled parts of one ask, or a cautious twin could still batch unrelated asks together.
- **What would show this decision wrong**: live multi-ask traces on Claude Code or `agy` still running independent asks sequentially or bundling unrelated topics into one subagent; the twin fragmenting single-topic or dependent asks into redundant or mis-ordered subagents; or receiving crew agents sending back topic-split briefs despite `do-one-thing.md`.

## History

- **2026-12-24**: Proposed after `59adf22d` (unreviewed direct edit to `plugins/ida/agents/ida.md`) was reverted in `9604b1cc3` per PR #3962 review `6488899089` (Defect 2), and after ADR 0011's Step 6 re-review passed (PR #3962 comment `8026411813`). Left unbuilt pending Step 6 independent alignment and axiom review (`specs/FRAMEWORK-CHANGE.md`).
- **2026-12-25 (Step 6 PASS & built)**: Independent Step 6 alignment and axiom review of `825b21a98` returned `PASS` (PR #3962 comment `8049578800`) with two non-blocking precision notes. Applied the recorded wording verbatim to `plugins/ida/agents/ida.md:64,70`, synced `specs/decisions/0011-receivers-send-back-unfaithful-briefs.md:48,54` and `## History`, folded in both precision notes (`baf27962` `:63,69` historical line citation and exact +28 / +6 / +34 net word-count delta with `Subtract before adding` framing), updated `specs/README.md`, and marked this record `accepted`. Awaits Step 10 full post-build review and live verification.
- **2026-12-25 (ADR 0016)**: [ADR 0016](0016-composition-uses-the-brief-only-to-select-workflows.md) changes three passages of `plugins/ida/agents/ida.md` near the lines quoted above: the `crew:pauli` and `crew:bayard` routing bullets (each now glossed by function, with placement routed to `crew:pauli`) and the "Never micromanage the crew" parenthetical quoted above (now pointing to a new paragraph on briefing the workflow organiser), and adds paragraphs on placing and composing tasks and on briefing the workflow organiser. The fan-out wording this record installed is unchanged word for word.
- **2026-12-25 (ADR 0017)**: [ADR 0017](0017-two-ida-receipt-checking-chain.md) adds downward congruence checking, locked goal and acceptance criteria pass-through, receipt checking, Summary + Argument handback, and direct `crew:worker` / in-session reviewer routing in `plugins/ida/agents/ida.md` (shifting line numbers around the delegation block). The parallel topic-grouped fan-out lead-in wording installed by this record remains intact word for word.
- **2026-12-25 (conformance clarification on single-turn fan-out vs dependent sequential peer routing)**: Live two-client verification observed face Ida splitting a single multi-topic user message across two concurrent twins (preventing twin-level fan-out) and a twin launching dependent cross-role steps (`pauli` and `james`) concurrently in one turn. Clarified in `plugins/ida/agents/ida.md:32,36,45` (aligning with [ADR 0017](0017-two-ida-receipt-checking-chain.md):356) that a single multi-topic user message goes to one twin for twin-level parallel crew fan-out while unrelated later turns spawn fresh twins, and in `ida.md:77,83` that genuinely independent topics run in parallel while dependent steps across crew roles run sequentially through the twin's clean receipt check.

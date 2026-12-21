---
id: eval-hydration
title: Prompt hydration weekly evaluation
type: template
alias: [wf-hydration-eval]
description: 'Crew (weekly): sample, rubric and cost lines for rating prompt-hydration grounding and hook cost -- run with the wf-empirical-review method.'
---

## What this step does

Evaluate a week's automatic prompt-hydration turns for qualitative grounding delight (`delightful / passable / crap`) and operational cost/efficiency using two independent polecat readers, full disagreement adjudication, stratified agreement spot-checks, and OpenTelemetry cost telemetry.

**When not to select:** evaluating explicit agent-invoked knowledge base search tool calls, or debugging a single session's hook configuration.

## Weekly Input and Output

- **Weekly Input:** Either (a) a frozen dataset persisted in the PKB or committed and pushed to a designated GitHub repository path, or (b) a 7-day UTC window (`since_utc`, `until_utc`) from which Stage 1 queries OpenTelemetry traces (`UserPromptSubmit` / `PreInvocation` hydration spans paired with the triggering prompt, injected context, and first assistant turn) to freeze and save $N = 40$ stratified turns (`id`, `session_id`, `harness`, `timestamp`, `prompt`, `injected_context`, `latency_ms`, `status`, `first_turn_summary`) with its SHA-256 checksum in the PKB or on a pushed GitHub branch, alongside full-population hydration span telemetry.
- **Weekly Output:** The evaluation report also records:
  1. Sampled pair count $N$, and full-week hydration invocation count $N_{\text{pop}}$.
  2. Quality ledger: category counts and shares, grounding-hit + appropriate-silence rate, mean penalty score ($\sum \text{weight}_i / N$), and delight distribution (`delightful`, `passable`, `crap`).
  3. Cost & efficiency ledger: run availability rate, timeout (`> 5,000 ms`) and session-eviction retry rates, $p50$/$p95$ latency, injected token footprint and cold-cache write impact, total weekly USD spend, and **USD cost per `grounding-hit`**.
  4. Spot-check findings with item citations (`id`, `session_id`).

## Quality Rubric ("Is It a Delight to Use?")

Categories are assigned by qualitative agentic judgment of the prompt, injected context, and resulting turn behavior, never by regex or substring matching. Quality measures whether hydration makes the agent effortlessly situational on turn 1 (`does it run` belongs strictly to Cost).

| Category | Weight | Definition | Example Cue |
| :--- | :---: | :--- | :--- |
| `missed-known-context` | **3** | A relevant task, note, decision, or entity named or implied by the prompt existed in the PKB, but hydration failed to surface it in the injected block, forcing manual search or ungrounded action. | The user references an active topic or task ID and hydration injects nothing or unrelated notes while the target node exists in the PKB. |
| `misleading-or-stale-distractor` | **2** | Hydration injected superseded, completed, or topically adjacent-but-wrong records that derailed or confused the agent's initial framing. | Archived or unrelated task notes injected at top rank cause the agent to conflate two distinct projects. |
| `noisy-or-bloated-injection` | **1** | Hydration fired on a turn needing no PKB context or injected low-signal boilerplate that cluttered prompt context without aiding the turn. | Multiple long excerpts injected on a self-contained local edit directive that never uses them. |
| `appropriate-silence` | **0** | Prompt needed no PKB grounding (or had no matching records above floor) and hydration stayed cleanly quiet without clutter. | Argument-less command or self-contained follow-up receives zero noisy injection. |
| `grounding-hit` | **0** | Target outcome: hydration surfaced the authoritative task, decision, or note upfront, grounding the agent's first turn without manual search thrash. | Injected context supplies the exact governing epic and prior ruling so the agent acts immediately on turn 1. |

### Qualitative Delight Scale

- **`delightful`** (`excellent`): The agent appears effortlessly briefed on turn 1; injected context (or clean silence) anticipates exactly what the turn needed with zero cognitive or token waste.
- **`passable`**: Grounding works with mild noise; the right record appears alongside minor distractors or requires one follow-up fetch.
- **`crap`**: Oblivious or cluttered; missed obvious active work, injected misleading stale records, or dumped irrelevant wall-of-text snippets.

## Cost & Efficiency Ledger ("Does It Run & What Does It Cost?")

1. **Run & Availability Rate ("Does it run?")**: Full-week share of eligible prompts where hydration succeeded vs. hit the `5,000 ms` ceiling, HTTP `401/403` auth errors, `404` session-cache eviction retries, or MCP failures.
2. **Latency & Attention Friction**: End-to-end hook latency distribution ($p50$, $p95$, and `% > 5,000 ms`) blocking turn start.
3. **Token & Compute Spend**: Weekly tokens injected into prompt context, associated prompt/cold-cache-write cost in OpenTelemetry `span_costs`, and **USD cost per `grounding-hit`**.

## Per-Item Procedure (What a Reader Does with One Hydrated Turn)

Given one JSONL record (`id`, `session_id`, `prompt`, `injected_context`, `first_turn_summary`):
1. **Inspect prompt need**: Determine whether the prompt references or depends on prior PKB state, tasks, decisions, or entities, or requires no PKB grounding.
2. **Judge grounding quality**: Compare `injected_context` and `first_turn_summary` against the prompt's need; classify the highest-weight defect (`missed-known-context`, `misleading-or-stale-distractor`, `noisy-or-bloated-injection`) or target outcome (`grounding-hit`, `appropriate-silence`).
3. **Rate delight**: Assign `delightful`, `passable`, or `crap`.
4. **Record item judgment**: Emit `{id, session_id, primary_category, secondary_categories, penalty_weight, delight, rationale}` with a 1–2 sentence `rationale` quoting the specific prompt phrase, injected ID, or turn action.

## Procedure

Composed with an evaluation method that owns the freeze and provenance check, the independent readers, adjudication and spot-check, the instruction-improvement loop and the report. This template supplies only what is specific to the feature: the population and sample, the rubric, the delight scale, the item procedure and the cost lines above, and these specifics:

- **Spot-check**: agreed-clean is `grounding-hit` or `appropriate-silence`; the missed error is a missed context error.

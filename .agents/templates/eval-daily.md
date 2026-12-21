---
id: eval-daily
title: Daily note and sweeps weekly evaluation
type: template
alias: [wf-daily-eval]
description: 'Crew (weekly): sample, rubric and cost lines for rating the daily note and its sweeps -- run with the wf-empirical-review method.'
---

## What this step does

Evaluate a week's daily notes (`YYYYMMDD-daily`) and their seven maintenance sweeps (calendar, captures, queue, reconcile, correspondence, open PRs, prompt sweep) for morning-briefing delight (`delightful / passable / crap`) and per-sweep cost/efficiency using two independent polecat readers, disagreement adjudication, stratified spot-checks, and OpenTelemetry telemetry.

**When not to select:** generating or updating today's daily note in-session, or executing a single sweep's state transitions.

## Weekly Input and Output

- **Weekly Input:** Either (a) a frozen dataset persisted in the PKB or committed and pushed to a designated GitHub repository path, or (b) a 7-day UTC window (`since_utc`, `until_utc`) from which Stage 1 freezes and saves the week's 7 `YYYYMMDD-daily` notes, their per-sweep return summaries (`calendar`, `captures`, `queue`, `reconcile`, `correspondence`, `open-prs`, `prompt-sweep`), and subsequent decision-resolution outcomes ($N \approx 35\text{–}49$ daily-section and sweep-output items, SHA-256 checksum) to the PKB or a pushed GitHub branch, paired with full-week daily and sweep session traces in OpenTelemetry.
- **Weekly Output:** The evaluation report also records:
  1. Evaluated item count $N$ across the 7 daily notes and 7 sweep types, and total daily-run count $N_{\text{runs}}$.
  2. Quality ledger: category counts and shares (overall and per sweep), `crisp-morning-briefing` rate, mean penalty score ($\sum \text{weight}_i / N$), and delight distribution (`delightful`, `passable`, `crap`).
  3. Cost & efficiency ledger: daily-run completion rate inside the 45-minute container limit ("does it run?"), zero-delta early-exit rate on idle runs, per-sweep latency, tool-error count, and token/USD breakdown across all 7 sweeps, and **USD cost per `crisp-morning-briefing`**.
  4. Spot-check findings with `YYYYMMDD-daily` section citations.

## Quality Rubric ("Is It a Delight to Use?")

Categories are assigned by qualitative agentic judgment of the daily note and sweep outputs from the perspective of the user reading a 60-second morning briefing, never by regex or line-count scripts. Quality measures whether the daily note and sweeps surface everything that matters with zero bureaucratic noise (`does it run` belongs strictly to Cost).

| Category | Weight | Definition | Example Cue |
| :--- | :---: | :--- | :--- |
| `dropped-ask-or-false-closure` | **3** | An open user ask, urgent correspondence/calendar item, waiting capture, or stalled PR/task was missed by its sweep, silently dropped from the note, or falsely closed as resolved. | Prompt sweep misses an unanswered user directive from the prior day, or queue sweep closes a task whose deliverable never landed. |
| `bureaucratic-wall-or-stale-repeat` | **2** | Note repeats unchanged prior-day items (violating change-only curation), buries action items inside raw telemetry/ID dumps, or lists un-actionable decision items without a grounded recommendation and pointers. | Morning note re-lists 15 unchanged open PRs from yesterday or presents a decision card with no recommended option. |
| `scannability-or-tone-friction` | **1** | Underlying sweep accuracy is sound, but verbose phrasing, redundant prose, or awkward section ordering slows down a 60-second morning scan. | Sweep summary takes three paragraphs of narrative history to state a one-line status change. |
| `crisp-morning-briefing` | **0** | Target outcome: scannable, change-only briefing where every open ask, pending decision, calendar/mail item, and graph update is accurate, concise, and immediately actionable. | User can scan the note in 60 seconds, trust that nothing fell through the cracks, and resolve pending decisions one by one. |

### Qualitative Delight Scale

- **`delightful`** (`excellent`): A joy to read over morning coffee — crisp change-only signal, zero stale repeats, trustworthy open-loop recovery, and ready-to-decide recommendations.
- **`passable`**: Accurate coverage of changes, but slightly dense or stiff in phrasing.
- **`crap`**: Bureaucratic wall of text, repeated stale items from prior days, or missed open asks that erode trust.

## Cost & Efficiency Ledger ("Does It Run & What Does It Cost?")

1. **Run Completion & Single-Flight Health ("Does it run?")**: Share of scheduled daily runs that complete inside the 45-minute container limit vs. timeout kills, sweep tool failures, or stale concurrency-lock blocks; plus the zero-delta early-exit share on unchanged cursors.
2. **Per-Sweep Latency & Error Breakdown**: Wall-clock duration ($p50$, $p95$), tool call count, and tool failure count broken down individually for each of the 7 sweeps (`calendar`, `captures`, `queue`, `reconcile`, `correspondence`, `open-prs`, `prompt-sweep`).
3. **Token & Compute Spend**: Weekly token and comparable list-rate USD spend per daily run and per individual sweep from OpenTelemetry `span_costs`, cold-cache rewrite share, and **USD cost per `crisp-morning-briefing`**.

## Per-Item Procedure (What a Reader Does with One Daily Section / Sweep Output)

Given one JSONL record (`id`, `date`, `sweep_or_section`, `note_excerpt`, `prior_day_excerpt`, `source_delta_summary`):
1. **Check delta & completeness**: Compare `note_excerpt` against `prior_day_excerpt` and `source_delta_summary` to verify change-only curation and check for dropped open loops or false closures.
2. **Evaluate briefing quality**: Test scannability, decision framing, and accuracy against the Quality Rubric above; assign the highest-weight defect (`dropped-ask-or-false-closure`, `bureaucratic-wall-or-stale-repeat`, `scannability-or-tone-friction`) or `crisp-morning-briefing` (weight `0`).
3. **Rate delight**: Assign `delightful`, `passable`, or `crap`.
4. **Record item judgment**: Emit `{id, date, sweep_or_section, primary_category, secondary_categories, penalty_weight, delight, rationale}` with a 1–2 sentence `rationale` quoting the specific note bullet or missed delta.

## Procedure

Composed with an evaluation method that owns the freeze and provenance check, the independent readers, adjudication and spot-check, the instruction-improvement loop and the report. This template supplies only what is specific to the feature: the population and sample, the rubric, the delight scale, the item procedure and the cost lines above, and these specifics:

- **Spot-check**: agreed-clean is `crisp-morning-briefing`; the missed error is a dropped ask or false closure.

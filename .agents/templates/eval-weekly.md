---
id: eval-weekly
title: Weekly feature evaluation
type: template
alias: [eval-daily, wf-daily-eval, eval-hydration, wf-hydration-eval, eval-minimap, wf-minimap-eval, eval-polecats, wf-polecats-eval]
description: 'Crew (weekly): sample, quality rubric, and cost lines for weekly feature evaluations -- run with wf-empirical-review.'
---

## What this step does

Evaluate a week's performance of a target feature (daily notes & sweeps, prompt hydration, Telegram Mini App & channel, or polecat worker runs) for qualitative user delight (`delightful / passable / crap`) and operational cost/efficiency using two independent readers, disagreement adjudication, stratified spot-checks, and OpenTelemetry telemetry.

**When not to select:** interactive debugging of a single session/container, executing a single sweep, or testing unit mocks in isolation.

## Shared Contract (All Features)

- **Weekly Input**: Either (a) a frozen dataset (SHA-256 checksum) in the PKB or a designated GitHub branch, or (b) a 7-day UTC window (`since_utc`, `until_utc`) from which Stage 1 freezes the feature's sampled items and pairs them with full-week OpenTelemetry `span_costs` and feature telemetry.
- **Weekly Output**:
  1. Sampled item count $N$ and full-week population count $N_{\text{pop}}$.
  2. Quality ledger: category counts/shares, target-outcome rate, mean penalty score ($\sum \text{weight}_i / N$), and delight distribution (`delightful`, `passable`, `crap`).
  3. Cost & efficiency ledger: availability ("does it run?"), latency ($p50$, $p95$), token/USD spend, and **USD cost per target outcome**.
  4. Stratified spot-check findings with item citations (`id`, plus `session_id`/`task_id` where applicable).
- **Delight Scale** (assigned by qualitative agentic judgment, never by regex or count scripts; "does it run" belongs strictly to Cost):
  - **`delightful`** (`excellent`): crisp, effortless, trustworthy, zero clutter or rescue needed.
  - **`passable`**: accurate or works with mild noise, stiffness, or minor cleanup.
  - **`crap`**: broken, cluttered, misleading, or erodes trust.
- **Per-Item Procedure**: Inspect the sampled JSONL record (and rendered screenshot where visual); classify the highest-weight defect (`3`/`2`/`1`) or target outcome (`0`) in the feature's rubric; rate delight; emit `{id, ..., primary_category, secondary_categories, penalty_weight, delight, rationale}` with a 1–2 sentence `rationale` quoting concrete item evidence.
- **Composition**: Composed with `wf-empirical-review`, which owns dataset freeze/provenance, independent blind readers, adjudication, spot-check, improvement loop, and report.

## Feature Specifications

### Daily notes and sweeps (`eval-daily`)

- **Sample**: 7 `YYYYMMDD-daily` notes + 7 sweeps (`calendar`, `captures`, `queue`, `reconcile`, `correspondence`, `open-prs`, `prompt-sweep`), $N \approx 35\text{–}49$, with prior-day excerpts and source deltas.
- **Rubric**: `dropped-ask-or-false-closure` (**3** — missed open ask/urgent item or false closure), `bureaucratic-wall-or-stale-repeat` (**2** — stale repeats, telemetry/ID dumps, un-actionable decisions), `scannability-or-tone-friction` (**1** — accurate but verbose/awkward for a 60s scan), `crisp-morning-briefing` (**0** — scannable, change-only, actionable).
- **Cost**: 45-min run completion & single-flight health, zero-delta early-exit share, per-sweep latency/tool errors, cold-cache share, and **USD per `crisp-morning-briefing`**.
- **Spot-check**: agreed-clean = `crisp-morning-briefing`; missed error = dropped ask or false closure.

### Prompt hydration (`eval-hydration`)

- **Sample**: $N = 40$ stratified `UserPromptSubmit` / `PreInvocation` turns (`id`, `session_id`, `harness`, `timestamp`, `prompt`, `injected_context`, `latency_ms`, `status`, `first_turn_summary`).
- **Rubric**: `missed-known-context` (**3** — existing PKB context omitted), `misleading-or-stale-distractor` (**2** — superseded/wrong records derailed turn), `noisy-or-bloated-injection` (**1** — unnecessary clutter), `appropriate-silence` (**0** — no PKB grounding needed, stayed quiet), `grounding-hit` (**0** — authoritative context surfaced upfront).
- **Cost**: availability vs `> 5,000 ms` timeout / `401/403` / `404` session-cache eviction retries / MCP failures, $p50$/$p95$ latency, injected tokens & cold-cache writes, and **USD per `grounding-hit`**.
- **Spot-check**: agreed-clean = `grounding-hit` or `appropriate-silence`; missed error = missed context.

### Telegram Mini App and channel (`eval-minimap`)

- **Sample**: `390x844` mobile screenshots (`Details`, `Review`, `Questions`, `Anchor`) + $N = 30$ stratified outbound turns (`id`, `kind`, `screenshot_path`, `chat_payload`, `buttons`, `thread_context`, `question_card`). **Readers**: vision-capable.
- **Rubric**: `broken-or-unreachable-surface` (**3** — blank/unreachable view, dropped tap/reply), `cognitive-overload-or-bad-framing` (**2** — wall of text, buried bottom line, missing `(Recommended)` option), `ui-or-thread-friction` (**1** — truncated/wrapping mobile buttons, uncollapsed boilerplate, stale open question, wrong thread), `effortless-mobile-interaction` (**0** — crisp headline, scannable bullets, one-tap ergonomics).
- **Cost**: non-blank render pass rate across views, poller `409 Conflict` / bridge / voice errors, inbound-to-reply $p50$/$p95$, stale open-question ratio, unnecessary face wakeups, and **USD per `effortless-mobile-interaction`**.
- **Spot-check**: agreed-clean = `effortless-mobile-interaction`; missed error = severe UX defect.

### Polecat worker runs (`eval-polecats`)

- **Sample**: $N \le 30$ container runs (`id`, `task_id`, `session_id`, `harness`, `model`, `mode`, `terminal_status`, `exit_code`, `runtime_sec`, `usd_cost`, `goal`, `acceptance`, `release_summary`, `pr_link`, `downstream_fate`). Judge the task's goal and acceptance criteria, delivered PR diff or PKB artifact, release summary/evidence, and downstream review/user reception.
- **Rubric**: `substantive-misfire-or-rule-breach` (**3** — missed goal, over-engineered code, broke standing rules, released unverified), `superficial-or-unusable-delivery` (**2** — robotic/shallow work requiring rework), `handover-or-scope-friction` (**1** — sound deliverable with verbose/cluttered PR/summary, stale acceptance text, or missing pull request link), `clean-autonomous-delivery` (**0** — verified, review-ready deliverable and crisp handover).
- **Cost**: clean task-release rate vs 45-min timeouts / OOM / PSI kills / startup errors, queue wait & runtime $p50$/$p95$, coordinator vs subagent tokens & cold-cache writes, and **USD per `clean-autonomous-delivery`**.
- **Spot-check**: agreed-clean = `clean-autonomous-delivery`; missed error = substantive misfire.

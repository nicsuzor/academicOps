---
id: eval-minimap
title: Telegram Mini App and channel weekly evaluation
type: template
alias: [wf-minimap-eval]
description: 'Crew (weekly): sample, rubric and cost lines for rating Telegram Mini App rendering and channel health -- run with the wf-empirical-review method.'
---

## What this step does

Evaluate a week's Telegram Mini App UI rendering (`Details`, `Review`, `Questions`, `Anchor`, and question-broker cards/buttons at `390x844` mobile viewport) for mobile rendering delight (`delightful / passable / crap`) and transport/poller health (HTTP route availability, poller `409 Conflict` / socket bridge / voice transport reliability, delivery latency, and surface/transport cost) using two independent multimodal polecat readers, disagreement adjudication, stratified spot-checks, and OpenTelemetry/transport telemetry.

**When not to select:** holistic interactive Telegram conversation or user/coordinator session reviews (auditing multi-turn dialogue quality, conversational reasoning, or coordinator session behavior), testing Bot API unit mocks in isolation, or sweeping stale question-broker items without evaluating rendered UI or transport/poller health.

## Weekly Input and Output

- **Weekly Input:** Either (a) a frozen dataset bundle committed and pushed to a designated GitHub repository path or persisted in the PKB (`items.jsonl` plus mobile-viewport `390x844` rendered screenshots of the Mini App `Details`, `Review`, `Questions`, and `Anchor` views), or (b) a 7-day UTC window (`since_utc`, `until_utc`) from which Stage 1 captures and saves live mobile-viewport (`390x844`) Mini App renders, active question-broker cards, and $N = 30$ stratified outbound channel turns (headlines, expandable quotes, action/recommendation buttons, forum thread routing, and voice/text replies) with SHA-256 checksum in the PKB or on a pushed GitHub branch, plus full-week channel and OpenTelemetry telemetry.
- **Weekly Output:** The evaluation report also records:
  1. Evaluated item count $N$ (Mini App view captures + channel interactions), and full-week channel turn count $N_{\text{pop}}$.
  2. Quality ledger: category counts and shares, `effortless-mobile-interaction` rate, mean penalty score ($\sum \text{weight}_i / N$), and delight distribution (`delightful`, `passable`, `crap`).
  3. Cost & efficiency ledger: Mini App HTTP route and non-blank render availability ("does it run?"), poller `409 Conflict` / bridge / voice error rates, inbound-to-reply latency ($p50$, $p95$), stale open-question ratio, unnecessary face-session wakeups, weekly face-session token/USD spend, and **USD cost per `effortless-mobile-interaction`**.
  4. Spot-check findings with item and screenshot citations (`id`).

## Quality Rubric ("Is It a Delight to Use?")

Categories are assigned by qualitative multimodal agentic judgment from the perspective of a busy human reading on a phone between meetings, never by character-count scripts or regex. Quality measures whether the Mini App and channel respect cognitive bandwidth and make decisions effortless (`does it run` belongs strictly to Cost).

| Category | Weight | Definition | Example Cue |
| :--- | :---: | :--- | :--- |
| `broken-or-unreachable-surface` | **3** | A Mini App view (`Details`, `Review`, `Questions`, `Anchor`) renders blank or unreachable on mobile, load-bearing content is hidden behind an unopenable overflow link, or a button tap / user reply is dropped. | Reply dumps essential decision context into `detail` when the Details view cannot be opened by the user, or `Questions` WebView renders an empty shell. |
| `cognitive-overload-or-bad-framing` | **2** | Wall-of-text message, buried bottom line, multiple major conclusions jammed into one message (preventing per-item reaction), or a decision card lacking a self-contained rationale and `(Recommended)` first option. | Outbound message stacks three unrelated status reports and two questions without headline-first structure or a clear recommendation. |
| `ui-or-thread-friction` | **1** | Truncated or wrapping button labels at `390px` mobile width, uncollapsed boilerplate where an expandable quote belongs, stale resolved questions left open in the broker, or reply routed to the wrong forum thread. | Action buttons wrap awkwardly across three rows on a phone screen or a resolved PR question still sits open in `Questions`. |
| `effortless-mobile-interaction` | **0** | Target outcome: crisp bold headline, scannable bullets, working progressive disclosure, one-tap actionable buttons, and clean `390x844` Mini App rendering that lets the user orient or decide in seconds. | Single-conclusion card with a 2-bullet summary, `(Recommended)` decision button, and legible mobile `Questions`/`Review` card. |

### Qualitative Delight Scale

- **`delightful`** (`excellent`): Feels like an executive chief-of-staff on a phone: immediate bottom-line clarity, zero clutter, and one-tap decision ergonomics.
- **`passable`**: Understandable and actionable with minor visual stiffness, mild verbosity, or minor button/thread friction.
- **`crap`**: Blank/unreachable WebView, wall-of-text cognitive overload, buried questions, or broken thread routing.

## Cost & Efficiency Ledger ("Does It Run & What Does It Cost?")

1. **Surface & Poller Availability ("Does it run?")**: Full-week non-blank render pass rate across `Details`, `Review`, `Questions`, and `Anchor` routes; poller uptime vs. `409 Conflict` backoffs, socket bridge errors, and voice transcription/synthesis failures.
2. **Latency & Attention Hygiene**: Inbound message-to-reply latency ($p50$, $p95$), stale-question share in the broker, and non-actionable wakeups of the primary face session.
3. **Token & Compute Spend**: Weekly tokens and comparable list-rate USD spend of channel-owning face sessions from OpenTelemetry `span_costs`, and **USD cost per `effortless-mobile-interaction`**.

## Per-Item Procedure (What a Reader Does with One Mini App View or Channel Turn)

Given one JSONL record (`id`, `kind`, `screenshot_path`, `chat_payload`, `buttons`, `thread_context`, `question_card`):
1. **Inspect rendered surface as the mobile user**: View the `390x844` screenshot (for Mini App items) or rendered card/buttons/thread context (for chat turns). Halt if a required screenshot is missing or unreadable.
2. **Evaluate mobile UX and framing**: Test against the Quality Rubric above and assign the highest-weight defect (`broken-or-unreachable-surface`, `cognitive-overload-or-bad-framing`, `ui-or-thread-friction`) or `effortless-mobile-interaction` (weight `0`).
3. **Rate delight**: Assign `delightful`, `passable`, or `crap`.
4. **Record item judgment**: Emit `{id, kind, primary_category, secondary_categories, penalty_weight, delight, rationale}` with a 1–2 sentence `rationale` citing the specific visual region, button label, or message structure.

## Procedure

Composed with an evaluation method that owns the freeze and provenance check, the independent readers, adjudication and spot-check, the instruction-improvement loop and the report. This template supplies only what is specific to the feature: the population and sample, the rubric, the delight scale, the item procedure and the cost lines above, and these specifics:

- **Readers**: vision-capable.
- **Spot-check**: agreed-clean is `effortless-mobile-interaction`; the missed error is a severe UX defect.

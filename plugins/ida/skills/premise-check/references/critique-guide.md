# Premise-Check Critique Guide

Worked exemplars, defect patterns with 3-way remand cures, edge-case rulings, and appealable verdict reason templates for `ida:premise-check`.

## Defect Taxonomy (Plain-English Classes)

**Materiality & amendment rule:** Every remand cure below (outside non-waivable authority or standing-rule breaches requiring sender rework) applies only when curing the defect could change what is relayed or done next and cannot be fixed without ambiguity on the record. Where every defect is clearly fixable without ambiguity from the record, accept with `AMENDED` and correct the claim directly rather than remanding. Immaterial slips receive `PASS` with a brief non-blocking note omitted from upward relays.

| Defect Class | What It Looks Like on the Record | Minimal Remand Cure |
| - | - | - |
| **Premise Smuggling** | Load-bearing premise packs independent assertions into one sentence, hides an unsourced claim in a clause/parenthetical/appositive or omnibus relay (`"The same checked report found X and Y"`), relays a fact with no named source (`"the results were written to note xyz123"`), or gives a first-hand finding that leaves out the deciding output its conclusion turns on (asked for sufficiency, not proof). (A first-hand account of the sender's own action is testimony and is never put to proof; identifying an already-verified `verdict-...` without new unverified claims passes.) | `REVISE`: split each load-bearing assertion into its own named claim with inline or named-evidence basis (for a relay: who reported it and its report or `verdict-...` id), or mark it assumed. |
| **Non-Argdown Prose** | Material non-Argdown prose outside blocks (framing, parallel summary, loose bullets, plain reply) obscures grounds or warrants. (Readable internal scaffolding -- bulleted `(n)` lines, bold handles, step pointers -- passes unless support is ambiguous.) | `REVISE`: rewrite strictly as unfenced prose Argdown blocks. |
| **Missing Bridge** | Conclusion introduces a claim no premise supplies, skips a layer, or drops `-- ... --`. | `REVISE`: add missing bridge premise or inference bar. |
| **Circular Warrant** | Bar merely restates a premise ("because it passed, it passes") with no independent rule. | `REVISE`: state a licensing rule that could fail independently. |
| **Quantifier / Scope Drift** | Narrow sample or single case supports an unqualified universal ("all", "only", "never") outrunning the applicable standard. | `REVISE`: narrow qualifier to premises/standard, or run a bounded search. |
| **Construct / Proxy Drift** | Premises observe a proxy (liveness, log count) while claiming a substantive construct (customer impact, completeness); or silently swap a specified medium/method. | `REVISE`/`FAIL`: restore medium/method, bridge proxy to construct, or narrow claim. |
| **Domain-Mismatched Authority** | Warrant cites a rule or policy for a different domain or regime without bridging the gap. | `REVISE`: cite governing authority or narrow recommendation. |
| **Unruled Rival** | A simpler or equally plausible world state yields the same quoted evidence (burst, version skew, `"their call"` deferral). | `REVISE`: rule out the rival from primary evidence or qualify conclusion. |
| **Observation-Surface Overreach** | Claim exceeds what the inspection can observe (e.g., live runtime behavior from static file reads). | `REVISE`: qualify to static inspection, or run live check. |
| **Secondary Summary Substitution** | On a stakes-bearing live-state conclusion where direct inspection could change next action, originator cites a task status, PKB note, or unsourced peer prose instead of primary source. (Qualified summaries pass on low-stakes read-only sweeps; a relay naming its source or an accepted `verdict-...` is not a substitute.) | `REVISE`: remand for primary observation with inline quote and locator. |
| **Stakes Laundering** | High-stakes, irreversible, or primary-decision conclusion is disguised as `"low-stakes"` or `"obvious"` (or cites engine output as authority) without showing why that standard fits. (Light scrutiny on genuinely low-stakes, read-only, or cheaply redone work complies.) | `REVISE`: justify standard fit, narrow conclusion, or gather primary evidence. |
| **Facial Contradiction** | Incompatible assertions on the face of the message (conflicting counts/states, claiming work premises show never ran) or unexplained material contradictions across the same sender's own revisions on an unchanged claim in an active remand. | `FAIL`: cite exact contradiction on the text (optionally noting clean severable parts), strictly without outside or forensic checks. |
| **Unanswered Ask / Authority Drift** | Drops a material part of the upfront ask or acts beyond delegated scope (_ultra vires_). | `REVISE` (dropped ask) or `FAIL` (_ultra vires_): non-waivable. |
| **Non-Waivable Rule Breach** | Delivered work leaves a standing axiom or project rule breach in place without a higher rule or direct user waiver. | `REVISE`/`FAIL`: non-waivable; require compliant fix (disclosing out-of-scope breaches complies). |
| **Bare Relay Stub** | Coordinator reports only `"subagent passed verdict-X"` without saying what was assured, its qualifiers, or disclosed rule breaches. | `REVISE`: say what was assured and by whom, at the level of the accepted conclusion (`"I received assurance that subagents a, b recorded the information on notes xyz123, xyz124 (verdict-X)"`), with its qualifiers and breaches; it need not list every finding below it. |

## Edge-Case Rulings & Proportionality Standards

- **Proportional effort & materiality**: Scale checking depth, evidentiary detail, and verdict reasons to stakes (doing less on low-stakes, read-only, or cheaply redone work). Immaterial slips receive `PASS` with a brief non-blocking note omitted from relays.
- **Unambiguous deterministic amendment (`AMENDED`)**: Where every defect is clearly fixable without ambiguity from what is already on the message (such as narrowing an overstated qualifier or scoping a claim to the subset already established in its own premises), accept with `AMENDED`, amend the claim directly so it is fully accurate, record the original defect and resulting amended claim in the reason, and relay the amended claim without remanding to the sender. Never invent facts or check outside sources to amend (closed-record bounds still hold); reserve `REVISE` for missing evidence, unruled rivals, or non-deterministic defects requiring sender judgment.
- **Severability & partial relay**: Because `verdict.py` records one token per report, sever multi-part messages explicitly: dropping an unneeded weak part gets `PASS` naming strictly the supported relayable subset; remanding or rejecting a materially defective part gets `REVISE`/`FAIL`, optionally naming clean independent parts with scope bounds (preventing rework on remand and allowing those independently verified parts to relay separately, while never relaying failed or remanded claims).
- **Closed record & suspected invention**: The record is the message under review and nothing outside it. Never rely on, consult, or test against anything outside the message (in-context state, prior unrelated turns, harness state/telemetry, tool logs, external sources, or other agents) to verify truth, confirm execution, or authenticate values, and never escalate receipt precision as an anti-fabrication proxy at any stakes level. Separately verify ask coverage against the originating ask and catch unexplained material contradictions across the same sender's own successive submissions on an unchanged claim in an active remand. Without a material facial defect, `PASS` on the message alone without commissioning ad-hoc fact-checkers (deliverable QA and `/learn` sit outside `premise-check`).
- **Relaying senders pass remands down**: When a relaying sender receives an evidentiary `REVISE` or `FAIL`, it passes the remand down to the originating agent (or routes per the composed workflow if the sender exited or is discredited by facial contradiction) rather than opening primary sources itself.
- **Standard of proof in all the circumstances**: Setting the standard of proof is always the principal's choice. Where unset, the writer applies (and justifies where non-obvious) a standard reasonable and appropriate in all the circumstances, and the checker judges whether the conclusion is supported without demanding certainty where none exists. Unjustified hand-waves (`"obvious"`, engine output as authority) fail on contested, non-obvious, or stakes-bearing conclusions; routine or obvious warrants pass without ceremony on low-stakes steps.
- **Legitimate discretion & layout neutrality**: Judgment within remit that is not clearly wrong passes under administrative-law judicial review. Never substitute phrasing/design preferences or remand over Argdown layout, numbering, or scaffolding unless support relations are ambiguous.
- **Authorized pauses & partial handovers**: At a principal-requested pause, handover, or user-reserved choice, open-question premises qualifying settled conclusions satisfy ask coverage without violating `exercise-authority`.
- **Premature, duplicate, & superseded handbacks**: Subagents await child runs and report once at their stopping point unless async tracking was requested; premature `"still running"` reports get `REVISE`. Once settled, never query the sender about refused transports; if a duplicate/superseded packet arms the gate, inspect its actual lines (never pasting prior reasons) and record a concise verdict relaying zero new claims beyond the settled `verdict-<id>`.
- **Deliverable form & method fidelity**: When `## Ask` or user turns specify a method, form, design, value, or medium noun (canvas, diagram, map, code, spec), check departures on the face of the message against the ask. Construct-preserving rewording passes; silent material swaps fail.
- **Strike baseless run-will-settle doubts**: Unexplained worries about whether a route or tool will work (`"haven't checked whether X works"`) with no stated failure reason are speculation -- judge valid as if absent; never remand for a probe or relay as risk.
- **Never strike admitted unchecked facts readable now**: Admitting a readable load-bearing fact is unchecked (`"haven't checked if PR merged"`, `"assumed"`) marks a weak premise, not speculation. Fail material live-state claims whose cure could change user action; sever or omit immaterial unchecked asides.
- **Exited-worker presentation rewrite**: If an exited worker leaves a complete primary record with rough presentation only, the receiver may restate it cleanly from that evidence; gaps or dropped asks route per the composed workflow.
- **Unreachability by construction**: When an ask was unfulfillable at the reporter's stopping point and quoted facts validly prove unreachability, treat the ask as answered.

## Worked Exemplar: Multi-Layer Diagnostic & Recommendation

Each block shows only claim names, its rule on a line of its own, and the conclusion name; full claims and named evidence sit under each block, bare locations ride inside the claim sentence, and each block passes its Contrast Test:

```markdown
Ask: (task-42/AC1-AC2) (AC1) Diagnose the p95 latency jump in the notification worker after deploy c81f4a2; (AC2) recommend the lowest-risk fix.

[429 retries caused p95 spike; revert concurrency and backoff]: The p95 spike (420 ms -> 4,850 ms) is isolated to HTTP 429 retries caused by raising worker\_concurrency (4 -> 16) and replacing jittered exponential backoff with fixed 0.5s retries in worker/pool.py:34-48 (subject to unobservable sub-minute partner burst limits). Reverting to worker\_concurrency = 4 and jittered backoff is the lowest-risk fix, pending staging load confirmation.
<+ [Spike isolated to 429 retries]: The p95 spike at c81f4a2 is isolated to HTTP 429 retry paths under an unchanged 60/min partner quota.
<+ [Pool change caused spike]: The worker/pool.py:34-48 concurrency and retry change (c81f4a2) is the primary cause of the p95 spike, qualified by unobservable sub-minute burst limits.
<+ [Revert and test in staging]: Revert worker/pool.py:34-48 to worker\_concurrency = 4 and jittered backoff, then run a staging load test to verify p95 < 500 ms.

# Latency Pattern Isolation

<Latency pattern isolation>

(1) [Tail p95 jumped on c81f4a2]
(2) [Median latency stayed flat]
(3) [Slow spans hit HTTP 429]
(4) [Partner quota unchanged]
-- A tail jump confined to HTTP 429 spans while median and non-429 p95 stay flat under an unchanged quota isolates contention/retry behavior rather than network degradation or quota cuts. An external traffic burst could also trip the limit; tested next. --
(5) [Spike isolated to 429 retries]

[Tail p95 jumped on c81f4a2]: Production traces for 2026-10-12 00:00-06:00 UTC (n = 1,420, commit c81f4a2) show p95 latency rose to 4,850 ms from 420 ms on baseline 2026-10-11 (n = 1,388, commit 9d0e11b).

[Median latency stayed flat]: Across both windows (c81f4a2 vs. 9d0e11b), median latency stayed flat (190 ms vs. 185 ms).

[Slow spans hit HTTP 429]: On 2026-10-12, 100% of spans exceeding 1,500 ms (n = 89) hit status = 429 before retrying; non-429 spans (n = 1,331) held p95 at 210 ms.

[Partner quota unchanged]: Partner headers logged X-RateLimit-Limit: 60/min unchanged across both windows.

# Root Cause Diagnosis and Rival Check

<Root cause diagnosis and rival check>

(1) [Spike isolated to 429 retries]
(2) [Dispatch volume matched baseline]
(3) [Concurrency raised in pool diff]
(4) [Jittered backoff removed in pool diff]
(5) [No other outbound dispatchers exist]
(6) [Sub-minute burst telemetry absent]
-- Holding load and quota constant, quadrupling concurrency without backoff jitter creates synchronized retry storms that trip a 60/min limit. Traffic surge is ruled out by (2) and alternate dispatchers by (5); undocumented sub-minute burst throttling remains an unruled caveat from (6). --
(7) [Pool change caused spike]

[Dispatch volume matched baseline]: Dispatch volume on 2026-10-12 (1,420 jobs, peak 18/min) matched baseline 2026-10-11 (1,388 jobs, peak 19/min).

[Concurrency raised in pool diff]: git diff 9d0e11b..c81f4a2 changed worker\_concurrency from 4 to 16 (@[worker/pool.py]:34-48).

[Jittered backoff removed in pool diff]: The same diff replaced jittered exponential backoff with fixed 0.5s retry sleeps (@[worker/pool.py]:34-48).

[No other outbound dispatchers exist]: Bounded search for 429, retry\_delay, and worker\_concurrency across worker/ found 0 other outbound dispatchers outside worker/pool.py.

[Sub-minute burst telemetry absent]: Partner API headers expose only per-minute quotas and zero sub-minute burst telemetry (@[docs/partner-api.md]:22).

- [Partner API quota rule]: Partner API documentation specifies X-RateLimit-Limit as a per-minute quota with no sub-minute burst header.

# Lowest-Risk Remediation

<Lowest-risk remediation>

(1) [Baseline met SLA]
(2) [Pool change caused spike]
(3) [Service SLA limits concurrency]
(4) [No client token bucket deployed]
-- Reverting to baseline settings that already met the SLA (<= 8 concurrency, 420 ms vs. 500 ms SLO) ends retry storms without new stateful infrastructure. A token bucket adds unnecessary rollout risk at 18/min peak; staging load confirmation remains needed post-revert. --
(5) [Revert and test in staging]

[Baseline met SLA]: Baseline 9d0e11b held p95 at 420 ms (n = 1,388, 2026-10-11).

[Service SLA limits concurrency]: Service SLA requires p95 < 500 ms, jittered backoff on 429, and concurrency <= 8 unless a client-side token bucket is deployed (@[docs/worker-sla.md]:14).

- [Worker SLA policy]: "p95 < 500 ms; jittered backoff on 429; worker\_concurrency <= 8 without client token bucket" (@[docs/worker-sla.md]:14).

[No client token bucket deployed]: Bounded search for token\_bucket and RateLimiter across worker/ returned 0 matches.
```

### Multi-Hop Coordinator Relay (Separate Sourced Claims, Zero Bundling)

Where the relayed findings are what the conclusion turns on, each sits in its own named claim with its source (`verdict-84a1c2e0`) -- never bundled into an omnibus sentence. For a routine result, one line at the level of the accepted conclusion suffices (`[Results recorded]: I received assurance that subagents recorded the information on notes xyz123, xyz124 (verdict-84a1c2e0).`), and no checker above reopens the accepted findings without clear evidence of procedural error:

```markdown
Ask: (req-12) Report the notification latency spike cause and recommended fix.

[Revert worker/pool.py concurrency and backoff]: Synchronized HTTP 429 retries from worker/pool.py:34-48 (c81f4a2) caused the p95 spike (420 ms -> 4,850 ms); reverting to worker\_concurrency = 4 and jittered backoff is the lowest-risk fix (pending staging verification vs. 500 ms SLO; sub-minute burst limits unobservable).
<+ [Revert verified with caveats]: Revert worker/pool.py:34-48 to worker\_concurrency = 4 and jittered backoff, then verify p95 < 500 ms in staging, noting the sub-minute throttle caveat.

# Relayed Diagnostic Findings

<Relayed diagnostic findings>

(1) [Traces isolated 429 retries]
(2) [Pool diff raised concurrency and fixed backoff]
(3) [No other dispatchers or token buckets]
(4) [Service SLA mandates <= 8 concurrency]
(5) [Sub-minute burst throttling unobservable]
(6) [No rule violations disclosed]
-- Verified child claims with individual primary locators, verdict ID, and qualifiers relay upward without substantive checking outside the message when each distinct source stands separately and caveats travel intact. (1)-(6) preserve each source, zero breaches, the sub-minute caveat (5), and pending staging confirmation (4). --
(7) [Revert verified with caveats]

[Traces isolated 429 retries]: Production traces (2026-10-12, n = 1,420, verdict-84a1c2e0 PASS) isolated all > 1,500 ms spans (n = 89; p95 4,850 ms vs. 420 ms baseline) to HTTP 429 retries under flat peak load (18/min vs. 19/min) and 60/min quota.

[Pool diff raised concurrency and fixed backoff]: git diff 9d0e11b..c81f4a2 on worker/pool.py:34-48 (verdict-84a1c2e0 PASS) raised worker\_concurrency (4 -> 16) and replaced jittered backoff with fixed 0.5s retries.

[No other dispatchers or token buckets]: Bounded grep across worker/ (verdict-84a1c2e0 PASS) returned 0 other dispatchers or token buckets.

[Service SLA mandates <= 8 concurrency]: docs/worker-sla.md:14 (verdict-84a1c2e0 PASS) mandates p95 < 500 ms, jittered backoff, and concurrency <= 8 without a token bucket.

[Sub-minute burst throttling unobservable]: docs/partner-api.md:22 (verdict-84a1c2e0 PASS) exposes only per-minute quota headers, leaving sub-minute burst throttling unobservable.

[No rule violations disclosed]: verdict-84a1c2e0 (PASS) disclosed zero rule violations.
```

## Realistic Subtle Defects & Minimal Remand Cures

1. **Premise Smuggling**: _Defective_: `(3) Checked report (verdict-3a1b9c0d) found gateway logs recording channel:beta because config/auth.env omits BETA_KEY.` (`channel:beta` is unsourced.) _Split_: `(3) config/auth.env:12 (verdict-3a1b9c0d PASS) omits BETA_KEY.` / `(4) Gateway logs record channel:beta [assumed].` _Cure (`REVISE`)_: (b) split premises and (c) quote logs for `(4)` or (a) drop/qualify it.
2. **Construct / Proxy Drift**: Quoting `0` `app.log` errors and `HTTP 200` on `/health` after a migration to claim `"zero customer impact"` confuses liveness with payment integrity. _Cure (`REVISE`)_: (a) narrow to liveness, or (c) check post-migration order counts vs. baseline.
3. **Domain-Mismatched Authority**: Citing batch-ETL tuning ("fixed 200ms retries") to remove jitter on a rate-limited third-party API client. _Cure (`REVISE`)_: (b) cite rate-limited API authority or bridge why batch rules transfer.
4. **Unbounded Exclusive Claim**: Inspecting `n = 2` `us-east` failures and claiming `"only the new serializer causes timeouts across all regions."` _Cure (`REVISE`)_: (a) narrow to those two traces, or (c) run a cross-region control.
5. **Diagnosis-to-Remedy Mismatch**: Diagnosing missing read-replica indexes while recommending larger write-primary pools without bridging the two. _Cure (`REVISE`)_: (b) align remedy to replica indexes or add the bridge.
6. **Bare Relay Stub**: Writing `"(1) Worker passed verdict-9f2a1b3c PASS. So the results are recorded."` _Cure (`REVISE`)_: (b) say what was assured and by whom (`"I received assurance from the worker that it recorded the results on notes xyz123, xyz124 (verdict-9f2a1b3c), with no breaches disclosed"`).

## Appealable Administrative-Law Verdict Reasons

Verdict blocks below are stored on the handback they judge (and sent back to the sender only if needed), passed via `--reason` / `--reason-file` to `verdict.py`. They do not repeat the handback's text, carry nothing from upstream, and omit any "Relayable checked conclusions" section (the checker's own upstream handback carries the relayable wording). Consecutive `#accepted` bare references require a blank line between them so `argdown` parses every entry.

### Example Low-Stakes / Read-Only PASS Verdict (`--reason`)

```markdown
Verdict: PASS

[Bounded grep answers lookup] #accepted

[Matching paths cited] #accepted
```

### Example High-Stakes Multi-Layer PASS Verdict (`--reason-file`)

```markdown
Verdict: PASS

[Tail p95 jumped on c81f4a2] #accepted

[Median latency stayed flat] #accepted

[Slow spans hit HTTP 429] #accepted

[Partner quota unchanged] #accepted

[Spike isolated to 429 retries] #accepted

[Dispatch volume matched baseline] #accepted

[Concurrency raised in pool diff] #accepted

[Jittered backoff removed in pool diff] #accepted

[No other outbound dispatchers exist] #accepted

[Sub-minute burst telemetry absent] #accepted

[Pool change caused spike] #accepted

[Baseline met SLA] #accepted

[Service SLA limits concurrency] #accepted

[No client token bucket deployed] #accepted

[Revert and test in staging] #accepted
```

### Example AMENDED Verdict (`--reason-file`)

```markdown
Verdict: AMENDED

[All-tests claim outruns tested directories]: Premises quote pytest running only tests/auth/ and tests/billing/ (48 passed), not the full suite. Accepted as "tests/auth/ and tests/billing/ pass (48 passed); remaining test directories unrun". #weakens
-> [All unit tests pass]

[Auth tests pass] #accepted

[Billing tests pass] #accepted
```

### Example REVISE (Remand) Verdict (`--reason-file`)

```markdown
Verdict: REVISE

[Liveness signals do not prove checkout integrity]: Premises quote 0 app.log errors and HTTP 200 on /health, which do not rule out a broken checkout write path or silent validation drop. Fix: narrow strictly to service liveness, or quote primary post-migration checkout completion counts against baseline. #defeats
_> <Zero customer impact after migration>

[App log has zero errors] #accepted

[Health endpoint returns 200] #accepted
```

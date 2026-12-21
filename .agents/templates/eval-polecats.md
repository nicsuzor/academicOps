---
id: eval-polecats
title: Polecats weekly evaluation
type: template
alias: [wf-polecats-eval]
description: 'Crew (weekly): sample, rubric and cost lines for rating autonomous worker delivery and container cost -- run with the wf-empirical-review method.'
---

## What this step does

Evaluate a week's autonomous polecat worker container runs for qualitative delegation delight (`delightful / passable / crap`) and container/token cost/efficiency using two independent polecat readers, disagreement adjudication, stratified spot-checks, and container/OpenTelemetry telemetry.

**When not to select:** interactive debugging of a single running container, or checking live dispatch queue pressure before launching a task.

## Weekly Input and Output

- **Weekly Input:** Either (a) a frozen dataset persisted in the PKB or committed and pushed to a designated GitHub repository path, or (b) a 7-day UTC window (`since_utc`, `until_utc`) from which Stage 1 joins container exit events (`polecat_events` / `polecat.container.exit` spans), worker session traces, claimed/released PKB task records, and opened pull requests to freeze and save $N \le 30$ weekly runs (`id`, `task_id`, `session_id`, `harness`, `model`, `mode`, `terminal_status`, `exit_code`, `runtime_sec`, `usd_cost`, `ask`, `acceptance`, `report_excerpt`, `pr_url`, `downstream_fate`) with SHA-256 checksum in the PKB or on a pushed GitHub branch, plus 100% population telemetry.
- **Weekly Output:** The evaluation report also records:
  1. Evaluated run count $N$, and full-week launched container count $N_{\text{pop}}$.
  2. Quality ledger: category counts and shares, `clean-autonomous-delivery` rate, mean penalty score ($\sum \text{weight}_i / N$), and delight distribution (`delightful`, `passable`, `crap`).
  3. Cost & efficiency ledger: container launch and clean task-release rate ("does it run?") vs. unreleased exits (45-min timeout kills, OOM/PSI slice kills, auth/MCP startup errors), dispatch queue wait and runtime ($p50$, $p95$), total/mean token and list-rate USD spend per container, and **USD cost per `clean-autonomous-delivery`**.
  4. Spot-check findings with run citations (`id`, `task_id`).

## Quality Rubric ("Is It a Delight to Use?")

Categories are assigned by qualitative agentic judgment of the task's `## Ask`, delivered PR diff or PKB artifact, `## Report` proof, and downstream review/user reception. Quality measures whether delegating to a polecat feels like sending work to a trusted colleague who returns a merge-ready delight (`does it run` belongs strictly to Cost).

| Category | Weight | Definition | Example Cue |
| :--- | :---: | :--- | :--- |
| `substantive-misfire-or-rule-breach` | **3** | Worker missed the core ask, over-engineered executable code where instructions sufficed, broke a standing axiom/rule (`data-boundaries`, mirror tests, workarounds), or released `done` with broken/unverified output. | Worker builds a Python CLI wrapper for a qualitative task or leaks internal task IDs in a public PR body. |
| `superficial-or-unusable-delivery` | **2** | Worker technically completed steps or opened a PR, but the design, prose, or code is robotic, shallow, or forces the user/coordinator to redo the thinking. | PR compiles and ticks boxes, but misses the architectural point so a second task must rewrite it. |
| `handover-or-scope-friction` | **1** | Core deliverable is sound, but the PR description, task report, or follow-up wiring is cluttered, verbose, or leaves avoidable cleanup for reconciliation. | Deliverable works well, but the task report leaves stale acceptance text or omits `pr_url` metadata. |
| `clean-autonomous-delivery` | **0** | Target outcome: worker took the ask from intake to a verified, review-ready PR or PKB artifact and crisp handover that delights the reviewer/user with zero babysitting. | Single supervised run plans, reviews, builds, verifies, opens a clean PR, and releases `done` with airtight proof. |

### Qualitative Delight Scale

- **`delightful`** (`excellent`): "Sent it off and came back to a better-than-expected, merge-ready result" — thoughtful judgment, clean execution, zero human rescue.
- **`passable`**: Got the core job done, but required minor coordinator/user polish, follow-up nudging, or prose cleanup.
- **`crap`**: Wasted dispatch; missed the point, produced bureaucratic slop, or left a mess that cost more human attention than doing it directly.

## Cost & Efficiency Ledger ("Does It Run & What Does It Cost?")

1. **Run & Completion Reliability ("Does it run?")**: Full-week share of launched polecats that cleanly release their task vs. exit unreleased due to 45-minute timeout kills, cgroup OOM/`polecat-slice-guard` PSI kills, git/MCP auth failures, or harness crashes.
2. **Queue & Wall-Clock Latency**: Dispatch queue wait time under pressure gating, container runtime distribution ($p50$, $p95$), and time-to-ready-PR.
3. **Token & Compute Spend**: Weekly total and per-container tokens (coordinator vs. subagents, cache-read vs. cold-cache-write) and comparable list-rate USD from OpenTelemetry `span_costs`, plus **USD cost per `clean-autonomous-delivery`**.

## Per-Run Procedure (What a Reader Does with One Polecat Run)

Given one JSONL run record (`id`, `task_id`, `ask`, `acceptance`, `report_excerpt`, `pr_url`, `downstream_fate`):
1. **Read the ask and deliverable**: Compare the originating `ask` and `acceptance` criteria against the delivered artifact/PR and `report_excerpt`.
2. **Evaluate delivery quality**: Inspect the substantive judgment, rule compliance, and `downstream_fate` (review verdicts, user comments, or rework tasks) to classify the highest-weight defect (`substantive-misfire-or-rule-breach`, `superficial-or-unusable-delivery`, `handover-or-scope-friction`) or `clean-autonomous-delivery` (weight `0`).
3. **Rate delight**: Assign `delightful`, `passable`, or `crap`.
4. **Record run judgment**: Emit `{id, task_id, session_id, primary_category, secondary_categories, penalty_weight, delight, rationale}` with a 1–2 sentence `rationale` citing the concrete artifact, PR, or report evidence.

## Procedure

Composed with an evaluation method that owns the freeze and provenance check, the independent readers, adjudication and spot-check, the instruction-improvement loop and the report. This template supplies only what is specific to the feature: the population and sample, the rubric, the delight scale, the item procedure and the cost lines above, and these specifics:

- **Spot-check**: agreed-clean is `clean-autonomous-delivery`; the missed error is a substantive misfire.

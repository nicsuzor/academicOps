---
id: auto-mode-classifier
title: Auto-Mode Classifier -- the framework's judgment gate at the per-action boundary
type: spec
status: draft
tier: core
depends_on: [enforcement]
tags: [enforcement, automode, classifier, judgment, framework-architecture]
---

# Auto-Mode Classifier -- the framework's judgment gate at the per-action boundary

Claude Code's auto mode delegates tool-call approvals to a model-based
classifier that runs before every tool call. It reads a **stripped
transcript** (the user's messages in full, plus bare tool-call names and
parameters -- not the agent's prose or prior tool outputs) plus the
framework's prose rules (`environment` / `allow` / `soft_deny` /
`hard_deny`). It returns **allow** or **deny** -- there is no "ask" verdict.
A denial comes back to the agent as a tool result with a reason, on the
expectation the agent finds a safer path rather than routes around it.

**Relationship to "advisory" ([enforcement.md](enforcement.md), Governing
principle).** A `deny` verdict does block that one tool-call attempt -- that is
an inherent property of how Claude Code's own auto mode works, not something
this framework can soften. It is "advisory" in the sense that matters at the
framework level: a denial produces no recorded, retrievable compliance
verdict, is scoped to steering the current session's next action, and never
gates a merge or a release -- that gate is the separate blocking-gate
mechanism [enforcement.md](enforcement.md) names as real enforcement. Neither
`autoMode` nor `cope` is designed as the authoritative record of whether a
rule was followed.

## Admission criteria -- a rule belongs in the classifier iff _all_ hold

| # | Criterion | The question to ask | If it fails |
| - | - | - | - |
| 1 | **Judgment-requiring** | Would a deterministic check need brittle heuristics / regex-for-meaning and false-positive? | A clean path/AST/flag check works → use `policy_enforcer` or a pre-commit hook, not the classifier. |
| 2 | **Per-action observable** | Is the violation visible in {user messages + the proposed tool call + its parameters} alone, without the agent's reasoning or prior tool outputs? | Only observable across the session or in the agent's prose → enforcer subagent / IDA / review. |
| 3 | **Pre-execution is the right moment** | Does catching it _before_ the call beats warning _after_? | Post-hoc is fine or better → PostToolUse / enforcer / review. |
| 4 | **Not already covered** | Is it un-caught by any cheaper, reliable mechanism today? | Already caught → don't duplicate (`single-source-of-truth`). |
| 5 | **Evidence of recurrence** | Are agents demonstrably _not_ already good at this (≥3 cited recurrences, or explicit user direction)? | No evidence → premature; log it, don't add it. |
| 6 | **Survives the denial-cost test** | Will it fire _rarely and precisely_, and hand the agent a clear safer path on the first denial? | Fires often / no clean alternative → it will kill autonomous sessions (see Cost model). Redesign or reject. |

## Cost model -- the constraints that shape every rule

- **There is no nudge channel -- only deny.** The classifier's only agent-visible output is a denial with a reason returned as a tool result. To "nudge" toward better behaviour you must _deny the worse action_ and write the reason as the redirect you want read.
- **Death-by-denial is the dominant risk.** In headless / autonomous operation there is no human to approve a blocked action. Claude Code **terminates the process after 3 consecutive or 20 total denials**. A rule that fires on, say, 10% of tool calls will _kill long autonomous runs_ -- rules must fire rarely, on clear violations only, and give a one-shot safer path.
- **The denial budget is shared across all rules.** The 3-consecutive / 20-total ceiling is _aggregate_, not per-rule. Calibrate against the _sum_ of every rule's fire rate -- two individually-safe rules can jointly cross the ceiling. Add a rule only once the existing rules' aggregate fire rate is known to leave headroom.

## Rule-writing form

Write each rule as **prose stating principle + reasoning + cue + carve-outs**, never a rule-ID lookup or keyword pattern. Each rule states:

1. **The principle** and, in one clause, **why it matters** -- cite the axiom slug it serves (e.g. `judgment-non-delegable`) from [`plugins/crew/skills/axioms/`](../../plugins/crew/skills/axioms/).
2. **The cue** the classifier should look for in the action + user context -- the observable signal, since it cannot see reasoning.
3. **What counts as a violation**, and the **safer path** to name in the denial.
4. **Explicit carve-outs** -- when the same action is fine. The classifier handles disjunctions ("deny X when bypassing tests; allow X when validating") as prose.

Default every new behavioural rule to `soft_deny` (context-overridable); strengthen to `hard_deny` only on evidence that a `soft_deny` was bypassed with reproducible consequences.

**Current state: decoupled from `always_on` axiom slogans and populated with a curated classifier ruleset.** Curated Claude Code classifier rules (`allow`, `soft_deny`, and `hard_deny`) live in [`plugins/crew/manifest/auto-mode.json`](../../plugins/crew/manifest/auto-mode.json), and are emitted to `dist/<plugin>-claude/auto-mode.json` by [`build/clients/claude.py`](../../build/clients/claude.py) as a Claude Code settings fragment, `{"autoMode": {...}}` with `"$defaults"` first in every section. Claude Code reads `autoMode` only from user, managed, and `--settings` scope, never from a plugin, so an installed plugin's rules reach the classifier only when something points a settings scope at them: each machine's own setup (host setup scripts and container image builds, outside this repo) links the installed plugin's `auto-mode.json` into Claude Code's `managed-settings.d/` as a drop-in, so plugin auto-update keeps the rules current with no further step. `make install-dev` instead merges a local build's rules per-section into `~/.claude/settings.json` (with `"$defaults"` spliced into every written section) by [`build/install.py`](../../build/install.py); `make install` removes them again. `claude auto-mode config` prints the rules in force. Always-on axioms (`plugins/crew/skills/axioms/*.md`) continue to ship as agent instructions (`rules/*.md` and `axioms.jsonl`) rather than being dumped wholesale into `autoMode.soft_deny`. Positive action permissions (such as routine `pkb_*` operations, read-only `phoenix_*` queries, `verdict.py` recording, and internal-org PR maintenance) live in `autoMode.allow`, paired with user-specific trust-boundary background context in `autoMode.environment` (configured per user from [`templates/auto-mode-environment.example.json`](../../templates/auto-mode-environment.example.json) or managed settings per [`templates/cloud_setup.sh:44-59`](../../templates/cloud_setup.sh#L44-L59), never committed with private hosts to public repos). Tools that must never fail closed during transient `"Classifier unavailable"` outages (such as read-only discovery tools) belong in deterministic `permissions.allow` in user settings, whereas multiplexed proxy tools (`portal_codemode_execute`) stay classifier-inspected. `hard_deny` currently holds the categorical prohibition on sending outbound email on the user's behalf (`data-boundaries`). The turn-by-turn model evaluator `evaluate` and stop check `rule_check` in [`plugins/crew/cope_hooks_disabled/handlers.py`](../../plugins/crew/cope_hooks_disabled/handlers.py) remain `[DISABLED]`. Individual rules are maintained in `plugins/crew/manifest/auto-mode.json`, not duplicated here -- this spec tracks the mechanism, not each entry. New rules still follow the admission criteria and evidence loop above before landing.

## References

- [CC Auto Mode engineering post](https://www.anthropic.com/engineering/claude-code-auto-mode) -- canonical external description.
- [`specs/enforcement/enforcement.md`](enforcement.md) -- enforcement design statement.

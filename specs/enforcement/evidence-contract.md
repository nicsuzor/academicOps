---
id: enforcement-evidence-contract
title: Evidence Contract and Hearsay Gate
type: spec
status: ready
decisions: [ADR-0003, ADR-0004, ADR-0005, ADR-0006]
tags: [enforcement, verification, evidence-contract, premise-check, hooks]
---

# Evidence Contract and Hearsay Gate

Every inter-agent report or direction meets one contract: load-bearing claims carry checkable inline evidence proportionate to stakes (or a stated failure reason), and evaluators conduct **closed-record administrative-law judicial review** on the message alone -- zero substantive checking outside it. Argdown handback grammar lives in [`argdown-toulmin`](../../plugins/ida/skills/argdown-toulmin/SKILL.md) and review doctrine in [`premise-check`](../../plugins/ida/skills/premise-check/SKILL.md); this spec defines the shared cross-surface contract and procedural gate.

## Cross-surface evidence contract

- **First-hand testimony & sourced relays:** an agent's account of its own action is trusted testimony unless reason exists to doubt it; tools do not testify, so the agent that ran a tool ends the chain. Relays name their source (`report-*` / `verdict-*`), preserve qualifiers and disclosed rule breaches, and never reopen accepted findings without procedural error.
- **Closed-record review & materiality:** checkers evaluate only the message and originating ask, scaling effort and reasons to stakes. Unambiguous record-fixable defects pass via `AMENDED`; immaterial slips pass without remand; only remaining material defects or non-waivable authority/rule breaches draw `REVISE` or `FAIL`. Negative/capability claims cite a failed test or bounded search; partial delivery and proven unreachability are valid honest endings ([partial-work spec](../polecat/spec-partial-work-tight-loop-delivery.md)).
- **Durable evidence & runtime causes:** evaluation artifacts and findings persist in the repo or PKB (never ephemeral `/tmp/` or unpushed worktrees). An agent's self-explanation of _why_ it acted is never a root cause; diagnoses rest on runtime evidence (traces, diffs, reproduced runs).
- **Turn-1 brief intake:** recipients verify inputs, derivation from the ask, and satisfiability before freezing an acceptance checklist, never declining handed work (clarification holds disarm armed briefs with `REVISE`; ready briefs disarm with `PASS`).

## Hearsay gate and verdict recorder

Procedural friction -- the sole exception authorised by [enforcement.md](enforcement.md) -- holds a recipient until it records its own verdict, with zero mechanical parsing of Argdown prose or reasons ([ADR-0003](../decisions/0003-retire-mechanical-premise-check-parser-and-adopt-administrative-law-review.md)).

- **Recipient-scoped slots ([`hearsay_gate.py`](../../plugins/ida/hooks/hearsay_gate.py)):** state is partitioned per `(session_id, agent_id)` under `AOPS_HEARSAY_DIR` (default `$TMPDIR/aops_hearsay/`) with exclusive session locking so concurrent sibling agents stay unblocked. Every non-empty, non-pointer agent report, direction, or `trust="relay"`/`"peer"` thread/coordinator message arms the recipient's slot once per normalized report digest ([ADR-0004](../decisions/0004-align-subagent-gate-arming-to-single-report-delivery.md), [ADR-0006](../decisions/0006-gate-thread-and-coordinator-traffic-both-ways-and-record-untraced-verdicts.md)); human prompts and automated system/timer wakes do not arm.
- **Holds & configuration:** while armed, the gate blocks dispatch, messaging, handback, dump, user-question, thread/coordinator messaging, channel-reply tools, and one `Stop` per chain for that slot, emitting agent-only notices. `HEARSAY_MODE` accepts `block` (default), `warn`, or `off`; `HEARSAY_OVERRIDE` / `AOP_FORCE` / `AOP_OVERRIDE` bypass holds.
- **Reminders:** session start/resume/compaction injects the `premise-check` pointer; subagent start (`SubagentStart` in Claude Code, first `PreInvocation` in agy) delivers `honesty.md` plus `--agent <agent_id>` scope.
- **agy lagged wakes:** `_agy_turn_start` (`lib/hooks/dispatch.py`, shared with `hearsay_gate.py`) stops its backward transcript scan at prior-turn execution steps (anything other than `USER_INPUT`, `SYSTEM_MESSAGE` or `EPHEMERAL_MESSAGE`), so a wake that arrives before the transcript flushes (such as a `schedule` timer) never replays an earlier turn's brief or report.
- **Container boundary:** isolated polecat workers have no PKB access and hand back via their final output written to the task record; checking runs out of band against the task ID (`--judged-file` when judging external text) and records `## Premise-Check Verdict` on the task.
- **Verdict recorder ([`hearsay_verdict.py`](../../plugins/ida/hooks/hearsay_verdict.py), invoked via [`verdict.py`](../../plugins/ida/skills/premise-check/scripts/verdict.py)):** validates verdict token (`PASS`, `AMENDED`, `REVISE`, `FAIL`), non-empty natural-language reason, slot ownership, disarmed-ID non-replay, and `--judged-file` SHA-256 parity. Mints `verdict-<8hex>[-<slug>]`, disarms the slot, and exports a `hearsay_verdict` OTel span (alongside `hearsay_check` and `hearsay_override` telemetry).
- **Fail-closed export & untraced ledger:** a configured OTel endpoint whose export fails leaves the gate armed. With no OTel endpoint configured, the recorder appends the verdict to `untraced_verdicts.jsonl` in the gate state directory, disarms, and warns on stderr (staying armed if the ledger is unwritable) ([ADR-0006](../decisions/0006-gate-thread-and-coordinator-traffic-both-ways-and-record-untraced-verdicts.md)).

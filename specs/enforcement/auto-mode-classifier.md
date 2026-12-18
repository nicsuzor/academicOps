---
id: auto-mode-classifier
title: Auto-Mode Classifier
type: spec
status: ready
depends_on: [enforcement]
tags: [enforcement, automode, classifier, judgment]
---

# Auto-Mode Classifier

Claude Code's auto mode runs a model-based classifier before every tool call over a **stripped transcript** (full user messages plus bare tool names and parameters, with no agent prose or prior tool outputs) against prose rules (`environment`, `allow`, `soft_deny`, `hard_deny`). It returns **allow** or **deny** (no "ask"), returning denials as tool results with a redirect reason. Because denials produce no retrievable compliance record and never gate merges or releases, the classifier is advisory session steering rather than a blocking compliance gate.

## Admission criteria and cost model

A rule belongs in the classifier only when **all** hold:

- **Judgment-requiring & per-action observable:** deterministic checks would be brittle, and the violation is visible in `{user messages + proposed tool call + parameters}` alone before execution.
- **Uncovered & recurring:** no cheaper mechanism already catches it, and recurrence (≥3 cited instances or explicit user direction) justifies the slot.
- **Survives the shared denial budget:** in headless runs, Claude Code **terminates the session after 3 consecutive or 20 total denials** across _all_ rules combined. Every rule must fire rarely and precisely and name a clear one-shot safer path in its denial reason.

## Rule form and deployment

- **Prose form:** state principle (citing its rule in [`plugins/crew/rules/`](../../plugins/crew/rules/)), observable cue, violation + safer path, and explicit carve-outs. Default new behavioural rules to `soft_deny`; escalate to `hard_deny` only on reproducible bypasses.
- **Authoritative ruleset:** rule bodies live under [`plugins/crew/rules/`](../../plugins/crew/rules/) in `environment/`, `allow/`, `soft_deny/`, `hard_deny/` (plus `none/` for rules excluded from the classifier), combined with infrastructure-only entries in [`plugins/crew/manifest/auto-mode.json`](../../plugins/crew/manifest/auto-mode.json) and compiled to `dist/<plugin>-claude/auto-mode.json` via [`build/clients/claude.py`](../../build/clients/claude.py) with `"$defaults"` first in every section.
- **Settings-scope delivery:** Claude Code reads `autoMode` only from user, managed, or `--settings` scope (never directly from plugins). Host, container, and cloud setups link the installed plugin's `auto-mode.json` into Claude Code's `managed-settings.d/` so plugin updates propagate automatically; `make install-dev` merges local rules into `~/.claude/settings.json` via [`build/install.py`](../../build/install.py) (`make install` removes them). Verify active rules with `claude auto-mode config`.
- **Availability and trust boundaries:** tools that must never fail closed during classifier outages belong in deterministic `permissions.allow` (multiplexed proxy tools remain classifier-inspected). Per-user trust-boundary context goes in local `autoMode.environment` drop-ins, never committed to public repos.

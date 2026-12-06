---
status: "accepted"
date: 2026-12-02
decision-makers: ["user"]
---

# Adopt Role-Scoped Micro-Portals and Off-agy Sweep Routing

## Context

MCP gateway traffic hit two compounding bottlenecks: `agy`'s ~10 KB tool-result spill threshold (causing 60.8% spill rates vs. 18.8% on Claude Code across 1--2 December 2026 telemetry) and the gateway's ~24 KB truncation cap, amplified by a 423-tool (~730 KB) mega-portal dominated by telemetry (460 KB) and local CAD bridges (219 KB).

## Decision

Layer role-scoped micro-portals and off-`agy` sweep routing onto server-side projection/paging fixes and `< 8 KB` / `{name, params}` client guidance:

- Move heavy local CAD bridges off remote portals (cutting ~30% of catalog size immediately) and split the mega-portal into curated role portals (`work`, direct `core`, minimal `obs`) using native gateway allowlists.
- Route recurring multi-step sweeps off `agy` onto `claude-code` or headless containers; keep pre-compiled delta briefs in reserve if post-rollout sweep costs stay high.

Rejected: local read-only PKB mirror (breaks cloud symmetry), bespoke stateful proxy gateway (duplicates MCP `resource_link` / Tool Search), and raw SQL/TSV DSL (loses typed `outputSchema` guardrails).

## What would show it wrong

Post-rollout telemetry still shows high spill/truncation rates or excessive multi-turn discovery cost on recurring sweeps (justifying pre-compiled delta briefs).

## History

- 2026-12-02: Adopted role-scoped micro-portals and off-`agy` sweep routing atop server projection fixes (`mem#889`, `academicOps#3829`).

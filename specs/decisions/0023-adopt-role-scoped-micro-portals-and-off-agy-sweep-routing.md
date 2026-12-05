---
status: "accepted"
date: 2026-12-02
decision-makers: ["user"]
---

# Adopt Role-Scoped Micro-Portals and Off-agy Sweep Routing

## Context and Problem Statement

MCP gateway traffic across agent surfaces hit two compounding payload bottlenecks: a client tool-result spill threshold near ~10 KB on `agy` (forcing follow-up file reads into context) and a gateway portal truncation cap near ~24 KB (breaking JSON and triggering retries). Telemetry from 1-2 December 2026 measured unadjusted `agy` vs. `claude-code` spill/truncation rates of 58.4% vs. 19.6% (3.0x) on 1 December, 68.1% vs. 14.5% (4.7x) on 2 December, and 60.8% vs. 18.8% (3.2x) combined, with a single multi-agent sweep tree spilling 209 of 278 calls (75.2%, 4.69 MB of file reloads) across upstream mail/telemetry payloads, oversized list/detail reads, and unfiltered code-mode tool schema dumps (423 tools / ~730 KB total, led by telemetry at 460 KB and local CAD bridges at 219 KB). How should we eliminate avoidable MCP bloat and spill overhead across surfaces without building redundant custom infrastructure?

## Considered Options

- **Incremental floor ("just improving what we have")**: Fix server projection/paging defects (`nicsuzor/mem#889`), tighten client/skill return caps to `< 8 KB` with filtered `{name, params}` tool search (`nicsuzor/academicOps#3829`), and trim upstream defaults. Estimated to cut ~35-55% of avoidable spill volume immediately, but leaves ~460 KB telemetry schemas, ~220 KB CAD schemas, and `agy`'s ~10 KB spill ceiling intact.
- **Option A: Local read-only PKB mirror + thin write MCP**: Breaks cloud-session symmetry and yields zero savings for telemetry, mail, or cloud surfaces.
- **Option B: Pre-materialized delta briefs ("compile before wake-up")**: High upside (~60-80% sweep cost reduction on scheduled runs) via deterministic `< 8 KB` wake-up state packets; deferred as a follow-up layer if sweep costs stay excessive after Option D.
- **Option C: Session-stateful smart handle gateway**: Highest theoretical interactive suppression (~90%), rejected due to heavy bespoke proxy maintenance that duplicates emerging MCP `resource_link`, gateway byte-error handling, and Anthropic Tool Search / Programmatic Tool Calling convergence.
- **Option D: Role-scoped micro-portals + off-`agy` sweep routing**: Split the single mega-portal into curated role portals using native gateway allowlists (plus move heavy CAD bridges local-only) and route recurring multi-step sweeps off `agy` onto `claude-code` or headless containers.
- **Option E: Introspectable query DSL + TSV transport**: Compact (~5 KB/domain schema, ~50% smaller tabular rows), rejected because collapsing structured tools into raw SQL/TSV sacrifices MCP `2026-07-28` typed `outputSchema` and guardrails.

## Decision Outcome

Chosen option: **"Option D: Role-Scoped Micro-Portals and Off-`agy` Sweep Routing"**, layered directly onto the zero-regret baseline (`nicsuzor/mem#889`, `nicsuzor/academicOps#3829`, and template `< 8 KB` / `{name, params}` guidance). Option D delivers immediate schema shrinkage (~30.1% from moving CAD bridges local-only, and >12x per role portal when isolating 12 core telemetry tools from the 121-tool catalog) using native gateway portal configuration rather than custom proxies, reduces sweep spill pressure by shifting batch workflows off `agy` onto `claude-code`, and aligns cleanly with MCP `2026-07-28` (`outputSchema`, `structuredContent`, `nextCursor`, `resource_link`) as well as Anthropic's Tool Search and Programmatic Tool Calling paradigm. Option B remains available if post-Option-D telemetry still justifies pre-compiled sweep briefs.

### Consequences

- Good, because moving CAD bridges local-only removes ~245 unused tools (~219 KB) from remote portals while keeping local CAD ergonomics clean.
- Good, because role-scoped portals (`work`, direct `core` without code-mode, and minimal `obs`) cut catalog size ~12-14x with zero bespoke gateway code.
- Good, because server-side projections (`nicsuzor/mem#889`) make both direct-tool and code-mode portals return compact payloads under ~8 KB.
- Bad, because callers and infrastructure must migrate endpoint URLs per role and verify native gateway parity before retiring the backward-compatible default portal.
- Bad, because recurring daily sweeps still issue multi-turn discovery calls unless Option B delta pre-compilation is added later.

## History

- 2026-12-02: Adopted Option D layered on zero-regret fixes (`nicsuzor/mem#889` merged to `main`, `nicsuzor/academicOps#3829` merged to `dev`) and directed CAD bridges local-only ahead of micro-portal rollout (the user, session direction). Effect not measured yet (baseline telemetry measured 1-2 December 2026).

---
status: proposed
date: 2026-12-24
decision-makers: framework maintainers
---

# Remove Knowledge-Base Search Tool Grants From Ida's Agent Definition

## Context and Problem Statement

Commit `d0802100b` originally added all ten read-only `mcp__pkb__pkb_*` tools to `plugins/ida/agents/ida.md` when Ida was allowed to read and search the knowledge base directly. Later changes (`4ca8f8519`, `943096fcc`, and [ADR 0011](0011-receivers-send-back-unfaithful-briefs.md)) narrowed Ida's read-only knowledge-base tools strictly to `"reading a record already named, not for searching"` and routed knowledge-base lookups to `crew:pauli`, but left `mcp__pkb__pkb_search` (`plugins/ida/agents/ida.md:17`) and `mcp__pkb__pkb_locate` (`plugins/ida/agents/ida.md:23`) in the frontmatter `tools:` allowlist.

As a class, stale search tool grants in a shared agent allowlist that contradict a narrowed delegation rule let fast-tier models bypass crew delegation (`crew:pauli`) and its scope discipline (default-scope searches and stop-on-empty bounds). In live runs across multiple pre-releases (`v2.0.1-rc.8`, `v2.0.1-rc.9`, and 5/6 fast-tier Claude lookup runs in `v2.0.1-rc.16`), twins invoked `pkb_search` and `pkb_locate` directly (including unasked scope widening in one run) instead of delegating to `crew:pauli`, while mid-tier Claude and `agy` runs delegated cleanly.

How should `plugins/ida/agents/ida.md` enforce its existing `"not for searching"` boundary without breaking legitimate named-record reads or altering the ADR 0011 routing sentence?

**Implementation status**: Held (unbuilt) pending Step 6 independent alignment and axiom review (`specs/FRAMEWORK-CHANGE.md`). Lines 17 and 23 of `plugins/ida/agents/ida.md` remain unchanged until that review passes.

### Goal, Principles, and Classification

- **Goal**: Align `plugins/ida/agents/ida.md`'s frontmatter `tools:` allowlist with its existing delegation rule (`plugins/ida/agents/ida.md:63-65`, [ADR 0011](0011-receivers-send-back-unfaithful-briefs.md)) by removing `mcp__pkb__pkb_search` and `mcp__pkb__pkb_locate`, retaining named-record reads (`pkb_get_document`, `pkb_get_task`, `pkb_get_task_status`, `pkb_resolve`, `pkb_hydrate`, `pkb_status`) and leaving ADR 0011's verbatim routing sentence unchanged.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, `Know before changing`, and `Current state only`.
- **Classification**: **rule** (`specs/FRAMEWORK-CHANGE.md` step 2) -- narrowing `tools:` to block calls that loaded instructions already forbid is a mechanism that holds agents to a rule. Zero edits to universal axioms under `plugins/crew/rules/`.

## Considered Options

- **Option 1: Change nothing** -- Keeps `mcp__pkb__pkb_search` and `mcp__pkb__pkb_locate` in `plugins/ida/agents/ida.md:17,23`, preserving the contradiction with `plugins/ida/agents/ida.md:63` where fast-tier Claude twins bypass `crew:pauli` 5/6 times.
- **Option 2: Clarify or cut existing text only** -- Already attempted twice (`4ca8f8519`, `943096fcc`) plus ADR 0011's routing split (`a35276c55`). Loaded instructions alone proved insufficient on fast-tier Claude twins across `v2.0.1-rc.8`, `v2.0.1-rc.9`, and `v2.0.1-rc.16`.
- **Option 3: Remove `mcp__pkb__pkb_search` and `mcp__pkb__pkb_locate` from `plugins/ida/agents/ida.md` `tools:` (chosen)** -- Smallest subtraction matching the cited failure pattern (`pkb_search` and `pkb_locate`) and `plugins/ida/agents/ida.md:63`'s `"not for searching"` boundary, keeping named-record read tools and `pkb_list_documents`/`pkb_list_tasks` intact.
- **Option 4: Remove all read-only PKB tools (or also `pkb_list_documents`/`pkb_list_tasks`), or split face and twin into separate agent definitions** -- Removing named-record reads breaks legitimate named-record access such as personal style guides referenced in `plugins/ida/skills/rewrite/SKILL.md:61`. Removing `pkb_list_documents`/`pkb_list_tasks` lacks a cited failure pattern (`.agents/rules/enforcement-changes.md`). Splitting face and twin duplicates the persona for no benefit because face Ida never researches or searches either (`plugins/ida/agents/ida.md:37`).

## Decision Outcome

Chosen option: **Option 3: Remove `mcp__pkb__pkb_search` and `mcp__pkb__pkb_locate` from `plugins/ida/agents/ida.md` `tools:`** (once Step 6 independent review passes; zero body wording changes to `plugins/ida/agents/ida.md:63-69` and zero axiom edits).

### Enforcement Review (`.agents/rules/enforcement-changes.md`)

- **Trigger**: Agent tool-surface allowlist applied by Claude Code and OpenClaw when `ida` starts.
- **Surface**: `plugins/ida/agents/ida.md` frontmatter `tools:` only (no hooks, no `plugins/crew/rules/` changes).
- **Scope**: Removes the two search/locate tools only; enforces delegation routing (framework process), not workflow substance.
- **Lightest-first justification & cited failure pattern**: Instructions alone failed across `v2.0.1-rc.8`, `v2.0.1-rc.9`, and 5/6 fast-tier Claude lookup runs in `v2.0.1-rc.16`; deleting two stale frontmatter lines inherited from `d0802100b` is lighter than adding hooks or scripts.
- **Zero free-text or agent-name hooks**: Adds no hooks and changes no hook configuration.
- **Zero fallback routes**: Changes no MCP routing or fallback behaviour.

### Delivery, Leakage, and Placement Review (`specs/FRAMEWORK-CHANGE.md` Step 5)

- **Enforcement map check**: Checked `specs/enforcement/`; this repository has no separate deployment enforcement map, and the change modifies `plugins/ida/agents/ida.md` frontmatter rather than deployment coordinator, thread, or owner rules.
- **Audience**: Ida's twin (primary target) and face Ida (shares `plugins/ida/agents/ida.md`).
- **Delivery**:
  - **Claude Code**: `plugins/ida/agents/ida.md` (`read`) -> `build/clients/claude.py:153-161` (`read`) passes `mcp__*` entries verbatim into the built Claude `ida` agent (`observed` in `tests/test_build.py:1796-1804` and `v2.0.1-rc.16` live streams). Claude Code enforces `tools:` on both face and twin `ida:ida` sessions (`observed`).
  - **OpenClaw**: `plugins/ida/agents/ida.md` (`read`) -> `build/clients/openclaw.py:96-104` (`read`) uses `process_agent_tools_claude`; runtime enforcement `inferred`.
  - **Antigravity (`agy`)**: `plugins/ida/agents/ida.agy.yaml` (`read`) overlays native tools via `build/agents.py:93-108` (`read`), and `build/tools.py:113-114,163-167` (`read`) drops all `mcp__*` entries because `agy` attaches MCP tools unfiltered (`observed` in `tests/test_build.py:1770-1788` and `v2.0.1-rc.16` live runs). Therefore this change has **no mechanical effect on `agy`**, where Ida and her twin remain governed by `plugins/ida/agents/ida.md:63`'s instruction (which held across `v2.0.1-rc.16` `agy` runs).
  - **Prompt hydration hook**: `plugins/crew/hooks/handlers.py` (`read`) calls `pkb_search` over HTTP from the hook process outside the agent's `tools:` allowlist, so `UserPromptSubmit` hydration is unaffected.
- **Leakage and effect on face, twin, and `agy`**:
  - **Face Ida (Claude Code / OpenClaw)**: Also loses `pkb_search` and `pkb_locate` because face and twin share `plugins/ida/agents/ida.md`. Face Ida never answers or researches directly (`plugins/ida/agents/ida.md:37`); `plugins/ida/skills/rewrite/SKILL.md:61` reads named style-guide records via retained `pkb_get_document`. Zero functional loss; aligns face Ida's tool surface with her role.
  - **Twin Ida (Claude Code / OpenClaw)**: Loses `pkb_search` and `pkb_locate`, blocking direct knowledge-base searches and routing them to `crew:pauli` (`plugins/ida/agents/ida.md:63-65`), while retaining named-record reads (`pkb_get_document`, `pkb_get_task`, `pkb_get_task_status`, `pkb_resolve`, `pkb_hydrate`, `pkb_status`).
  - **`agy`**: No mechanical effect (MCP tools attach unfiltered); remains instruction-governed by `plugins/ida/agents/ida.md:63`.
  - **Outside `ida` sessions**: None (`plugins/ida/agents/ida.md` loads only in Ida and twin sessions; `crew:pauli` retains full knowledge-base search access).
- **Placement**: `plugins/ida/agents/ida.md` frontmatter `tools:` is the single canonical allowlist for Ida on Claude Code and OpenClaw; no other file grants these tools to Ida.

### Consequences

- Good, because it removes the contradiction between `plugins/ida/agents/ida.md`'s frontmatter and line 63, stops fast-tier Claude twins from bypassing `crew:pauli` and widening search scope via `pkb_search` or `pkb_locate`, deletes two stale grants from `d0802100b`, and adds no hooks or persona duplication.
- Bad, because it has no mechanical effect on `agy` due to unfiltered MCP attachment.
- Bad, because `pkb_list_documents` and `pkb_list_tasks` remain granted and rely on instructions.
- Bad, because if a future face or twin flow genuinely needs knowledge-base search without `crew:pauli`, it must route through `crew:pauli` or revisit this record.

### What Would Show This Decision Wrong

- Legitimate named-record reads failing without `pkb_search` or `pkb_locate`.
- Fast-tier Claude twins pivoting to `pkb_list_documents` or `pkb_list_tasks` to search instead of delegating to `crew:pauli`.
- `agy` twins searching directly despite `plugins/ida/agents/ida.md:63`.

## History

- **2026-12-24**: Proposed after `v2.0.1-rc.16` live runs showed fast-tier Claude twins still calling `pkb_search` and `pkb_locate` directly (5/6 lookup runs) despite `4ca8f8519`, `943096fcc`, and `a35276c55`. Left unbuilt pending Step 6 independent alignment and axiom review (`specs/FRAMEWORK-CHANGE.md`).

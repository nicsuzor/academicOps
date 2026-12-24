---
status: accepted
date: 2026-12-24
decision-makers: framework maintainers
---

# Remove Knowledge-Base Search Tool Grants From Ida's Agent Definition

## Context and Problem Statement

Commit `d0802100b` originally added all ten read-only `mcp__pkb__pkb_*` tools to `plugins/ida/agents/ida.md` when Ida was allowed to read and search the knowledge base directly. Later changes (`4ca8f8519`, `943096fcc`, and [ADR 0011](0011-receivers-send-back-unfaithful-briefs.md)) narrowed Ida's read-only knowledge-base tools strictly to `"reading a record already named, not for searching"` and routed knowledge-base lookups to `crew:pauli`, but left `mcp__pkb__pkb_search` and `mcp__pkb__pkb_locate` (previously lines 17 and 23) in the frontmatter `tools:` allowlist.

As a class, stale search tool grants in a shared agent allowlist that contradict a narrowed delegation rule let fast-tier models bypass crew delegation (`crew:pauli`) and its scope discipline (default-scope searches and stop-on-empty bounds). Repeated live Claude Code failures show loaded instructions alone do not hold:

- **Pre-`v2.0.1-rc.8`**: live test showed the twin searching the knowledge base directly instead of delegating to `crew:pauli` (specific tool name and model tier unspecified in commit message); addressed by wording fix `4ca8f8519` (`v2.0.1-rc.8`).
- **`v2.0.1-rc.8`**: rerun on Claude Code again showed the twin searching directly (specific tool name and model tier unspecified in commit message); addressed by wording fix `943096fcc` (`v2.0.1-rc.9`, which is the fix commit, not a cited failing release).
- **`v2.0.1-rc.16`** (after ADR 0011's routing split `a35276c55`): across 6 fast-tier Claude lookup runs, twins invoked `mcp__pkb__pkb_search` directly in **5/6** runs (1/6 delegated to `crew:pauli`), also invoked `mcp__pkb__pkb_locate` directly in **2/6** runs, and widened `pkb_search` unasked (`tiers: "all"`, `include_done: true`, `include_superseded: true`) in **1/6** run; **9/9** mid-tier Claude lookup runs and all `agy` runs delegated cleanly. Zero calls hit `pkb_hydrate`, `pkb_list_documents`, or `pkb_list_tasks`.
- **`v2.0.1-rc.17`** (with this record still unbuilt): reproduced the same pattern -- fast-tier Claude twins called `pkb_search` directly in **5/6** single-turn lookup runs (the 1 passing run escalated the twin to mid-tier; 1 run widened all four scope flags after a claim-check scope gap), while mid-tier Claude and `agy` runs delegated cleanly.

Current position in `plugins/ida/agents/ida.md`: `mcp__pkb__pkb_search`, `mcp__pkb__pkb_locate`, and the four remaining discovery, listing, and retrieval grants (`mcp__pkb__pkb_list_documents`, `mcp__pkb__pkb_list_tasks`, `mcp__pkb__pkb_resolve`, `mcp__pkb__pkb_hydrate`) have been removed from the frontmatter `tools:` allowlist, leaving `mcp__pkb__hearsay_verify_claims` and the 4 retained `mcp__pkb__pkb_*` tools (`pkb_get_document`, `pkb_get_task`, `pkb_get_task_status`, `pkb_status`); line 64 restricts those tools to `"for reading a record already named, not for searching"`.

How should `plugins/ida/agents/ida.md` enforce its existing `"not for searching"` boundary without breaking legitimate named-record reads or altering the ADR 0011 routing sentence?

**Implementation status**: Accepted and built. The original two-line removal (`mcp__pkb__pkb_search`, `mcp__pkb__pkb_locate`) passed Step 6 independent review on `7aca23276`, and the 2026-12-24 four-line amendment (`mcp__pkb__pkb_list_documents`, `mcp__pkb__pkb_list_tasks`, `mcp__pkb__pkb_resolve`, `mcp__pkb__pkb_hydrate`) passed Step 6 independent review on `06224b662` (PR #3962 comment `8029073694`); awaits Step 10 full review before merge.

### Goal, Principles, and Classification

- **Goal**: Align `plugins/ida/agents/ida.md`'s frontmatter `tools:` allowlist with its existing delegation rule (`plugins/ida/agents/ida.md:64-66`, [ADR 0011](0011-receivers-send-back-unfaithful-briefs.md)) by removing `mcp__pkb__pkb_search` and `mcp__pkb__pkb_locate`, retaining:
  - named-record reads: `pkb_get_document`, `pkb_get_task`, `pkb_get_task_status`;
  - explicit identifier/title resolution: `pkb_resolve`;
  - prompt-based retrieval briefing (builds a bounded `<pkb-context>` pointer brief via retrieval and reranking): `pkb_hydrate`;
  - index-freshness and queue diagnostics: `pkb_status`;
  - listing tools: `pkb_list_documents`, `pkb_list_tasks`;
    and leaving ADR 0011's verbatim routing sentence unchanged.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, `Know before changing`, and `Current state only`.
- **Classification**: **rule** (`specs/FRAMEWORK-CHANGE.md` step 2) -- narrowing `tools:` to block calls that loaded instructions already forbid is a mechanism that holds agents to a rule. Zero edits to universal axioms under `plugins/crew/rules/`.

## Considered Options

- **Option 1: Change nothing** -- Would have kept `mcp__pkb__pkb_search` and `mcp__pkb__pkb_locate` in `plugins/ida/agents/ida.md` frontmatter, preserving the contradiction with `plugins/ida/agents/ida.md:64` where fast-tier Claude twins bypass `crew:pauli` (`pkb_search` in 5/6 lookup runs and `pkb_locate` in 2/6 in `v2.0.1-rc.16`; `pkb_search` in 5/6 single-turn lookup runs in `v2.0.1-rc.17`).
- **Option 2: Clarify or cut existing text only** -- Already attempted twice (`4ca8f8519` for pre-`v2.0.1-rc.8`, `943096fcc` for `v2.0.1-rc.8`) plus ADR 0011's routing split (`a35276c55`). Loaded instructions alone proved insufficient on fast-tier Claude twins in `v2.0.1-rc.16` and `v2.0.1-rc.17`.
- **Option 3: Remove `mcp__pkb__pkb_search` and `mcp__pkb__pkb_locate` from `plugins/ida/agents/ida.md` `tools:` (chosen)** -- Smallest subtraction matching the cited failure pattern (`pkb_search` and `pkb_locate`) and `plugins/ida/agents/ida.md:64`'s `"not for searching"` boundary, keeping named-record reads (`pkb_get_document`, `pkb_get_task`, `pkb_get_task_status`), `pkb_resolve`, `pkb_status`, `pkb_hydrate`, and `pkb_list_documents`/`pkb_list_tasks` intact.
- **Option 4: Remove all read-only PKB tools (or also `pkb_hydrate`, `pkb_list_documents`, `pkb_list_tasks`), or split face and twin into separate agent definitions** -- Removing named-record reads breaks legitimate named-record access such as personal style guides referenced in `plugins/ida/skills/rewrite/SKILL.md:61`. Removing `pkb_hydrate`, `pkb_list_documents`, or `pkb_list_tasks` lacks a cited failure pattern (0 calls observed in `v2.0.1-rc.16` Claude lookup telemetry and `v2.0.1-rc.17` judge reports; `.agents/rules/enforcement-changes.md`). Splitting face and twin duplicates the persona for no benefit because face Ida never researches or searches either (`plugins/ida/agents/ida.md:35`).

## Decision Outcome

Chosen option: **Option 3: Remove `mcp__pkb__pkb_search` and `mcp__pkb__pkb_locate` from `plugins/ida/agents/ida.md` `tools:`** (built after Step 6 independent review passed on `7aca23276`; zero body wording changes to `plugins/ida/agents/ida.md:64-70` and zero axiom edits).

### Enforcement Review (`.agents/rules/enforcement-changes.md`)

- **Trigger**: Agent tool-surface allowlist applied by Claude Code and OpenClaw when `ida` starts.
- **Surface**: `plugins/ida/agents/ida.md` frontmatter `tools:` only (no hooks, no `plugins/crew/rules/` changes).
- **Scope**: Removes the two search/locate tools only; enforces delegation routing (framework process), not workflow substance.
- **Lightest-first justification & cited failure pattern**: Instructions alone failed pre-`v2.0.1-rc.8` (fixed by `4ca8f8519` / `v2.0.1-rc.8`), on `v2.0.1-rc.8` (fixed by `943096fcc` / `v2.0.1-rc.9`; tool name and model tier unspecified in commit messages), in `v2.0.1-rc.16` (5/6 fast-tier Claude lookup runs called `pkb_search`, 2/6 called `pkb_locate`, 1/6 widened unasked; 9/9 mid-tier delegated), and in `v2.0.1-rc.17` (5/6 fast-tier Claude single-turn lookup runs called `pkb_search`, 1/6 escalated to mid-tier and delegated, 1 widened all four scope flags after a claim-check scope gap). Deleting two stale frontmatter lines inherited from `d0802100b` is lighter than adding hooks or scripts.
- **Zero free-text or agent-name hooks**: Adds no hooks and changes no hook configuration.
- **Zero fallback routes**: Changes no MCP routing or fallback behaviour.

### Delivery, Leakage, and Placement Review (`specs/FRAMEWORK-CHANGE.md` Step 5)

- **Enforcement map check**: Checked `specs/enforcement/`; this repository has no separate deployment enforcement map, and the change modifies `plugins/ida/agents/ida.md` frontmatter rather than deployment coordinator, thread, or owner rules.
- **Audience**: Ida's twin (primary target) and face Ida (shares `plugins/ida/agents/ida.md`).
- **Delivery**:
  - **Claude Code**: `plugins/ida/agents/ida.md` (`read`) -> `build/clients/claude.py:153-161` (`read`) passes `mcp__*` entries verbatim into the built Claude `ida` agent (`observed`: `tests/test_build.py:1767` asserts `mcp__pkb__pkb_search` pass-through on a synthetic plugin; `tests/test_build.py:1796-1804` asserts `mcp__pkb__hearsay_verify_claims` and `Skill` in `ida-claude`; also observed in `v2.0.1-rc.16` and `v2.0.1-rc.17` live streams). Claude Code enforces `tools:` on both face and twin `ida:ida` sessions (`observed`).
  - **OpenClaw**: `plugins/ida/agents/ida.md` (`read`) -> `build/clients/openclaw.py:96-104` (`read`) uses `process_agent_tools_claude`; runtime enforcement `inferred`.
  - **Antigravity (`agy`)**: In `build/clients/agy.py:239` (`read`), `resolve_client_agents(agents_dir, "agy")` runs first; via `build/agents.py:60,93-108` (`read`; `merged = {**base_fm, **overlay_fm}`), `plugins/ida/agents/ida.agy.yaml` (`read`) replaces `ida.md`'s `tools:` key completely with 8 native `agy` tools and zero `mcp__*` entries _before_ `process_agent_tools_agy` (`build/tools.py`) executes (`observed` in `tests/test_build.py:1770-1788` and `v2.0.1-rc.16`/`v2.0.1-rc.17` live runs). `build/tools.py:113-114,163-167` (`read`) is the general fallback path that drops `mcp__*` entries for agents without an `.agy.yaml` `tools:` overlay, not the branch executed for `ida`. Therefore this change has **no mechanical effect on `agy`**, where Ida and her twin remain governed by `plugins/ida/agents/ida.md:64`'s instruction (which held across `v2.0.1-rc.16` and `v2.0.1-rc.17` `agy` runs).
  - **Prompt hydration hook**: `plugins/crew/hooks/handlers.py` (`read`) calls `pkb_search` over HTTP from the hook process outside the agent's `tools:` allowlist, so `UserPromptSubmit` hydration is unaffected.
- **Leakage and effect on face, twin, and `agy`**:
  - **Face Ida (Claude Code / OpenClaw)**: Also loses `pkb_search` and `pkb_locate` because face and twin share `plugins/ida/agents/ida.md`. Face Ida never answers or researches directly (`plugins/ida/agents/ida.md:35`); `plugins/ida/skills/rewrite/SKILL.md:61` reads named style-guide records via retained `pkb_get_document`. Zero functional loss; aligns face Ida's tool surface with her role.
  - **Twin Ida (Claude Code / OpenClaw)**: Loses `pkb_search` and `pkb_locate`, blocking direct knowledge-base searches and routing them to `crew:pauli` (`plugins/ida/agents/ida.md:64-66`), while retaining named-record reads (`pkb_get_document`, `pkb_get_task`, `pkb_get_task_status`), explicit identifier/title resolution (`pkb_resolve`), prompt-based retrieval briefing (`pkb_hydrate`), index-freshness and queue diagnostics (`pkb_status`), and listing tools (`pkb_list_documents`, `pkb_list_tasks`).
  - **`agy`**: No mechanical effect (MCP tools attach unfiltered); remains instruction-governed by `plugins/ida/agents/ida.md:64`.
  - **Outside `ida` sessions**: None (`plugins/ida/agents/ida.md` loads only in Ida and twin sessions; `crew:pauli` retains full knowledge-base search access).
- **Placement**: `plugins/ida/agents/ida.md` frontmatter `tools:` is the single canonical allowlist for Ida on Claude Code and OpenClaw; no other file grants these tools to Ida.

### Consequences

- Good, because it removes the contradiction between `plugins/ida/agents/ida.md`'s frontmatter and line 64, stops fast-tier Claude twins from bypassing `crew:pauli` and widening search scope via `pkb_search` or `pkb_locate`, deletes two stale grants from `d0802100b`, and adds no hooks or persona duplication.
- Bad, because it has no mechanical effect on `agy` due to unfiltered MCP attachment.
- Bad, because `pkb_hydrate` (prompt-based retrieval briefing), `pkb_list_documents`, and `pkb_list_tasks` remain granted and rely on instructions.
- Bad, because if a future face or twin flow genuinely needs knowledge-base search without `crew:pauli`, it must route through `crew:pauli` or revisit this record.

### What Would Show This Decision Wrong

- Legitimate named-record reads failing without `pkb_search` or `pkb_locate`.
- Fast-tier Claude twins pivoting to `pkb_hydrate`, `pkb_list_documents`, or `pkb_list_tasks` to search instead of delegating to `crew:pauli`.
- `agy` twins searching directly despite `plugins/ida/agents/ida.md:64`.

### 2026-12-24 Accepted Amendment (Remove Remaining Discovery and Listing Tool Grants -- Built)

**Implementation status**: Accepted and **built** after independent Step 6 alignment and axiom review returned `PASS` on `06224b662` (PR #3962 comment `8029073694`). `mcp__pkb__pkb_list_documents`, `mcp__pkb__pkb_list_tasks`, `mcp__pkb__pkb_resolve`, and `mcp__pkb__pkb_hydrate` are removed from `plugins/ida/agents/ida.md` frontmatter `tools:`; awaits Step 10 full review and post-build live verification.

- **Trigger and `v2.0.1-rc.19` confirmation data**: In `v2.0.1-rc.19` live re-testing (owner's deployment verification notes outside this repository), this decision excluded `mcp__pkb__pkb_search` and `mcp__pkb__pkb_locate` on **24/24** Claude Ida invocations. Mid-tier Claude twins (**7/7** lookup turns), fast-tier Claude runs that explicitly escalated the twin to mid-tier (**2/2**), and `agy` twins (**7/7**) delegated cleanly to `crew:pauli`. However, **5/5 fast-tier Claude twins** bypassed `crew:pauli` by pivoting to the remaining discovery and listing tools: `pkb_list_documents` in **5/5** lookup runs (20 total calls, including speculative partial-title widening on empty searches in **2/2** empty-search runs) and `pkb_resolve` in **3/5** lookup runs (no record ID supplied; at least 1/3 with a free-text `prompt` argument), alongside `pkb_get_document` calls in **3/5** runs (at least **2/5** alias-guessing). This triggers `"What Would Show This Decision Wrong"` above. Note also that face Ida omitted `model` on **8/12** spawns (**8/9** spawns resolving to fast-tier twins; 1/12 passed fast-tier explicitly, 3/12 escalated to mid-tier; addressed separately by a short-path explicit-model reminder in `plugins/ida/agents/ida.md:35`), while the allowlist must still hold whenever a twin runs on the fast tier.
- **Goal**: Remove the four remaining discovery, listing, and prompt-retrieval grants (`mcp__pkb__pkb_list_documents`, `mcp__pkb__pkb_list_tasks`, `mcp__pkb__pkb_resolve`, `mcp__pkb__pkb_hydrate`) from `plugins/ida/agents/ida.md` frontmatter `tools:`, retaining strictly named-record reads (`pkb_get_document`, `pkb_get_task`, `pkb_get_task_status`), non-searching diagnostics (`pkb_status`), and `hearsay_verify_claims`.
- **Principles served (`specs/VISION.md`)**: `Simple wins`, `Subtract before adding`, `General, never specific`, `Agents judge; mechanisms deliver`, `Authority is what was asked`, `Know before changing`, and `Current state only`.
- **Classification**: **rule** (`specs/FRAMEWORK-CHANGE.md` step 2) -- narrowing `tools:` to block discovery and listing bypasses of an existing delegation rule is a mechanism that holds agents to a rule. Zero edits to universal axioms under `plugins/crew/rules/` (no Step 7 two-reviewer axiom approval required).

#### Considered Options

- **Option A: Change nothing** -- Leaves `pkb_list_documents`, `pkb_list_tasks`, `pkb_resolve`, and `pkb_hydrate` in `plugins/ida/agents/ida.md` frontmatter, where **5/5** fast-tier Claude twins bypassed `crew:pauli` in `v2.0.1-rc.19`.
- **Option B: Clarify or cut existing text only** -- Instructions alone already failed across `v2.0.1-rc.8`, `v2.0.1-rc.16`, `v2.0.1-rc.17`, and `v2.0.1-rc.19` on fast-tier Claude twins.
- **Option C: Remove only `pkb_list_documents` and `pkb_resolve`** -- Leaves sibling listing tool `pkb_list_tasks` and prompt-retrieval tool `pkb_hydrate` (both already flagged in `"What Would Show This Decision Wrong"`) as immediate next pivot targets.
- **Option D: Remove all four remaining discovery, listing, and retrieval grants (`pkb_list_documents`, `pkb_list_tasks`, `pkb_resolve`, `pkb_hydrate`) (chosen, built)** -- Smallest subtraction matching the observed pivot class and `plugins/ida/agents/ida.md:64`'s `"for reading a record already named, not for searching"` boundary, while preserving named-record reads, `pkb_status`, and `hearsay_verify_claims`.
- **Option E: Also remove named-record reads (`pkb_get_document`, `pkb_get_task`, `pkb_get_task_status`) or `pkb_status`** -- Rejected: breaks follow-up reads of supplied record IDs and `plugins/ida/skills/rewrite/SKILL.md:61` personal style guides; `pkb_status` cannot search or list.
- **Option F: Mandate a mid-tier-or-above model for Ida's twin** -- Rejected as out of scope: model-tier cost/budget policy is reserved to the owner, and still leaves stale non-read grants contradicting `plugins/ida/agents/ida.md:64`.

#### Enforcement Review (`.agents/rules/enforcement-changes.md`)

- **Trigger**: Agent tool-surface allowlist applied by Claude Code and OpenClaw when `ida` starts.
- **Surface**: `plugins/ida/agents/ida.md` frontmatter `tools:` only (previously lines 20-23; no hooks, no `plugins/crew/rules/` changes).
- **Scope**: Enforces delegation routing (framework process), not workflow substance.
- **Lightest-first justification and cited failure pattern**: Instructions alone failed across `v2.0.1-rc.8`, `v2.0.1-rc.16`, `v2.0.1-rc.17`, and `v2.0.1-rc.19`; removing `pkb_search` and `pkb_locate` moved **5/5** fast-tier Claude twins to `pkb_list_documents` (**5/5**, 20 calls) and `pkb_resolve` (**3/5**). Deleting four stale frontmatter lines is lighter than hooks or scripts.
- **Zero free-text or agent-name hooks**: Adds no hooks and changes no hook configuration.
- **Zero fallback routes**: Changes no MCP routing or fallback behaviour.

#### Delivery, Leakage, and Placement (`specs/FRAMEWORK-CHANGE.md` Step 5)

- **Enforcement map check**: Checked `specs/enforcement/`; this repository has no separate deployment enforcement map, and the change modifies `plugins/ida/agents/ida.md` frontmatter rather than deployment coordinator, thread, or owner rules.
- **Audience**: Ida's twin (primary target) and face Ida (shares `plugins/ida/agents/ida.md`).
- **Delivery**:
  - **Claude Code**: `read` in `build/clients/claude.py:153-193`; `observed` in `v2.0.1-rc.19` `init.tools` (**24/24** Claude Ida invocations).
  - **OpenClaw**: `read` in `build/clients/openclaw.py:96-104`; runtime enforcement `inferred`.
  - **Antigravity (`agy`)**: `read` in `build/clients/agy.py:239` and `build/agents.py:60,93-108` -- `plugins/ida/agents/ida.agy.yaml` replaces `tools:` before `process_agent_tools_agy` runs, and MCP tools attach unfiltered, so this amendment has **no mechanical effect on `agy`**, where `plugins/ida/agents/ida.md:64` held **7/7** in `v2.0.1-rc.19`.
  - **Prompt hydration hook**: `read` in `plugins/crew/hooks/handlers.py` -- calls over HTTP outside agent `tools:`, so `UserPromptSubmit` hydration is unaffected by removing `mcp__pkb__pkb_hydrate`.
- **Leakage**:
  - **Face Ida (Claude Code / OpenClaw)**: Also loses the four discovery and listing tools (zero functional loss: face Ida never searches or lists, and reads named style guides via retained `pkb_get_document`).
  - **Outside `ida` sessions**: None (`crew:pauli` retains full knowledge-base search, list, resolve, and hydrate access).
- **Placement**: `plugins/ida/agents/ida.md` frontmatter `tools:` is the single canonical allowlist for Claude Code and OpenClaw.

#### Post-Step-6 Build Checklist (Executed After Step 6 PASS)

- [x] Removed `mcp__pkb__pkb_list_documents`, `mcp__pkb__pkb_list_tasks`, `mcp__pkb__pkb_resolve`, and `mcp__pkb__pkb_hydrate` (previously lines 20-23) from `plugins/ida/agents/ida.md`.
- [x] Updated shifted `ida.md` line citations across ADR 0010 (`:57` -> `:53`), ADR 0012 (`:61-67` -> `:57-63`, `:35` -> `:31`), and ADR 0013 (`:29,:31,:35,:61,:63-65,:67` -> `:25,:27,:31,:57,:59-61,:63`); ADR 0011 cites only historical `ida.md:53`.
- [x] Updated this record's current-state summary, `## History`, the three non-blocking Step 6 precision refinements, and `specs/README.md:23`.
- [x] Ran `make lint`, `make test`, and `make build-test`; post-build live verification on fast-tier and mid-tier Claude and `agy` follows pre-release publish.

#### Consequences and What Would Show This Amendment Wrong

- Good, because it closes the remaining non-read discovery/listing bypasses for fast-tier Claude twins while keeping named-record reads, `pkb_status`, and `hearsay_verify_claims` intact.
- Bad, because it has no mechanical effect on `agy`, and a caller supplying only an unresolved title rather than an ID must route through `crew:pauli`.
- **What would show this amendment wrong**: legitimate named-record reads failing when a caller supplies an unresolved title rather than an ID; fast-tier Claude twins continuing to bypass `crew:pauli` by guessing aliases or IDs in `pkb_get_document` (observed in at least **2/5** of the **3/5** `v2.0.1-rc.19` runs calling `pkb_get_document` alongside listing and resolve calls); or `agy` twins searching directly despite `plugins/ida/agents/ida.md:64`.

## History

- **2026-12-24**: Proposed after `v2.0.1-rc.16` live runs showed fast-tier Claude twins still calling `pkb_search` (5/6 lookup runs) and `pkb_locate` (2/6 lookup runs) directly despite `4ca8f8519`, `943096fcc`, and `a35276c55`. Left unbuilt pending Step 6 independent alignment and axiom review (`specs/FRAMEWORK-CHANGE.md`).
- **2026-12-24 (Step 6 REVISE answered)**: Independent Step 6 review returned `REVISE` on `8b3d1e24` (decision sound; three factual/completeness defects). Revised in place to (1) reclassify `pkb_hydrate` (prompt-based retrieval briefing) and `pkb_status` (index-freshness diagnostics) accurately and track `pkb_hydrate` alongside `pkb_list_documents`/`pkb_list_tasks` as residual risk, (2) correct pre-`v2.0.1-rc.8` / `v2.0.1-rc.8` release attribution and per-tool `v2.0.1-rc.16` counts while recording `v2.0.1-rc.17` reproduction data, and (3) describe `agy`'s `ida.agy.yaml` replacement path accurately (`build/clients/agy.py:239`, `build/agents.py:60,93-108`) with `build/tools.py:113-114,163-167` noted as the fallback path; also added `tests/test_build.py:1767` to the Claude pass-through citation. Remains held unbuilt pending independent Step 6 re-review.
- **2026-12-24 (Step 6 PASS & built)**: Independent Step 6 re-review of `7aca23276` returned `PASS`, clearing the two-line removal independently. Removed `mcp__pkb__pkb_search` and `mcp__pkb__pkb_locate` from `plugins/ida/agents/ida.md` frontmatter `tools:`, updated `specs/README.md` and shifted `ida.md` line citations, and marked this record `accepted`.
- **2026-12-24 (proposed rule-class amendment, held unbuilt)**: Recorded `v2.0.1-rc.19` live re-test results (ADR 0012 held 24/24 in `init.tools` and mid-tier Claude/`agy` delegated 7/7, but 5/5 fast-tier Claude twins bypassed `crew:pauli` via `pkb_list_documents` 5/5 and `pkb_resolve` 3/5, triggering `"What Would Show This Decision Wrong"`). Proposed removing `mcp__pkb__pkb_list_documents`, `mcp__pkb__pkb_list_tasks`, `mcp__pkb__pkb_resolve`, and `mcp__pkb__pkb_hydrate` from `plugins/ida/agents/ida.md` frontmatter `tools:`, retaining named-record reads, `pkb_status`, and `hearsay_verify_claims`. Left unbuilt pending independent Step 6 alignment and axiom review (`specs/FRAMEWORK-CHANGE.md`).
- **2026-12-24 (Step 6 PASS & amendment built)**: Independent Step 6 alignment and axiom review of `06224b662` returned `PASS` (PR #3962 comment `8029073694`) with three non-blocking precision notes. Removed `mcp__pkb__pkb_list_documents`, `mcp__pkb__pkb_list_tasks`, `mcp__pkb__pkb_resolve`, and `mcp__pkb__pkb_hydrate` from `plugins/ida/agents/ida.md` frontmatter `tools:`, folded in the three precision refinements (`pkb_get_document` / `pkb_resolve` argument phrasing, `8/12` spawn-model denominator, and complete shifted line-citation list), updated shifted `ida.md` line citations across ADRs 0010, 0012, and 0013 (ADR 0011 cites only historical `ida.md:53`), and updated `specs/README.md:23`. Awaits Step 10 full review and post-build live verification.

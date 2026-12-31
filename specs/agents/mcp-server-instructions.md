---
title: MCP Server Instructions and Resource Namespaces
status: ready
---

# MCP Server Instructions and Resource Namespaces

Governs **owned MCP servers** (`polecat`, `pkb`, and `hearsay`). Third-party servers and unmanaged upstreams are outside this contract.

## Tight Coupling Only

An owned MCP server's instructions and resources hold **only** information tightly coupled to that server's own API, data model, CRUD/search semantics, and server-enforced behavior--such that an instruction change corresponds to a server functionality change.

- **Workflows stay out of MCP servers**: Workflow templates live in the configured workflow store or plugin skills, never compiled into server binaries or intercepting vault lookups.
- **Generic domain skills stay in plugins**: Reusable authoring or domain skills (such as argument-structuring skills) live in `plugins/*/skills/`, never in MCP servers.
- **Universal axioms live in `plugins/ida/rules/`**: See [axioms-ownership.md](../enforcement/axioms-ownership.md).

## Source Directory to MCP Resource Namespace Mapping

| Source Path in Server Repo | MCP Resource URI (`<scheme>` = server name) | Loading Tier | Allowed Content |
| :- | :- | :- | :- |
| `<repo>/instructions/instructions.md` | `<scheme>://instructions` and `InitializeResult.instructions` (+ `server/discover`) | Compile-time (runtime-templated handshake token) | **Handshake entry point** (<= 4,096 chars): 1-sentence purpose, core API invariants, compact tool cheat-sheet, `<scheme>://` resource index, and optional 12-hour rotating handshake tokens templated at runtime into `InitializeResult.instructions`, `<scheme>://instructions`, and `server/discover`. |
| `<repo>/instructions/guides/<slug>.md` | `<scheme>://guides/<slug>` | Compile-time | **Server-coupled reference guides**: CRUD, search semantics, schema/graph model, dispatch mechanics (`pkb://guides/*`, `polecat://guides/dispatch`). |
| `<repo>/config/rules/<slug>/*.md` | `<scheme>://rules/<slug>` | Runtime (synced at build) | **Server-enforced rules** (e.g., `hearsay://rules/axioms` enforced by `verify_claims`). |
| `<repo>/config/prompts/prose/*.md` _(or `<repo>/instructions/prose/<slug>.md`)_ | `<scheme>://prose/<slug>` | Runtime or compile-time | **Server-coupled output/style contracts** directly paired with server tools (e.g., `hearsay://prose/style-guide` paired with `prose_style_guide`). |
| _(Computed handler -- no `.md` file)_ | `<scheme>://telemetry/<slug>` | Dynamic (read-time, no TTL) | **Live read-only server snapshots** synthesized from runtime state/DB (e.g., `hearsay://telemetry/summary`). |

**Explicitly excluded namespaces:**

- **`<scheme>://workflows/*`**: Excluded. Workflows live in the configured workflow store or plugin skills, never in server binaries.
- **`<scheme>://skills/*`** for generic skills: Excluded. Only a server-specific protocol tightly coupled to a server tool belongs on that server, under `<scheme>://guides/<slug>` or `<scheme>://instructions`.

## Strict Build Validation (No Fallbacks)

- **Fail-fast YAML frontmatter**: Every `.md` file under `<repo>/instructions/` MUST start with valid YAML frontmatter containing non-empty `name` and `description` strings. Missing, malformed, or incomplete frontmatter must fail the build--never fall back to `#` headings, file stems, or first-paragraph sentences.
- **Fail-fast axiom sync**: Build sync scripts that bundle universal axioms for server enforcement must read exclusively from `plugins/ida/rules/` and fail non-zero if absent or empty, with no fallback to legacy `crew`, `crew-claude`, or `skills/axioms` paths.
- **Deterministic listing**: `resources/list` returns static resources sorted lexicographically with `mimeType: "text/markdown"` and byte `size`.

## Hierarchy and Portal URI Rules

1. **1:1 path mapping**: `<repo>/instructions/<rel-path>.md` maps to `<scheme>://<rel-path-without-.md>`, with the single root exception `instructions.md` mapping to `<scheme>://instructions`.
2. **Shallow depth**: `instructions` is a singleton (depth 1); `guides/`, `rules/`, and `prose/` are flat (depth 2: `<scheme>://<ns>/<slug>`), nesting to depth 3 only when a subsystem requires distinct sub-manuals.
3. **No tree inheritance**: `resources/list` is a flat array; `/` is a naming convention only and reading a child URI does not auto-load `<scheme>://instructions`.
4. **Portal URI canonicalization**: Portal aggregators must preserve canonical `<scheme>://` URIs (or normalize unprefixed URIs on `read_resource`) without double-prefixing (such as `pkb_pkb://` or `hearsay_hearsay://`), so resource links in `instructions.md` match callable `read_resource` URIs.

## Unsupported MCP Harness Features

Across Antigravity, Gemini CLI / Cloud, Claude Code, and Claude.ai / Desktop:

- **Sampling (`sampling/createMessage`)**: Unsupported across all four (deprecated in MCP `2026-07-28`); do not use.
- **Resource Subscriptions (`resources/subscribe`)**: Unsupported across all four (Claude Code has only an opt-in experimental events beta requiring interactive user approval); treat resources as pull-only.
- **Model-invoked Prompts (`prompts/list`, `prompts/get`)**: Not exposed as agent tools in Antigravity; never place agent-required instructions exclusively in MCP Prompts.
- **Resource Templates (`resources/templates/list`), Completions, Roots, Logging**: Not exposed or relied upon (Roots and Logging deprecated in MCP `2026-07-28`).

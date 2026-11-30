---
name: hydrate
description: Fast disambiguation index--extract ambiguous terms from an ask, run parallel semantic searches, and return a concise shortlist of IDs with one-line snippets, flagging potential overlap with unfinished tasks. Does not open bodies, synthesise, or write to the graph.
---

# Hydrate

Fast disambiguation index. Identify ambiguous terms in an ask, locate matching graph entries via semantic search, and return a curated shortlist of IDs. Do not read full bodies, summarise context, or write to the graph. Callers checking an ask's subject for prior decisions or constraints before acting or making an offer must open and read the matching governing workflow or topic record bodies after receiving this shortlist.

## Preconditions

Access the PKB strictly through the `services` MCP server's tools (`portal_codemode_execute` calling `codemode.pkb_search(...)`; in agy via `call_mcp_tool` with `ServerName: "services"`, in Claude Code via `mcp__services__portal_codemode_execute`). Always provide a concise 1-line `toolSummary` argument on all `portal_codemode_execute` invocations (e.g. `toolSummary: "Search PKB for ambiguous terms: <queries>"`). If tools fail, halt and report (`halt-on-failure`); never attempt direct filesystem access.

In `portal_codemode_execute` calls, use native `metadata_only` / `max_bytes` parameters and project batch results within JavaScript to `{ id, title, status, parent, body }` (omitting duplicate `content` fields and null frontmatter keys) to prevent harness payload spills. Hydrate never reads full bodies; full untruncated `body` reads are reserved strictly for the primary target artifact under review or edit.

```
$ARGUMENTS
```

## Workflow

1. **Extract ambiguous terms**: Identify 2-3 terms carrying ambiguity (project names, technical terms, shorthand references).
2. **Search with varied phrasing**: Run 2-3 phrasing variants per term using MCP search tools.
   - Run each variant through `codemode.pkb_search`; it indexes subtasks as their own documents, so no separate task-listing call is needed to avoid missing open work.
   - Budget approximately six calls; stop when two consecutive queries return no new results.
3. **Filter to a shortlist**: Retain only hits that directly affect caller planning. Discard generic vocabulary matches.
4. **Emit flat shortlist**: Group by kind (tasks, knowledge, terms), omitting empty kinds:
   ```markdown
   - `<id>` -- <what it is, <=12 words> -- <relevance to ask>
   ```
   If a search yields nothing, state the exact queries and scope: `no prior task (codemode.pkb_search: '...', 0 hits)`.

### Possible Overlap Flag

If an **incomplete task** appears to cover ground shared with the ask, lead with it at the top:

```markdown
**Possible overlap** -- decide before creating anything new:

- `<id>` [<status>] -- <title> -- overlaps on <shared scope or touched files>
```

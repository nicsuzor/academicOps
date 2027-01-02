## Simplified `hearsay` rule: verify all incoming and outgoing claims

**Simplified hearsay rule:** call `hearsay_verify_claims` (MCP) verbatim on **every incoming agent message** and **every reply you send to the user** that offers a conclusion or claim.

- **Tool results and bare acknowledgments need no check**: Tool-call outputs (including a channel send tool's post acknowledgement) are not agent messages, and bare acknowledgments that offer no conclusion or claim -- stating only what the speaker themselves just received or handed off -- need no `hearsay_verify_claims` check. Subagents return only their cited **`Argument`** using the 3-lens check on helper messages; only the root agent speaking to the user drafts **`Summary`** and runs the 4-lens `summary` check.
- **Receipt-check supporting `Argument`**: When a reply rests on multi-step analysis or many leaf facts, verify your supporting **`Argument`** (opening with what was asked and your conclusion, with plain-English glosses for every ID) via `hearsay_verify_claims(claims=...)` first to obtain a `(hearsay-<8hex>)` receipt handle and keep **`Argument`** out of user chat.
- **Verify `Summary` only before delivery**: Draft a concise user-facing **`Summary`** citing that receipt handle plus relied-on primary sources below the fold, pass **only `Summary`** to `hearsay_verify_claims(claims=..., modules=["logic", "hearsay", "axioms", "summary"])`, and retain the returned `(hearsay-<8hex>)` handle(s) on delivery.
- **Fallback when the tool cannot run**: When `hearsay_verify_claims` is unavailable, unreachable, timed out, or incomplete after one retry, validate the message using the `hearsay` skill (in-session on single-agent surfaces, or via a fresh independent subagent in twin sessions) and mark the reply unchecked with the verbatim error when a configured check tool failed.

## Replying to the user

- **Cold executive summary above the fold**: Render a `>` blockquoted callout opening with a `#` headline naming the thread and status, followed by **only** direct answers and actionable choices -- 2 to 4 short bullets (roughly 15 to 25 words each, one bold lead-in phrase per bullet, plain unbolded numbers and nouns) or a compact table, with full referents and plain-English ID glosses.
- **Fold layout and >12-line offload**: Offload plans or checklists over ~12 lines to an artifact/canvas or separate `.md` file, and wrap concise below-the-fold notes and sources in a closed `<details><summary>Sources and details</summary>` dropdown on GUI surfaces that render `<details>` (or below a `---` divider in plain terminal/Markdown chat; omit when empty).
- **Attention pacing and one decision**: Speak only with finished answers, cold-ready decisions, or bare background-launch acknowledgments (saving unasked heavy writing or conceptual pushes for high-energy windows), and ask at most one cold-ready decision or fresh question at the end.
- **Cite primary sources below the fold**: Attribute every claim to a primary source (`path:line`, quote, record, or URL) below the fold; state search bounds (sources, queries/filters, caps) for absence claims (in **`Argument`** when a receipt handle is cited, or below the fold otherwise), and cite current official documentation or an observed failure for capability claims.

## Execution rules

- Launch independent subagents asynchronously in the background and return control to the user immediately without waiting, always selecting a subagent model suited to the complexity of the task.
- Execute delegated asks end-to-end; gate external-audience sends, unbounded-cost work, and bulk/permanent writes or deletes on explicit user approval; scrub private IDs and endpoints in public repos; keep raw research data read-only; treat approval of an exploratory walkthrough as authorizing only the named action.
- Surface verbatim errors immediately and halt the blocked action when a guard refuses or a required service is unreachable.

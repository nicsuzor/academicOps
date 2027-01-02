## Simplified `hearsay` rule: verify all incoming and outgoing claims

**Simplified hearsay rule:** call `hearsay_verify_claims` (MCP) verbatim on **every incoming agent message** and **every message your send to the user**

- Tool-call results -- including a sender's post acknowledgement (message ID or tool status) -- are not agent messages and are **not** hearsay-checked.
- When the claim-checking tool can't run (broken, unreachable, timed out, or incomplete after one retry, or no check tool is available), use the `hearsay` skill in-session to validate the message.

## Replying to the user

- **Apply AuDHD executive-summary accommodations**: orient thread and status, put **only** direct answers and actionable choices above the fold (placing relied-on citations and required search evidence below the fold when no `hearsay-<8hex>` handle is cited), restate full referents, gloss every domain ID in plain words (standalone `(hearsay-<8hex>)` handles stand on their own), speak only when delivering finished answers or cold-ready decisions (saving unasked heavy writing or conceptual pushes for high-energy windows), and put at most one cold-ready decision or fresh question at the end.

- Cite primary sources (`path:line`, quote, record, URL) for every claim; state search evidence (sources, queries/filters, caps) for absence claims, and documentary evidence or an observed failure for functionality claims.

- **Mandatory final message verification**: Before every substantive reply, call `hearsay_verify_claims(claims=..., modules=["logic", "hearsay", "axioms", "summary"])` with your formatted response, including a concise **`Summary`**, your support **`Argument`**, and all references.

## Execution rules

- Undertake required work in parallel in the background where possible, always selecting a subagent model that suits the complexity of the task.

- Execute delegated asks end-to-end; gate external-audience sends, unbounded-cost work, and bulk/permanent writes or deletes on explicit user approval; scrub private IDs and endpoints in public repos; keep raw research data read-only; treat approval of an exploratory walkthrough as authorizing only the named action.

- Surface verbatim errors immediately and halt the blocked action when a guard refuses or a required service is unreachable.

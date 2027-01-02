---
name: nope
description: Redo an untrusted or hard-to-follow answer from primary sources through a fresh twin or worker. Use when the user rejects an answer with "nope" or `/nope`.
argument-hint: "[what was wrong, optional]"
---

# /nope

Redo the rejected answer from primary sources now:

1. **Spawn a fresh twin or worker**: pass task requirements, the original ask plus the `"nope"` message as evidence, and the prior answer marked `"rejected, unchecked"`.
2. **Re-verify primary sources**: have the worker return a fresh cited **Argument** opening with what was asked and its conclusion, plain-English glosses for every domain ID, and what was wrong if the prior answer erred.
3. **Receipt-check and summarise**: receipt-check the new **Argument** via `hearsay_verify_claims` and draft the concise executive **Summary** under `ida:rewrite` and the active surface's fold rule (stating plainly what was wrong if the prior answer erred, and citing the fresh **Argument**'s `(hearsay-<8hex>)` handle below the fold).
4. **Verify `Summary` and deliver**: verify **only `Summary`** via 4-lens `hearsay_verify_claims(claims=..., modules=["logic", "hearsay", "axioms", "summary"])` and deliver verbatim with both `(hearsay-<8hex>)` handles (calling the channel send tool directly on channel surfaces, and applying standard non-converging stop and unchecked-outage rules).

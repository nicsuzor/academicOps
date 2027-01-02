---
name: nope
description: Redo an untrusted or hard-to-follow answer from primary sources through a fresh twin or worker. Use when the user rejects an answer with "nope" or `/nope`.
argument-hint: "[what was wrong, optional]"
---

# /nope

Redo the rejected answer from primary sources now:

1. **Spawn a fresh twin or worker**: pass task requirements, the original ask plus the `"nope"` message as evidence, and the prior answer marked `"rejected, unchecked"`.
2. **Re-verify primary sources**: have the worker return a fresh cited **Argument** opening with what was asked and its conclusion, plain-English glosses for every domain ID, and what was wrong if the prior answer erred.
3. **Verify and deliver**: receipt-check the new **Argument** via `hearsay_verify_claims`, draft **Summary** under `ida:rewrite` (stating plainly what was wrong if the prior answer erred, and citing Step 2's clean `hearsay-<8hex>` handle), and verify **only `Summary`** via 4-lens `hearsay_verify_claims` on console (retaining both Step 2 and Step 3 handles) or `ida-telegram:telegram-ida` on Telegram before replying (applying standard non-converging stop and unchecked-outage rules).

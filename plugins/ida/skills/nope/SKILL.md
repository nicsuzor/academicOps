---
name: nope
description: Redo an untrusted or hard-to-follow answer from primary sources through a fresh twin or worker, receipt-check the new Argument via hearsay_verify_claims, and verify the rewritten Summary before replying. Use when the user says "nope" or `/nope` (excluding a plain no to a yes-or-no question).
argument-hint: "[what was wrong, optional]"
---

# /nope

The user doesn't trust or can't follow your last answer. Redo it from primary sources now (on surfaces without silent async waits, send at most one plain line first).

1. **Delegate to a fresh twin or worker**:
   - Spawn a fresh worker thread or subagent (in Serious sessions, a fresh `ida:ida` twin, waiting silently).
   - Pass task requirements, the original ask plus anything after `"nope"` as evidence, and the prior answer marked `"rejected, unchecked"`.
   - Direct the worker to re-verify primary sources and return a full cited **Argument** opening with what was asked and its conclusion, plain-English glosses for every domain ID, and what was wrong if the prior answer erred.

2. **Receipt-check `Argument` and draft `Summary`**:
   - Run `hearsay_verify_claims(claims=...)` (MCP) verbatim on **Argument** (retrying once on `[Check-Incomplete-*]`): **accept** (keeping Step 2's clean `hearsay-<8hex>` handle), **fix an obvious uncontroversial error and re-check**, or **reject** back naming the defect (stopping to report the verbatim defect if rounds fail to converge).
   - Load `ida:rewrite` fresh and write **Summary** from the checked **Argument** (stating what was wrong if the prior answer erred), citing relied-on primary sources plus Step 2's clean `hearsay-<8hex>` handle below the fold (or inline under a length limit).

3. **Verify `Summary` before delivery**:
   - **Console (non-Telegram)**: Pass **only your drafted `Summary`** (citing Step 2's handle; no ask wrapper or unfolded **Argument**) to `hearsay_verify_claims(claims=..., modules=["logic", "hearsay", "axioms", "summary"])`, retrying once on `[Check-Incomplete-*]`.
     - If Step 2's short-TTL handle expired, re-run Step 2 once, update the handle, and re-run Step 3.
     - Deliver only the passed **Summary** verbatim retaining Step 2's handle and adding Step 3's `(hearsay-<8hex>)` handle alongside it below the fold (or inline under a length limit), with no subsequent tool call.
   - **Telegram**: Pass exact Telegram tool arguments (**Summary** only, carrying Step 2's handle), the user's ask, and the checked **Argument** (+ handle) to `ida-telegram:telegram-ida` to check and post (do not hearsay-check its send acknowledgement).
   - **Rejections and outages**: On rejection, reload `ida:rewrite` fresh, revise against **Argument** (keeping Step 2's handle), and resubmit; stop and report exact unresolved defects verbatim (no clean handle; via `telegram-ida` on Telegram) if rounds fail to converge.
     - If Step 2 or Step 3 cannot run, verify ask coverage, sources, conciseness, and fairness by reading and deliver marked unchecked with the verbatim error (or no-tool notice) and no clean handle.

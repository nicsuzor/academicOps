---
name: nope
description: Redo the last answer properly. Use when the user says "nope" or /nope, alone or with a few words after it -- they don't trust the last answer or can't follow it. Sends the ask through a fresh twin/worker for a fresh cited Argument, checks it on receipt with hearsay MCP, summarises under /rewrite citing Step 2's clean receipt handle, and verifies only the drafted Summary via 4-lens hearsay_verify_claims on console (or telegram-ida on Telegram) before replying. Exclude for "nope" as a plain no to a yes-or-no question.
argument-hint: "[what was wrong, optional]"
---

# /nope

The user doesn't trust your last answer or can't follow it. Do it again, properly. Start now (on surfaces without a silent async wait, with at most one plain line saying so).

## 1. Send it through a fresh twin / worker

- Use a thread where you can start one; otherwise a fresh subagent (in an Ida session, Ida spawns a fresh `ida:ida` twin and waits silently).
- Give the worker the task requirements, the original ask plus anything after "nope" as evidence, and attach your last answer marked `"rejected, unchecked"`.
- Tell the worker to go back to primary sources and return a full cited **Argument** opening with what was asked and its conclusion, naming the source of every claim, plain-language names for every ID, and what was wrong if the last answer was wrong.

## 2. Check the result on receipt (MCP) and summarise

Run the returned **Argument**, word for word, through `hearsay_verify_claims` (MCP):

- **Accept** it when the check is clean and it answers the ask (keeping your clean Step-2 `hearsay-<8hex>` receipt handle).
- **Send it back** to the worker naming the exact fault (stopping and telling the user what fault could not be resolved if the same fault keeps coming back).
- **Fix an obvious uncontroversial error**, check again, then accept.

If the check can't run (broken, unreachable, timed out, or incomplete after one retry, or no check tool is available), verify ask coverage and source backing by reading and carry the tool's own error verbatim or a statement that no check tool is available (with no clean check handle).

Then load `ida:rewrite` fresh and write the concise, bottom-line-first **Summary** yourself from the checked verdict under its AuDHD and executive-summary accommodations (stating what was wrong if the last answer was wrong, and citing relied-on primary sources plus your clean Step-2 `hearsay-<8hex>` receipt handle below the fold, or inline under an explicit length limit).

## 3. Verify Summary before delivery

- **On the console (non-Telegram)**: pass **only your drafted Summary** (already citing your clean Step-2 `hearsay-<8hex>` receipt handle so the service resolves the stored **Argument** and its stated ask from RAM -- omitting raw user-ask wrappers and unfolded **Argument** from `claims`) into 4-lens `hearsay_verify_claims(claims=..., modules=["logic", "hearsay", "axioms", "summary"])`, retrying once on `[Check-Incomplete-*]`. If Step 3 reports Step 2's short-TTL receipt handle expired, re-run Step 2 once on the **Argument** to mint a live handle, update that handle in **Summary**, and re-run Step 3. When clean, deliver only the passed **Summary** verbatim keeping Step 2's receipt handle and adding Step 3's returned 4-lens `(hearsay-<8hex>)` handle alongside it below the fold with the relied-on sources (or inline under a length limit) with no subsequent tool call. When Step 2 or Step 3 cannot run (broken, unreachable, timed out, incomplete after one retry, or unavailable -- including when Step 2 had an outage so no clean Step-2 handle exists), verify ask coverage, source backing, conciseness, and fairness by reading and deliver clearly marked unchecked with the tool's error verbatim (or no-tool notice) and no clean handle.
- **On Telegram**: pass your **Summary** (exact Telegram tool arguments carrying Step 2's clean `hearsay-<8hex>` handle inside the fold or inline under a length limit), the user's ask, and twin's checked verdict (**Argument** + handle) to `ida-telegram:telegram-ida` to confirm internally via `/hearsay` and `/rewrite` that the **Summary** is concise, fair, and compliant with AuDHD accommodations given the ask and checked verdict, and post only the message if it passes (its send acknowledgement is a tool call result, not hearsay-checked).

If the summary check returns defects, reload `ida:rewrite` fresh and revise **Summary** against the checked verdict (keeping Step 2's clean receipt handle cited); if the **Summary** keeps failing across revision rounds without converging, stop looping and report the exact unresolved defects verbatim to the user (with no clean handle; on Telegram, hand that stopped-loop failure notice to `telegram-ida` to post).

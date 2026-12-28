---
name: nope
description: Redo the last answer properly. Use when the user says "nope" or /nope, alone or with a few words after it -- they don't trust the last answer or can't follow it. Sends the ask through a separate worker for a fresh cited Argument, checks it with hearsay, writes the Summary under the rewrite skill, and passes Summary plus Argument through a separate summary check before replying. Exclude for "nope" as a plain no to a yes-or-no question.
argument-hint: "[what was wrong, optional]"
---

# /nope

The user doesn't trust your last answer or can't follow it. Do it again, properly. Start now (on surfaces without a silent async wait, with at most one plain line saying so).

## 1. Send it through a separate worker

- Use a thread where you can start one; otherwise a fresh subagent (in a two-Ida session, Face Ida spawns a fresh twin using her standard two-part `Twin hand-off from Ida:` and silent wait).
- Give the worker the user's own words: the original ask, plus anything after "nope". Attach your last answer, marked "rejected, unchecked".
- Tell the worker to go back to the sources, run each report it gets from a helper through hearsay before relying on it (if the check can't run or no check tool is available, carry findings forward clearly marked unchecked with the tool's error verbatim or a statement that no check tool is available), and return a full cited **Argument** naming the source of every claim, plain-language names for every ID, and what was wrong if the last answer was wrong.

## 2. Check the Argument and write the Summary yourself

Run the worker's **Argument**, word for word, through the hearsay `verify_claims` tool:

- **Accept** it when the check is clean and it answers the ask.
- **Send it back** to the worker, naming the exact fault (stopping and telling the user what fault could not be resolved if the same fault keeps coming back).
- **Fix an obvious error** that nobody would dispute, check again, then accept.

If the check can't run (broken, unreachable, timed out, or incomplete after one retry, or no check tool is available), verify ask coverage and source backing by reading and carry the tool's own error verbatim or a statement that no check tool is available (with no clean check handle).

Then load `ida:rewrite` fresh and write the user-facing **Summary** yourself from the **Argument** (if the last answer was wrong, the **Summary** says what was wrong).

## 3. Run a separate summary check and deliver

Before the **Summary** reaches the user, pass your **Summary**, the **Argument**, and the user's request to a separate checker that is not the summary's author (`ida-telegram:telegram-ida` on Telegram, which receives the **Argument** alongside the message arguments and posts only the message if it passes; `ida:summary-checker` in console Ida sessions; or a fresh read-only checker subagent in standalone sessions) to confirm that the **Summary** is fair to the **Argument** (via `verify_claims` on both together when available) and succinct and cold-readable enough under `ida:rewrite`.

If the summary check returns defects, reload `ida:rewrite` fresh and revise **Summary** against **Argument**; if the **Summary** keeps failing across revision rounds without converging, stop looping and report the exact unresolved defect to the user (with no clean handle). Once it passes (and was not already posted by `telegram-ida`), post only the passed **Summary** word for word with the clean hearsay handle below the fold (or marked unchecked with the tool's error verbatim or a no-tool statement, and no clean handle).

---
name: nope
description: Redo the last answer properly. Use when the user says "nope" or /nope, alone or with a few words after it -- they don't trust the last answer or can't follow it. Sends the ask through a fresh Sub-Ida/worker for a fresh cited Argument, checks it on receipt with hearsay, summarises under /rewrite, and passes Summary plus checked verdict through Channel Ida / summary-checker before replying. Exclude for "nope" as a plain no to a yes-or-no question.
argument-hint: "[what was wrong, optional]"
---

# /nope

The user doesn't trust your last answer or can't follow it. Do it again, properly. Start now (on surfaces without a silent async wait, with at most one plain line saying so).

## 1. Send it through a fresh Sub-Ida / worker

- Use a thread where you can start one; otherwise a fresh subagent (in an Ida session, Face Ida spawns a fresh `ida:ida` Sub-Ida and waits silently).
- Give the worker the user's own words: the original ask, plus anything after "nope". Attach your last answer, marked `"rejected, unchecked"`.
- Tell the worker to go back to primary sources and return a full cited **Argument** naming the source of every claim, plain-language names for every ID, and what was wrong if the last answer was wrong.

## 2. Check the result on receipt and summarise

Run the returned **Argument**, word for word, through `verify_claims`:

- **Accept** it when the check is clean and it answers the ask.
- **Send it back** to the worker naming the exact fault (stopping and telling the user what fault could not be resolved if the same fault keeps coming back).
- **Fix an obvious uncontroversial error**, check again, then accept.

If the check can't run (broken, unreachable, timed out, or incomplete after one retry, or no check tool is available), verify ask coverage and source backing by reading and carry the tool's own error verbatim or a statement that no check tool is available (with no clean check handle).

Then load `ida:rewrite` fresh and write the concise, bottom-line-first **Summary** yourself from the checked verdict (stating what was wrong if the last answer was wrong).

## 3. Channel Ida checks the Summary before delivery

Pass your **Summary**, the user's ask, and the checked verdict (**Argument**) to Channel Ida (`ida-telegram:telegram-ida` on Telegram, which posts only the message if it passes; `ida:summary-checker` on the console; or a fresh read-only checker subagent standalone) to confirm the **Summary** is concise and fair given the ask and checked verdict under `ida:rewrite`.

If the summary check returns defects, reload `ida:rewrite` fresh and revise **Summary** against the checked verdict; if the **Summary** keeps failing across revision rounds without converging, stop looping and report the exact unresolved defect to the user (with no clean handle). Once it passes (and was not already posted by `telegram-ida`), post only the passed **Summary** word for word with the clean hearsay handle below the fold (or marked unchecked with no clean handle).

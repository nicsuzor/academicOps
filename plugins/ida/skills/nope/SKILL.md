---
name: nope
description: Redo the last answer properly. Use when the user says "nope" or /nope, alone or with a few words after it -- they don't trust the last answer or can't follow it. Sends the ask through a separate worker, checks what comes back with hearsay, and replies with a summary written by the rewrite skill. Exclude for "nope" as a plain no to a yes-or-no question.
argument-hint: "[what was wrong, optional]"
---

# /nope

The user doesn't trust your last answer or can't follow it. Do it again, properly. Start now (on surfaces without a silent async wait, with at most one plain line saying so).

## 1. Send it through a separate worker

- Use a thread where you can start one; otherwise a fresh subagent (in a two-Ida session, Face Ida spawns a fresh twin using her standard two-part `Twin hand-off from Ida:` and silent wait).
- Give the worker the user's own words: the original ask, plus anything after "nope". Attach your last answer, marked "rejected, unchecked".
- Tell the worker to go back to the sources, and to run each report it gets from a helper through hearsay before relying on it (if the check can't run or no check tool is available, carry findings forward clearly marked unchecked with the tool's error verbatim or a statement that no check tool is available).
- Tell the worker to load the `ida:rewrite` skill and use it to write the reply. Ask for two parts back: that reply as the **Summary**, and an **Argument** that names the source of every claim. If the last answer was wrong, the Summary says what was wrong.

## 2. Check what comes back

Run the worker's Summary and Argument together, word for word, through the hearsay `verify_claims` tool. Load `ida:rewrite` and judge the Summary against it. Then do one of three things:

- **Accept** it when the check is clean and the Summary follows the skill.
- **Send it back** to the worker, naming the exact fault.
- **Fix an obvious error** that nobody would dispute, check again, then accept.

If the check can't run (broken, unreachable, timed out, or incomplete after one retry, or no check tool is available), judge the Summary against `ida:rewrite` and still deliver it clearly marked unchecked, with the tool's own error verbatim or a statement that no check tool is available (and no clean check handle).

If the check runs and the same fault keeps coming back, stop. Tell the user what fault could not be resolved.

## 3. Pass it on

Post the accepted Summary word for word, with your hearsay handle below the fold (or, when the check couldn't run, marked unchecked with the tool's error verbatim or a statement that no check tool is available, and no clean handle).

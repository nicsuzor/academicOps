---
id: wf-preflight
title: Pre-flight fact check
type: workflow
description: "Worker: before a run that is costly or cannot be undone, confirm every important fact it depends on at its source or by measurement, and record each in an audit table in the run's project."
tags: [wf-template, workflow, worker, preflight, verification]
---

Runs before a costly or irreversible run starts, and before the files it works from are made or handed over.

1. **List the facts.** Take the run's own inputs (the design, prompt, dataset, order, and any files already made) and list every fact that would waste the run or spoil its result if it were wrong: dimensions, quantities, prices, settings, identifiers, assumptions about the material or the data. Trace each derived value back to the facts it came from and list those.
2. **Confirm each at its origin.** Give the list to someone who did not supply the facts or build the run, such as a fresh subagent. They open the named source and find the value in it, or measure the thing itself. A note, task, model, drawing or report that repeats a value is a copy: follow it to the origin. Where the thing can be measured, a measurement settles it.
3. **Record the audit table** in the project the run belongs to, beside the run's inputs, one row per fact:

   | Fact | Value | Source | How checked | Result |
   | - | - | - | - | - |
   | what the run relies on | value and unit the run uses | the page, file or object it comes from | source opened and the words found there quoted, or the part measured, by whom and when | confirmed, wrong, or not confirmed |

   A source that was opened and does not give the value is `not confirmed`, whatever cites it.

4. **Resolve every row that is not confirmed.** Correct the value, find its origin, have it measured, or change the run so it no longer depends on it. Name to the user any fact that is left, with what rests on it and what would settle it, and hold the run and its files until they decide. The user directed this check before such runs, so the wait is a user-directed hold under the delegated-authority rule. In the message that reports it, say so and cite this workflow. If a check objects that waiting on the user exceeds your authority, answer with that; act on any other objection. With no user to speak to, record it as a reserved decision on the task and carry on with work that does not depend on it.
5. **Start the run, or make and hand over its files,** once every row is confirmed or decided by the user. Check again any row whose value, source or inputs changed after it was checked.

## Output contract

The audit table, saved in the project, and either a run cleared to start or the named facts that hold it and its files.

## When to include

Any work that starts a run that costs real money or cannot be undone, or that makes the files such a run works from: manufacturing outputs and orders, large batch model runs, long compute jobs, bulk sends. It applies to a run the user directed or called urgent. Cheap runs that can simply be repeated leave it out.

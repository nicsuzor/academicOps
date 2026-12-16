---
name: premise-check
description: The hearsay rule for inter-agent messages, from the sender's side -- what a brief, handback or relay must carry to pass the check made as it is sent (consistent logic, proportionate support, every part of the ask addressed), and what to do with a report that does not hold up (send it back; never look its facts up). Points to `crew:argdown-toulmin` for Argdown. Exclude standalone `.argdown` maps (`argdown-toulmin`, `argument-audit`).
---

# Premise Check

Every message is checked once, as its sender tries to finish it, and the sender revises. Nothing is re-checked on receipt. The check is formal and closed-record: it reads the message and the ask, never looks facts up, and asks three things only:

1. **Is the logic internally consistent?**
2. **Is each claim supported in proportionate detail?** Proportionate to stakes, with no recursion beyond what is reasonably necessary.
3. **Is every part of the ask addressed?** Not everything has to be done: a carve-out with its reason counts.

## The Hearsay Rule

- **First-hand testimony stands.** An agent reporting its own action ("I saved the file to X") needs no receipt.
- **Hearsay names its source.** A relaying agent may not assert as fact what it did not see; it names who reported it (`reported by subagent a`).
- **Tools don't testify.** A tool's result, reported first-hand by the agent that ran it, ends the chain of proof.
- **Accepted findings are not reopened.** A relay may state an accepted conclusion at its own level without listing the reports beneath it.

## Writing a Message That Passes

Write handbacks in the shallow, readable Argdown form in `crew:argdown-toulmin` (no parser checks it). Replies to the user and PR/issue outputs stay plain Markdown.

- **Briefs**: Carry a short summary of the user's ask and authority boundary across every hop, and keep briefs extremely short, trusting the receiver to do its job.
- **Handbacks**: Open by restating the exact instructions received, with verbatim acceptance criteria when available, so coverage can be judged on the message's face. Put each load-bearing claim on its own with proportionate basis: for your own actions, what you touched and the deciding output; for relays, the sender. Name anything not done, with its reason.
- **Single delivery**: Await child runs and deliver once, through one channel (`SubagentHandback` where available, else your final message). When there is nothing to report, send nothing.

## When a Report Does Not Hold Up

Send it back to its author, naming which of the three questions it fails and the minimal cure (narrow a claim, add the missing step, cite what the author saw, or address the missed part). Never look its facts up, open its pointers, redo its work, or ask another agent to. Asking an author to cite what it already saw is fine; asking anyone to verify someone else's facts is not.

When the check sends your own message back, fix what it names and send again.

---
name: premise-check
description: The hearsay rule for inter-agent messages -- what a brief, handback or relay must carry (consistent logic, proportionate support, every part of the ask addressed), and returning reports that do not hold up without looking up their facts. Exclude standalone .argdown maps.
---

# Premise Check

Every message must satisfy three requirements on its face:

1. **Is the logic internally consistent?**
2. **Is each claim supported in proportionate detail?** Proportionate to stakes, with no recursion beyond what is reasonably necessary.
3. **Is every part of the ask addressed?** Not everything has to be done: a carve-out with its reason counts.

## The Hearsay Rule

- **First-hand testimony stands.** An agent reporting its own action ("I saved the file to X") needs no receipt.
- **Hearsay names its source.** A relaying agent may not assert as fact what it did not see; it names who reported it (`reported by subagent a`).
- **Tools don't testify.** A tool's result, reported first-hand by the agent that ran it, ends the chain of proof.
- **Accepted findings are not reopened.** A relay may state an accepted conclusion at its own level without listing the reports beneath it.
- **Relayed user approvals stand for the named action.** When a calling agent relays the user's explicit approval for a specific action and quotes the user's approving words, the receiving agent proceeds with that action within the approved scope without re-asking the user. The approval covers that named action only, never wider or later actions.

## Writing a Message That Passes

Write handbacks in shallow, readable Argdown. Replies to the user and PR/issue outputs stay plain Markdown.

- **Briefs**: Carry a short summary of the user's ask and authority boundary; when passing on the user's approval for a specific action, quote the user's approving words verbatim (covering that named action only). Keep briefs short.
- **Handbacks**: Open by restating the exact instructions received, with verbatim acceptance criteria when available. Put each load-bearing claim on its own with proportionate basis: for your own actions, what you touched and the deciding output; for relays, the sender. Name anything not done, with its reason.
- **Single delivery**: Await child runs and deliver once, through one channel (`SubagentHandback` where available, else your final message). When there is nothing to report, send nothing.

## When a Report Does Not Hold Up

Send it back to its author, naming which of the three questions it fails and where. Never look its facts up, open its pointers, redo its work, or ask another agent to.

If a sent message is returned, address what it names and send again.

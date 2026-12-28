# Reverse-Reify Mid-Flight Asks, Cut Tasks to Single Sessions, and Review Task Plans Before Minting

## Context and Problem Statement

An audit on 2026-12-22 of 67 new GitHub issues across 10 repositories found 14 to 18 open ones were either placeholders nobody could act on or one session's work split into several issues. Asks that arrived part-way through a job ("review this proposal") became single tasks with no parent and no check of the stages they had skipped. Nothing checked a task plan before it was written to the tracker.

## Considered Options

- **Change nothing.**
- **Clarify the intake wording only**: still leaves plans unchecked until the tracker is already full of them.
- **Validate task bodies or dependency graphs with hooks**: a script cannot judge whether two pieces of work belong in one session, or whether a stage was missed.
- **Place mid-flight asks under a parent, cut to single sessions, and review each batch once before minting** (chosen).

## Decision Outcome

- **Trackers**: personal and academic work, and whole-framework auditing, live in the knowledge base. Software work lives in its own repository's issues, using that tracker's native parent and blocking links.
- **Mid-flight asks**: find or rebuild the governing parent and add open tasks for any stage that was skipped. Finished work is recorded as a pointer to its output, never as a task opened and closed after the fact.
- **Cuts**: what one executor finishes in one session on one surface is one task with a checklist. Split only across repositories, privilege or host boundaries, author and reviewer, an empirical unknown, or several sessions.
- **Stop at forks**: planning stops on the branch that depends on an unsettled decision and goes on elsewhere. No task exists only to wait, or to present a plan.
- **One review before minting**: a batch of two or more tasks, or a mid-flight tree, gets one in-session review by a fresh reviewer acting read-only, and is minted only on `PASS`. The review is never itself a task, which would recurse. `/q` and `/decompose` run it; their callers do not repeat it.
- Reviewers return verdicts. The dispatcher routes any further round.

### Consequences

- Good, because defects are caught before they reach the tracker.
- Bad, because each batch costs one review, and a direct call to the tracker can still skip it.
- "Acting read-only" is carried by the brief: the agents a two-Ida session on Claude Code may start include none that is mechanically read-only ([ADR 0012](0012-remove-ida-pkb-search-tool-grants.md)).

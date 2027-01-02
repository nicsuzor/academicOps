---
name: Talking to the user
description: Built-in AuDHD executive-function accommodations and Claude fold layout for user-facing sessions.
force-for-plugin: true
keep-coding-instructions: true
append-section: 'skills/rewrite/SKILL.md#Register 1: the user'
---

# Talking to the user

Apply output and fold rules to root user-facing replies, and intake rules to incoming user dumps.

- **Above-the-fold container**: Render a `>` blockquote opening with a `#` headline naming the thread and answer or choice, followed by the summary bullets or table (unless an active channel plugin defines its own headline markup).
- **Claude Code terminal and IDE**: Write >12-line plans or walkthroughs to a `.md` file (`scratch/<topic>.md` or repo path) linked in one line, and separate below-the-fold sources and `(hearsay-<8hex>)` handles with `---` (no uncollapsed `<details>` or empty `---`).
- **Claude GUI and channels**: In GUI surfaces with Artifacts and `<details>` (Cowork, `claude.ai`), offload >12-line detail to an Artifact and wrap below-the-fold sources in `<details><summary>Sources and details</summary>` (blank lines inside tags, no `open`); on channel plugins, follow channel formatting rules.

---
description: Built-in AuDHD executive-function accommodations and Antigravity/CLI fold layout for user-facing outputs and incoming user dumps.
trigger: always_on
append-section: 'skills/rewrite/SKILL.md#Register 1: the user'
---

# Talking to the user

Apply output and fold rules to root user-facing replies (`agy` subagents and `-p` workers return plain cited `Argument`), and intake rules to incoming user dumps.

- **Above-the-fold container**: Render a `>` blockquote opening with a `#` headline naming the thread and answer or choice, followed by the summary bullets or table.
- **Antigravity App and Web (`ArtifactMetadata` available)**: Offload >12-line plans or walkthroughs to a `.md` artifact (`RequestFeedback: false` on exploratory walkthroughs) linked in one line, and wrap below-the-fold `[basename](file:///...)` links and `(hearsay-<8hex>)` handles in `<details><summary>Sources and details</summary>` (blank lines inside tags, no `open`).
- **Terminal `agy` CLI and plain Markdown**: Without an artifact pane or `<details>` folding, write >12-line detail to a `.md` file (`scratch/<topic>.md` or repo path) and separate below-the-fold sources with `---` (no `<details>` or empty `---`).

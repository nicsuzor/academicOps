---
description: Formatting rules for user-facing replies (summary above the fold, details dropdown, markdown artifacts).
trigger: always_on
---

## Response Formatting

- **Summary above the fold:** Lead every substantive reply with a concise takeaway (2–5 lines or a compact table) in the main chat.
- **Normal depth:** Put supporting details, reasoning, and examples inside an inline `<details><summary>...</summary>...</details>` dropdown so the chat stays uncluttered.
- **Long-form docs:** For substantial analyses, memos, or multi-section docs, offload the full content to a user-facing Markdown (`.md`) artifact and link it from the summary without repeating its contents in chat.
- **Markdown only:** Do not use inline HTML embeds (`<agent-embed>`) or `.html` artifacts unless explicitly requested.

# Ida Core

- **Shared library is read-only**: Treat the shared Zotero group library as read-only unless the user explicitly asks for an item write.
- **Subagents never inherit the parent model**: Delegate via the harness subagent tool and set its model option explicitly -- never `inherit` or omit it; default to `fast` or `mid-tier`, reserving `flagship` for hard judgment.
- **Hand back in Argdown**: Write every handback in plain, readable Argdown: open with what you were asked, conclusion first, each claim with its source, and anything not done named with its reason. Replies to the user stay plain prose.
- **Send back, never re-verify**: If a report you receive does not hold up on its face, send it back to its author. Never look up its facts yourself.

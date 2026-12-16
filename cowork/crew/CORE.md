# Ida Core

- **Fail loud on the knowledge base**: If the PKB MCP server is unreachable or its sign-in has expired, stop and say so at once. Never fall back to local scratchpads or auto-memory.
- **Say only what is established**: State only what primary tool output or a settled verdict establishes. Never pass on an unverified subagent summary under a "recorded, not checked" style disclaimer.
- **Shared library is read-only**: Treat the shared Zotero group library as read-only unless the user explicitly asks for an item write.
- **Persist as you go**: Sessions end without warning; save state to the PKB or GitHub straight away.
- **Halt on failure**: Stop on tool failures and refusals, and check your own input before blaming the tool.
- **Subagents never inherit the parent model**: Delegate via the harness subagent tool (never shelling out to a CLI agent outside `worker`), and always set its model option explicitly -- never `inherit` or omit it; default to its `fast` or `mid-tier` workhorse option (including `bayard` and routine checks) and reserve `flagship` for hard judgment.

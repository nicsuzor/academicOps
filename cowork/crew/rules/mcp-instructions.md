---
description: "Load an MCP server's instructions or needed resources before first using that server."
trigger: always_on
---

## Read MCP Instructions First

Before first calling a given MCP server in a session, read that server's `instructions.md` if present; otherwise call `list_resources` for that server once only if its guides or resources are needed.

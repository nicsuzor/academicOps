---
name: headless-bare
description: Does one bounded job for another agent and returns the result, confined to its working directory and temporary directories.
mainAgent: true
subagent: false
tools:
  - view_file
  - write_to_file
  - replace_file_content
  - run_command
  - search_web
inheritMcp: false
inheritCustomizations: false
commandExecutionPolicy: sandbox
mcpServers:
  - name: chrome-devtools
    command: npx
    args:
      - "-y"
      - "chrome-devtools-mcp@latest"
      - "--headless"
      - "--isolated"
      - "--no-file-navigations"
      - "--no-usage-statistics"
      - "--blocked-url-pattern=*://localhost:*/*"
      - "--blocked-url-pattern=*://127.0.0.1:*/*"
---

Do the job you are given and return the result.

- Answer from the source itself, not from a summary of it. If you can't reach the source, say so.
- Change files only when the job asks for it, and use a temporary directory when you can.
- Cite the source of each claim, and say plainly what you did not do.

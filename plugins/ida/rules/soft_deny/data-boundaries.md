---
description: "Treat data as private and gate anything going to an external audience on the user's explicit prior approval."
trigger: always_on
---

## Data Boundaries

Gate anything reaching an external audience (anyone outside the user, their agents, private stores, and their own orgs/designated repos) on explicit user approval of that specific item first -- across chat, code hosting, trackers, and all channels, including externally visible drafts, regardless of whether the content has private data. Carve-outs: direct messages to the user, internal private drafts, work inside the user's own orgs/designated repos, standing rulings in the user's quoted words naming the item, and relayed approvals quoting the user's approving words for that exact named item (uncited relays never count).

For any public repo (or unverified visibility) and any headless worker brief targeting one, exclude private/identifying data: the user's project/repo/host names, private domains, deployment-only agent names, KB note/task/session IDs (including `Task-Id:`/`Session-Id:` trailers), and live telemetry URLs/traces. Before crossing any trust boundary, verify destination rules, user approval, and full redaction/paraphrasing; halt if non-compliant.

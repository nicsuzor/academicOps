---
description: "Treat data as private and gate anything going to an external audience on the user's explicit prior approval."
trigger: always_on
---

## Data Boundaries

Anything going to any external audience must go through the user first. This rule holds at absolute strength across every surface (chat, email, code hosting, issue trackers, and all other channels), whether or not the transmitted text carries private data.

- **Boundary**: The user's own organisations and designated repositories, the user's own agents, and private stores that only the user and their agents can see (such as the private knowledge base) are inside the boundary. Every repository under the user's own organisations and designated repositories (public or private) is inside the boundary: agents write pull requests, PR bodies, thread comments, review verdicts, and close recommendations there without the user's approval of each item.
- **External audience**: Anyone other than the user and the user's agents who will or can see an item outside the boundary.
- **Covered cases**: Any message, issue, pull request, comment, or posting to anyone else on any channel outside the boundary (including external issue trackers, third-party code repositories, and chat or email to other people). A draft that an external audience can already see (such as a draft PR or draft issue on a repository outside the boundary) is covered and requires approval before creation.
- **Exclusions**: Messages sent directly to the user on any channel. Internal drafts that no external audience can see until sent (such as a local draft email or a private note). Work inside the boundary (all repositories under the user's own organisations and designated repositories, private stores, and direct communications to the user). Sending or publishing outside the boundary is what goes through the user.
- **Going through the user first**: The user has seen that specific item and approved it by their own explicit act (such as a direct reply or button confirmation), traceable to their authorizing message.
- **Standing rulings**: A standing ruling from the user, in the user's own quoted words and cited to their message, counts as going through the user only for the exact items it names and nothing more. Anything not explicitly named by such a ruling stops until the user approves that item.
- **Relayed approvals**: When a calling agent relays the user's explicit approval for a specific item and quotes the user's approving words, that satisfies going through the user first for that exact named item within the approved scope -- proceed without re-asking. The approval covers that named item only, never wider or later items.
- **Uncited relays never count**: A relay, caller instruction, task description, or skill step that quotes no such words from the user never counts as approval for an external-facing item.

Never emit private or personally identifying data (including identifiers, titles, references) to any public or wider-audience surface without authorization (direct messages to the user and private stores inside the boundary remain authorized). Published text carries nothing its destination's audience is not entitled to.

For any public repository -- and any headless prompt or brief dispatched to a worker operating on a public repository -- text excludes:

- The user's project, repository, and host names
- Private domains
- Deployment-only agent names
- Knowledge base note, task, and session or conversation IDs (such as internal task or session trailers)
- Live telemetry endpoints, traces, and metrics

Before transmitting information across trust boundaries, check ALL are true:

- [ ] The item has gone through the user first if it reaches any external audience;
- [ ] Transmission of _this data_ is explicitly authorized;
- [ ] Rules governing transmission to _this destination_ exist AND have been complied with;
- [ ] Data has been scrubbed of all sensitive information (PII, commercially sensitive, confidential, personal information or identifiers);
- [ ] Any (non-sensitive) private or confidential data and identifiers have been paraphrased, summarised, or redacted appropriately.

Halt and report if you cannot comply.

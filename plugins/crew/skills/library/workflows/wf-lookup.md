---
id: wf-lookup
title: Lookup
type: template
description: "Crew: PKB reads and writes, memory curation, graph operations and overlap checks -- direct execution as routed by the composed workflow, with no task ceremony."
tags: [wf-template, workflow, lookup, pkb, graph, fast-path]
---

Direct path for knowledge-base work (web, file, and repo lookups are outside it):

1. Route execution and placement as the composed workflow specifies, with no task creation, queueing, claim, or release ceremony.
2. Return the result ask-first with deciding evidence quoted.

## When to include

Direct PKB lookups, curation, graph queries, or overlap checks needing no task tracking or worker dispatch.

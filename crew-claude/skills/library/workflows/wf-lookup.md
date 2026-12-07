---
id: wf-lookup
title: Lookup
type: template
description: "Crew: PKB reads and writes, memory curation, graph operations and overlap checks -- direct execution as routed by the composed workflow, with no task ceremony."
tags: [wf-template, workflow, lookup, pkb, graph, fast-path]
---

## What this step does

The direct path for knowledge-base work. Web, file and repository lookups are outside it.

## Requirements

1. Route execution and output placement as the composed workflow specifies.
2. Create, queue or reify no task.
3. Skip task claim and release ceremony.
4. Hand back the result with the ask first and the deciding evidence quoted, placed where the composed workflow specifies.

## When to include

Direct PKB lookups, memory curation, graph queries, or overlap checks that need no task tracking or worker dispatch.

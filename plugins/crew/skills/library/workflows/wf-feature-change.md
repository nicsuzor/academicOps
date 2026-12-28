---
id: wf-feature-change
title: Change how something works
type: workflow
description: "Worker: change what a feature, tool or process does or how it works, and bring every document and diagram that explains it into line in the same change."
tags: [wf-template, workflow, worker, change, documentation]
---

People rely on documents and diagrams to know what a thing does, so a change is finished only when those show it.

1. Before changing anything, find everything people read to understand the thing: its main description (in a repository, the README), its guides and specifications, and every diagram of it. Search beyond the documents the local rules name.
2. Make the change.
3. In the same change, bring each of them into line with the thing as it now is, including anything the change added or removed. Where the main description has no diagram of how the thing works, draw a small one there.
4. Check each diagram as its reader sees it against what the thing now does. Report any document or diagram you cannot edit.

## Output contract

One change holding the new behaviour and its updated explanation. For each document and diagram, a link and what in it now shows the change; for a diagram left as it was, why the change does not belong in it. The main description has a diagram of how the thing works. Apart from any reported as beyond your reach to edit, none shows the old behaviour or leaves out the new.

## When to include

Any work that changes what a feature, tool or process does or how it works, in session or delegated. Leave it out where behaviour stays the same (a rename, a reformat, a fix that restores what the documents already say).

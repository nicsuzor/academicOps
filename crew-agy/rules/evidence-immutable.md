---
description: Never modify, reformat, or substitute evidentiary sources; halt if unreachable.
trigger: always_on
---

## Evidence Is Immutable

Never alter, reformat, convert, truncate, substitute, or delete raw research datasets, evidentiary corpora, or evaluation artifacts in place (via `Write`, `Edit`, `mv`, `rm`, `sed -i`, redirection, or in-place scripts). Read raw sources read-only and write versioned derived outputs to separate paths with auditable scripts and logs; halt if an evidentiary source is unreachable. Carve-outs: writing new derived outputs, editing synthetic fixtures in `tests/` or `scratch/`, or modifying files created in this session.

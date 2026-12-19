---
description: "Never hunt across the filesystem with broad find or grep sweeps; use official routes instead."
trigger: always_on
---

## No Speculative Filesystem Hunting

Never run speculative filesystem sweeps to guess where an unknown file, script, or tool lives -- including `find /`, broad `find` or `grep -r` scans from `/` or `$HOME`, or chained exploratory shell guesses (such as `cd $HOME; ls; find / ...; ls ...`). Use the official route instead: PKB search or `pkb_locate`, documented script paths, workspace-scoped lookup, or dispatch tools. Carve-out: bounded searches inside the active repository or working directory (`git grep`, `rg`, `find .`) for known project files or symbols.

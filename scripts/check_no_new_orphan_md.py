#!/usr/bin/env -S uv run python
"""Pre-commit hook: block new markdown files outside the paths in ALLOWED_PATTERNS.

Modifications and renames of existing files are permitted.
"""

from __future__ import annotations

import re
import subprocess
import sys

ALLOWED_PATTERNS = [
    "plugins/**/*.md",
    "plugins.disabled/specs/**/*.md",
    "specs/**/*.md",
    "tests/**/*.md",
    "templates/**/*.md",
    ".agents/**/*.md",
    ".github/**/*.md",
    ".claude/**/*.md",
]

ALLOWED_ROOT_FILES = {
    "README.md",
    "CHANGELOG.md",
    "GEMINI.md",
    "INSTALL.md",
    "CONTRIBUTING.md",
    "AGENTS.md",
    "RULES.md",
    "SURFACE-INIT.md",
}


def _to_regex(pattern: str) -> re.Pattern[str]:
    """Translate glob with ** to regex. ** matches any number of path segments
    (including zero); * matches one segment."""
    out: list[str] = ["^"]
    i = 0
    while i < len(pattern):
        if pattern[i : i + 3] == "**/":
            out.append("(?:.*/)?")
            i += 3
        elif pattern[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pattern[i] in ".+()|^$":
            out.append(re.escape(pattern[i]))
            i += 1
        else:
            out.append(pattern[i])
            i += 1
    out.append("$")
    return re.compile("".join(out))


_COMPILED = [_to_regex(p) for p in ALLOWED_PATTERNS]


def is_allowed(path: str) -> bool:
    if "/" not in path:
        return path in ALLOWED_ROOT_FILES
    return any(rx.match(path) for rx in _COMPILED)


def added_md_files(staged_only: bool = True) -> list[str]:
    """Return paths added (status=A) in the index. Renames (R) are excluded."""
    args = ["git", "diff", "-z", "--cached", "--name-status", "--diff-filter=A"]
    if not staged_only:
        args = ["git", "diff", "-z", "--name-status", "--diff-filter=A", "HEAD"]
    out = subprocess.run(args, capture_output=True, text=True, check=True).stdout
    paths: list[str] = []
    # -z output: status\0path\0status\0path\0... (NUL-delimited, no quoting)
    parts = out.split("\0")
    for i in range(0, len(parts) - 1, 2):
        status = parts[i]
        path = parts[i + 1]
        if status == "A" and path.endswith(".md"):
            paths.append(path)
    return paths


def main(argv: list[str] | None = None) -> int:
    # When pre-commit invokes us, it passes the staged file list as args.
    # We still derive added-only via git index for diff-filter=A semantics.
    paths = added_md_files()
    blocked = [p for p in paths if not is_allowed(p)]

    if not blocked:
        return 0

    sys.stderr.write("BLOCK: new markdown files outside the documentation folders:\n")
    for p in blocked:
        sys.stderr.write(f"  - {p}\n")
    sys.stderr.write(
        'See "Before adding a document" in specs/meta/doc-taxonomy.md for where the content goes.\n'
    )
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

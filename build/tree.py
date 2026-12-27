"""Filesystem-tree hygiene for the build: what never ships, and what must be
executable when it does.

Every copy the build performs — plugin source into the stage tree, `lib/`
content injected on top of it, the stage tree into each client's build dir,
a claude build dir into the cowork channel — goes through the same exclusion
set defined here. One definition, applied at every copy site, then verified
once on the finished tree so a leak fails the build instead of shipping.

A shipped file carrying a `#!` line is a script somebody is expected to be
able to run. `shutil.copy2` reproduces the source's mode faithfully, so a
library file committed `0644` that also happens to be an entry point ships
unrunnable. This module makes the shebang the single declaration of intent:
carry one, and the build marks you executable.
"""

import os
import re
import shutil
import stat
from pathlib import Path

import yaml

from build.errors import BuildError

_RULE_FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---(?:\n|$)", re.DOTALL)


def _check_rule_frontmatter(md_file: Path, prefix: str) -> None:
    """Every rule needs YAML frontmatter with a non-empty ``description`` and
    ``trigger: always_on`` (specs/enforcement/axioms-ownership.md); fail the build otherwise."""
    m = _RULE_FRONTMATTER_RE.match(md_file.read_text(encoding="utf-8"))
    if not m:
        raise BuildError(f"{prefix}rule {md_file.name!r} has no YAML frontmatter")
    try:
        fm = yaml.safe_load(m.group(1))
    except yaml.YAMLError as e:
        raise BuildError(f"{prefix}rule {md_file.name!r}: invalid YAML frontmatter: {e}") from e
    if not isinstance(fm, dict) or not str(fm.get("description") or "").strip():
        raise BuildError(
            f"{prefix}rule {md_file.name!r}: frontmatter needs a non-empty description"
        )
    if fm.get("trigger") != "always_on":
        raise BuildError(f"{prefix}rule {md_file.name!r}: frontmatter needs trigger: always_on")


# Development artifacts. Never in a stage tree, a build dir, a tarball, or the
# cowork channel.
EXCLUDE_NAMES = frozenset(
    {
        "__pycache__",
        ".mypy_cache",
        ".ruff_cache",
        ".pytest_cache",
        ".DS_Store",
        ".git",
    }
)

_EXCLUDE_SUFFIXES = (".pyc", ".pyo")


def ignore():
    """`shutil.copytree`'s `ignore=` argument, for every copytree the build does."""
    return shutil.ignore_patterns(*EXCLUDE_NAMES, *(f"*{suffix}" for suffix in _EXCLUDE_SUFFIXES))


def _is_excluded(name: str) -> bool:
    return name in EXCLUDE_NAMES or name.endswith(_EXCLUDE_SUFFIXES)


def copytree_filtered(src: Path, dst: Path, *, exclude_top: frozenset[str] | None = None) -> None:
    """Copy `src`'s contents into `dst`, dropping build artifacts at every
    depth and, at the top level only, the names in `exclude_top`."""
    exclude_top = exclude_top or frozenset()
    for item in sorted(src.iterdir()):
        if _is_excluded(item.name) or item.name in exclude_top:
            continue
        target = dst / item.name
        if item.is_dir():
            shutil.copytree(item, target, ignore=ignore())
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target)


def has_shebang(path: Path) -> bool:
    with path.open("rb") as f:
        return f.read(2) == b"#!"


def mark_shebangs_executable(root: Path) -> list[Path]:
    """Give every regular file under `root` that starts with `#!` mode 0755.

    Returns the paths whose mode this actually changed, so a caller can report
    them. Idempotent: a file already executable is left alone.
    """
    changed: list[Path] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.is_symlink() or not has_shebang(path):
            continue
        mode = stat.S_IMODE(path.stat().st_mode)
        wanted = mode | 0o755
        if mode != wanted:
            os.chmod(path, wanted)
            changed.append(path)
    return changed


def assert_no_build_artifacts(root: Path) -> None:
    """Fail the build if anything in `EXCLUDE_NAMES` survived into `root`.

    The exclusions above are the prevention; this is the proof. A new copy
    site that forgets `ignore()` fails here rather than shipping quietly.
    """
    leaked = sorted(str(p.relative_to(root)) for p in root.rglob("*") if _is_excluded(p.name))
    if leaked:
        raise BuildError(
            f"{root.name}: build artifacts leaked into the shipped tree: {', '.join(leaked)}"
        )


def flatten_rules(rules_dir: Path, plugin_name: str = "") -> None:
    """Flatten ``rules/**/*.md`` into ``rules/<filename>.md``.

    Raises BuildError if two files share the same basename across subdirectories,
    or if a rule lacks valid frontmatter (``description``, ``trigger: always_on``).
    Drops non-markdown placeholder files inside subdirectories (e.g. ``.gitkeep``)
    and removes all subdirectories under ``rules/``.
    """
    if not rules_dir.is_dir():
        return

    seen: dict[str, Path] = {}
    for md_file in sorted(rules_dir.rglob("*.md")):
        if not md_file.is_file():
            continue
        if md_file.name in seen:
            prefix = f"{plugin_name}: " if plugin_name else ""
            prev = seen[md_file.name].relative_to(rules_dir)
            curr = md_file.relative_to(rules_dir)
            raise BuildError(
                f"{prefix}duplicate rule filename {md_file.name!r} under rules/: {prev} and {curr}"
            )
        seen[md_file.name] = md_file

    prefix = f"{plugin_name}: " if plugin_name else ""
    for src in seen.values():
        _check_rule_frontmatter(src, prefix)

    for name, src in seen.items():
        dst = rules_dir / name
        if src != dst:
            shutil.move(str(src), str(dst))

    for item in sorted(rules_dir.iterdir()):
        if item.is_dir():
            shutil.rmtree(item)

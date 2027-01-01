"""Filesystem-tree hygiene for the build: what never ships, and what must be
executable when it does.

Every copy the build performs goes through `EXCLUDE_NAMES` / `ignore()`, then
`assert_no_build_artifacts` verifies the finished tree. Every regular file
starting with `#!` is marked executable (`0755`).
"""

import os
import re
import shutil
import stat
from pathlib import Path

import yaml

from build.agents import FRONTMATTER_RE, parse_frontmatter, strip_frontmatter, write_frontmatter_md
from build.errors import BuildError


def _read_section(path: Path, heading: str) -> str:
    """Return the text under `## <heading>`, up to the next `## ` heading."""
    if not path.is_file():
        raise BuildError(f"append-section: {path} does not exist")
    text = strip_frontmatter(path.read_text(encoding="utf-8"))
    for section in re.split(r"^## ", text, flags=re.MULTILINE)[1:]:
        title, _, content = section.partition("\n")
        if title.strip() == heading and content.strip():
            return content.strip()
    raise BuildError(f"append-section: {path} has no '## {heading}' section with text")


def expand_append_sections(target_dir: Path, build_dir: Path) -> None:
    """Append each Markdown file's `append-section: <rel_path>#<heading>` from `build_dir`."""
    if not target_dir.is_dir():
        return
    for md_file in sorted(target_dir.glob("*.md")):
        if not md_file.is_file():
            continue
        parsed = parse_frontmatter(md_file.read_text(encoding="utf-8"), md_file)
        if parsed is None:
            raise BuildError(f"{md_file}: file has no valid YAML mapping frontmatter")
        frontmatter, raw_body = parsed
        source = frontmatter.pop("append-section", None)
        if source is None:
            continue
        if not isinstance(source, str) or "#" not in source:
            raise BuildError(f"{md_file}: append-section must be '<path>#<heading>'")
        rel_path, _, heading = source.partition("#")
        body = raw_body.strip()
        section_text = _read_section(build_dir / rel_path, heading)
        merged = f"{body}\n\n{section_text}" if body else section_text
        write_frontmatter_md(md_file, frontmatter, merged)


def _check_rule_frontmatter(md_file: Path, prefix: str) -> None:
    """Every rule needs YAML frontmatter with non-empty `description` and `trigger: always_on`."""
    m = FRONTMATTER_RE.match(md_file.read_text(encoding="utf-8"))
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
    """Copy `src`'s contents into `dst`, dropping build artifacts and top-level `exclude_top`."""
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
    """Give every regular file under `root` that starts with `#!` mode 0755."""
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
    """Fail the build if anything in `EXCLUDE_NAMES` survived into `root`."""
    leaked = sorted(str(p.relative_to(root)) for p in root.rglob("*") if _is_excluded(p.name))
    if leaked:
        raise BuildError(
            f"{root.name}: build artifacts leaked into the shipped tree: {', '.join(leaked)}"
        )


def flatten_rules(rules_dir: Path, plugin_name: str = "") -> None:
    """Flatten ``rules/**/*.md`` into ``rules/<filename>.md``, validate frontmatter, and expand `append-section`."""
    if not rules_dir.is_dir():
        return

    prefix = f"{plugin_name}: " if plugin_name else ""
    seen: dict[str, Path] = {}
    for md_file in sorted(rules_dir.rglob("*.md")):
        if not md_file.is_file():
            continue
        if md_file.name in seen:
            prev = seen[md_file.name].relative_to(rules_dir)
            curr = md_file.relative_to(rules_dir)
            raise BuildError(
                f"{prefix}duplicate rule filename {md_file.name!r} under rules/: {prev} and {curr}"
            )
        seen[md_file.name] = md_file

    for src in seen.values():
        _check_rule_frontmatter(src, prefix)

    for name, src in seen.items():
        dst = rules_dir / name
        if src != dst:
            shutil.move(str(src), str(dst))

    for item in sorted(rules_dir.iterdir()):
        if item.is_dir():
            shutil.rmtree(item)

    expand_append_sections(rules_dir, rules_dir.parent)

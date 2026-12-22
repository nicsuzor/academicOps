"""Validation for plugin ``skills/**/SKILL.md`` YAML frontmatter.

Enforces the Agent Skills open standard and Claude Code skill extension
properties so nonstandard fields (such as legacy ``type: command`` left over
from ``commands/*.md``) fail the build instead of shipping silently.
"""

import re
from pathlib import Path
from typing import Any

import yaml

from build.errors import BuildError

ALLOWED_SKILL_FRONTMATTER_FIELDS: frozenset[str] = frozenset(
    {
        # Agent Skills open standard
        "name",
        "description",
        "license",
        "compatibility",
        "metadata",
        "allowed-tools",
        # Claude Code skill extensions
        "argument-hint",
        "disable-model-invocation",
        "user-invocable",
        "model",
        "effort",
        "context",
        "agent",
        "hooks",
        "paths",
        "shell",
    }
)

_FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---(?:\n|$)", re.DOTALL)
_VALID_SKILL_NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def validate_skills(plugin_dir: Path, plugin_name: str = "") -> None:
    """Validate YAML frontmatter for every ``SKILL.md`` under ``plugin_dir/skills``."""
    skills_dir = plugin_dir / "skills"
    if not skills_dir.is_dir():
        return

    prefix = f"{plugin_name}: " if plugin_name else ""
    for skill_md in sorted(skills_dir.rglob("SKILL.md")):
        if not skill_md.is_file():
            continue

        rel = skill_md.relative_to(plugin_dir)
        text = skill_md.read_text(encoding="utf-8")
        match = _FRONTMATTER_RE.match(text)
        if not match:
            raise BuildError(f"{prefix}{rel}: missing or malformed YAML frontmatter")

        try:
            frontmatter: Any = yaml.safe_load(match.group(1))
        except yaml.YAMLError as err:
            raise BuildError(f"{prefix}{rel}: failed to parse YAML frontmatter: {err}") from err

        if not isinstance(frontmatter, dict):
            raise BuildError(
                f"{prefix}{rel}: YAML frontmatter must be a mapping, got {type(frontmatter).__name__}"
            )

        unexpected = sorted(set(frontmatter.keys()) - ALLOWED_SKILL_FRONTMATTER_FIELDS)
        if unexpected:
            allowed_list = ", ".join(sorted(ALLOWED_SKILL_FRONTMATTER_FIELDS))
            unexpected_list = ", ".join(unexpected)
            raise BuildError(
                f"{prefix}{rel}: unexpected SKILL.md frontmatter field(s): {unexpected_list}. "
                f"Allowed fields are: {allowed_list}"
            )

        name = frontmatter.get("name")
        if not isinstance(name, str) or not name.strip():
            raise BuildError(f"{prefix}{rel}: missing or non-string required field 'name'")
        if len(name) > 64 or not _VALID_SKILL_NAME_RE.match(name):
            raise BuildError(
                f"{prefix}{rel}: invalid skill name {name!r} — must be lowercase kebab-case "
                f"(a-z, 0-9, single hyphens), max 64 chars"
            )
        if name != skill_md.parent.name:
            raise BuildError(
                f"{prefix}{rel}: skill name {name!r} does not match directory name "
                f"{skill_md.parent.name!r}"
            )

        description = frontmatter.get("description")
        if not isinstance(description, str) or not description.strip():
            raise BuildError(f"{prefix}{rel}: missing or empty required field 'description'")
        if len(description) > 1024:
            raise BuildError(
                f"{prefix}{rel}: description exceeds 1024 chars ({len(description)} chars)"
            )

        if "allowed-tools" in frontmatter and frontmatter["allowed-tools"] is not None:
            allowed_tools = frontmatter["allowed-tools"]
            if not (
                isinstance(allowed_tools, str)
                or (
                    isinstance(allowed_tools, list)
                    and all(isinstance(item, str) for item in allowed_tools)
                )
            ):
                raise BuildError(
                    f"{prefix}{rel}: 'allowed-tools' must be a string or list of strings, "
                    f"got {type(allowed_tools).__name__}"
                )

        if "metadata" in frontmatter and frontmatter["metadata"] is not None:
            metadata = frontmatter["metadata"]
            if not isinstance(metadata, dict):
                raise BuildError(
                    f"{prefix}{rel}: 'metadata' must be a mapping, got {type(metadata).__name__}"
                )

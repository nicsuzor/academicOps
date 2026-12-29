"""Frontmatter helpers, per-client agent variants, and shared agent adaptation.

Most agents ship one `agents/<name>.md` for every client. An agent whose
frontmatter differs per client while sharing one body ships
`agents/<name>.<client>.yaml` alongside `agents/<name>.md`. An agent whose
frontmatter or body cannot be expressed once ships `agents/<name>.<client>.md`
instead. Mixing `<name>.md` and `<name>.<client>.md` fails the build.
"""

import re
from pathlib import Path
from typing import Any

import yaml

from build.context import CLIENTS
from build.errors import BuildError
from build.tools import (
    load_tool_config,
    process_agent_tools_agy,
    process_agent_tools_claude,
    validate_agent_name_and_desc,
)

FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---(?:\n(.*)|$)", re.DOTALL)
PLUGIN_PREFIX_RE = re.compile(r"(?<![A-Za-z0-9_:/-])(?:ida|crew):([a-z][a-z0-9-]*)")

_CLAUDE_OMIT_KEYS = ("name", "description", "tools")
_AGY_OMIT_KEYS = (
    "name",
    "description",
    "tools",
    "hidden",
    "includeSections",
    "model",
    "disallowedTools",
    "mcpServers",
)
_AGY_HEADING = "# Agent System Instructions"


def parse_frontmatter(text: str, path: Path) -> tuple[dict[str, Any], str] | None:
    """Return `(frontmatter_dict, body)` or `None` if absent/non-mapping; fail on bad YAML."""
    m = FRONTMATTER_RE.match(text)
    if not m:
        return None
    try:
        fm: Any = yaml.safe_load(m.group(1))
    except yaml.YAMLError as e:
        raise BuildError(f"{path}: failed to parse YAML frontmatter: {e}") from e
    if not isinstance(fm, dict):
        return None
    return fm, m.group(2) or ""


def strip_frontmatter(text: str) -> str:
    """Return markdown body with any leading YAML frontmatter removed."""
    m = FRONTMATTER_RE.match(text)
    return (m.group(2) or "").strip() if m else text.strip()


def write_frontmatter_md(path: Path, frontmatter: dict[str, Any], body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fm_text = yaml.safe_dump(frontmatter, allow_unicode=True, sort_keys=False)
    path.write_text(f"---\n{fm_text}---\n\n{body}\n", encoding="utf-8")


def _merge_frontmatter_overlay(target: Path, overlay: Path) -> None:
    try:
        overlay_fm: Any = yaml.safe_load(overlay.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        raise BuildError(f"{overlay}: failed to parse YAML frontmatter override: {e}") from e
    if not isinstance(overlay_fm, dict):
        raise BuildError(f"{overlay}: frontmatter override must be a YAML mapping")

    parsed = parse_frontmatter(target.read_text(encoding="utf-8"), target)
    if parsed is None:
        raise BuildError(f"{target}: cannot apply {overlay.name}; missing YAML mapping frontmatter")
    base_fm, body = parsed
    write_frontmatter_md(target, {**base_fm, **overlay_fm}, body.strip())


def resolve_client_agents(agents_dir: Path, client: str) -> None:
    """Resolve `<name>.<client>.md` variants and `<name>.<client>.yaml` overlays in place."""
    if not agents_dir.is_dir():
        return
    if client not in CLIENTS:
        raise BuildError(
            f"resolve_client_agents: unknown client {client!r}, expected one of {list(CLIENTS)}"
        )

    renamed_targets: set[Path] = set()
    for other in CLIENTS:
        for variant in sorted(agents_dir.rglob(f"*.{other}.md")):
            if other != client:
                variant.unlink()
                continue
            target = variant.with_name(f"{variant.name.removesuffix(f'.{other}.md')}.md")
            if target.exists():
                raise BuildError(
                    f"{variant}: both {target.name} and {variant.name} exist. "
                    f"An agent ships either one file for every client or one file "
                    f"per client, never both — delete whichever is stale."
                )
            variant.rename(target)
            renamed_targets.add(target)

    for other in CLIENTS:
        for overlay in sorted(agents_dir.rglob(f"*.{other}.yaml")):
            if other != client:
                overlay.unlink()
                continue
            target = overlay.with_name(f"{overlay.name.removesuffix(f'.{other}.yaml')}.md")
            if target in renamed_targets:
                raise BuildError(
                    f"{overlay}: cannot combine {overlay.name} with a per-client "
                    f"{target.stem}.{client}.md file."
                )
            if not target.exists():
                raise BuildError(f"{overlay}: frontmatter override requires shared {target.name}.")
            _merge_frontmatter_overlay(target, overlay)
            overlay.unlink()


def adapt_agents(build_dir: Path, client: str, *, plugin_name: str = "") -> None:
    """Resolve variants and rewrite each agent under `agents/` for ``client``."""
    agents_dir = build_dir / "agents"
    if not agents_dir.is_dir():
        return

    resolve_client_agents(agents_dir, client)
    md_files = sorted(agents_dir.rglob("*.md"))
    if not md_files:
        return

    accepted_tools, tool_map = load_tool_config()
    is_agy = client == "agy"

    for md_file in md_files:
        parsed = parse_frontmatter(md_file.read_text(encoding="utf-8"), md_file)
        if parsed is None:
            continue
        frontmatter, raw_body = parsed

        raw_name = frontmatter.get("name") or (
            md_file.parent.name if md_file.stem == "agent" else md_file.stem
        )
        description = frontmatter.get("description")
        name = validate_agent_name_and_desc(raw_name, description, md_file)

        omit = _AGY_OMIT_KEYS if is_agy else _CLAUDE_OMIT_KEYS
        out_fm: dict[str, Any] = {
            "name": name,
            "description": str(description).strip(),
            **{k: v for k, v in frontmatter.items() if k not in omit},
        }

        if is_agy:
            # Drop Claude Code `model` values: agy silently drops agents with
            # unrecognized models and falls back to an unrestricted session.
            out_fm["tools"] = process_agent_tools_agy(
                frontmatter.get("tools"),
                "tools" in frontmatter,
                name,
                md_file,
                accepted_tools,
                tool_map,
                plugin_name=plugin_name,
                raw_disallowed_tools=frontmatter.get("disallowedTools"),
                has_disallowed_tools_key="disallowedTools" in frontmatter,
            )
            # agy takes full server definitions; bare names refer to Claude Code's config.
            if servers := [s for s in frontmatter.get("mcpServers") or [] if isinstance(s, dict)]:
                out_fm["mcpServers"] = servers
            body = PLUGIN_PREFIX_RE.sub(r"\1", raw_body.strip())
            if body.startswith(_AGY_HEADING):
                rest = body.removeprefix(_AGY_HEADING).lstrip("\n")
                final_body = f"{_AGY_HEADING}\n\n{rest}" if rest else _AGY_HEADING
            else:
                final_body = f"{_AGY_HEADING}\n\n{body}" if body else _AGY_HEADING
        else:
            processed_tools = process_agent_tools_claude(
                frontmatter.get("tools"),
                "tools" in frontmatter,
                name,
                md_file,
                tool_map,
            )
            if processed_tools is not None:
                out_fm["tools"] = processed_tools
            final_body = raw_body.strip()

        target = agents_dir / f"{name}.md"
        write_frontmatter_md(target, out_fm, final_body)
        if md_file != target:
            md_file.unlink()
            if (
                md_file.parent != agents_dir
                and md_file.parent.is_dir()
                and not any(md_file.parent.iterdir())
            ):
                md_file.parent.rmdir()

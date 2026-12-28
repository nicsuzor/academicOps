"""Claude Code client adapter.

- manifest/plugin.json    -> .claude-plugin/plugin.json
- manifest/hooks.json     -> hooks/hooks.json (the ONLY path Claude Code reads —
  a root-level hooks.json is silently ignored)
- manifest/mcp.json       -> .mcp.json
- manifest/auto-mode.json + rules/{environment,allow,soft_deny,hard_deny}/*.md
                          -> auto-mode.json (curated autoMode classifier rules,
  as a settings fragment Claude Code reads as-is from a managed-settings.d
  drop-in: `{"autoMode": {section: ["$defaults", ...rules]}}`; rules/none/*.md
  is excluded from auto-mode.json)
- agents/*.md             -> for crew only, prepends the closing receiver-check
  paragraph from rules/none/do-one-thing.md verbatim unless the agent declares
  build-only `receiver_check: custom` (validated and stripped; fails closed if
  the rule is missing or `receiver_check` carries an unsupported value)
- rules/**/*.md           -> rules/<filename>.md (flattened)
- skills/**             -> passed through directly from plugin source
- output-styles/*.md    -> output-styles/*.md, with the section named by build-only
  `append-section: <path>#<heading>` appended to the body (fails closed if the
  file or heading is missing)
"""

import json
import re
from pathlib import Path

import yaml

from build.agents import (
    extract_crew_receiver_check,
    has_custom_receiver_check,
    resolve_client_agents,
    strip_frontmatter,
)
from build.context import BuildContext
from build.errors import BuildError
from build.tools import (
    load_tool_config,
    process_agent_tools_claude,
    validate_agent_name_and_desc,
)
from build.tree import flatten_rules

_FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n?(.*)$", re.DOTALL)
_AUTO_MODE_BUCKETS = ("environment", "allow", "soft_deny", "hard_deny")


def _compile_auto_mode(ctx: BuildContext) -> dict[str, list[str]]:
    """Compile Claude Code autoMode sections from bucketed rules/ and manifest/auto-mode.json."""
    manifest_auto = ctx.manifests.get("auto-mode") or {}
    rules_dir = ctx.plugin.source_dir / "rules"
    sections: list[str] = list(_AUTO_MODE_BUCKETS)
    for sec in manifest_auto:
        if sec not in sections:
            sections.append(sec)

    compiled: dict[str, list[str]] = {}
    for section in sections:
        entries: list[str] = []
        seen: set[str] = set()

        bucket_dir = rules_dir / section
        if section in _AUTO_MODE_BUCKETS and bucket_dir.is_dir():
            for md_file in sorted(bucket_dir.glob("*.md")):
                if not md_file.is_file():
                    continue
                body = strip_frontmatter(md_file.read_text(encoding="utf-8"))
                if body and body not in seen:
                    seen.add(body)
                    entries.append(body)

        for entry in manifest_auto.get(section, []):
            if entry and entry not in seen:
                seen.add(entry)
                entries.append(entry)

        if entries:
            # "$defaults" first in every section: a section written without it
            # replaces Claude Code's built-in rules instead of adding to them.
            compiled[section] = ["$defaults", *entries]

    return compiled


def adapt(build_dir: Path, ctx: BuildContext) -> None:
    manifests = ctx.manifests
    if "plugin" not in manifests:
        raise BuildError(
            f"{ctx.plugin.directory}: manifest/plugin.template.json is required (client=claude)"
        )
    _write_json(build_dir / ".claude-plugin" / "plugin.json", manifests["plugin"])

    # A template with no section for this client renders to `{}` — the plugin
    # has no hooks on this client, which is stated by shipping no hooks.json,
    # not by shipping an empty one.
    if manifests.get("hooks"):
        _write_json(build_dir / "hooks" / "hooks.json", manifests["hooks"])

    if "mcp" in manifests:
        mcp_str = json.dumps(manifests["mcp"]).replace("${PLUGIN_ROOT}", "${CLAUDE_PLUGIN_ROOT}")
        _write_json(build_dir / ".mcp.json", json.loads(mcp_str))

    auto_mode = _compile_auto_mode(ctx)
    if auto_mode:
        _write_json(build_dir / "auto-mode.json", {"autoMode": auto_mode})

    receiver_check = extract_crew_receiver_check(ctx) if ctx.plugin.directory == "crew" else None
    _adapt_agents(build_dir, prepend_body=receiver_check)
    _adapt_output_styles(build_dir)
    flatten_rules(build_dir / "rules", ctx.plugin.directory)


def _adapt_output_styles(build_dir: Path) -> None:
    """Append each style's `append-section`, so a style and a skill share one source."""
    for style in sorted((build_dir / "output-styles").glob("*.md")):
        m = _FRONTMATTER_RE.match(style.read_text(encoding="utf-8"))
        if not m:
            raise BuildError(f"{style}: output style has no YAML frontmatter")
        frontmatter = yaml.safe_load(m.group(1))
        if not isinstance(frontmatter, dict):
            raise BuildError(f"{style}: output style frontmatter must be a YAML mapping")
        body = m.group(2).strip()
        source = frontmatter.pop("append-section", None)
        if source:
            rel_path, _, heading = source.partition("#")
            body = f"{body}\n\n{_read_section(build_dir / rel_path, heading)}"
        _write_agent_md(style, frontmatter, body)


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


def _adapt_agents(build_dir: Path, *, prepend_body: str | None = None) -> None:
    """Validate and rewrite each agent under `agents/` for Claude Code."""
    agents_dir = build_dir / "agents"
    if not agents_dir.is_dir():
        return

    resolve_client_agents(agents_dir, "claude")

    md_files = sorted(agents_dir.rglob("*.md"))
    if not md_files:
        return

    _, tool_map = load_tool_config()

    for md_file in md_files:
        content = md_file.read_text(encoding="utf-8")
        m = _FRONTMATTER_RE.match(content)
        if not m:
            continue

        try:
            frontmatter = yaml.safe_load(m.group(1))
        except yaml.YAMLError as e:
            raise BuildError(f"{md_file}: failed to parse YAML frontmatter: {e}") from e

        if not isinstance(frontmatter, dict):
            continue

        name = frontmatter.get("name")
        if not name:
            name = md_file.parent.name if md_file.stem == "agent" else md_file.stem

        description = frontmatter.get("description")
        name = validate_agent_name_and_desc(name, description, md_file)

        body = m.group(2).lstrip("\n")

        custom_receiver_check = has_custom_receiver_check(frontmatter, md_file)

        claude_frontmatter: dict = {
            k: v
            for k, v in frontmatter.items()
            if k not in ("name", "description", "tools", "receiver_check")
        }
        claude_frontmatter = {
            "name": name,
            "description": str(description).strip(),
            **claude_frontmatter,
        }

        has_tools_key = "tools" in frontmatter
        raw_tools = frontmatter.get("tools")
        processed_tools = process_agent_tools_claude(
            raw_tools,
            has_tools_key,
            name,
            md_file,
            tool_map,
        )
        if processed_tools is not None:
            claude_frontmatter["tools"] = processed_tools

        target = agents_dir / f"{name}.md"
        should_prepend = bool(prepend_body) and not custom_receiver_check
        final_body = f"{prepend_body}\n\n{body.strip()}" if should_prepend else body.strip()
        _write_agent_md(target, claude_frontmatter, final_body)
        if md_file != target:
            md_file.unlink()
            if (
                md_file.parent != agents_dir
                and md_file.parent.is_dir()
                and not any(md_file.parent.iterdir())
            ):
                md_file.parent.rmdir()


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def _write_agent_md(path: Path, frontmatter: dict, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fm_text = yaml.safe_dump(frontmatter, allow_unicode=True, sort_keys=False)
    path.write_text(f"---\n{fm_text}---\n\n{body}\n", encoding="utf-8")

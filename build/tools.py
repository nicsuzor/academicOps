"""Tool vocabulary and translation mapping for academicOps client adapters."""

import fnmatch
import re
import tomllib
from pathlib import Path
from typing import Any

from build.errors import BuildError

_TOOL_MAP_PATH = Path(__file__).resolve().parent / "tool_map.toml"
_VALID_NAME_RE = re.compile(r"^[a-z0-9-]+$")


def load_tool_config(
    path: Path = _TOOL_MAP_PATH,
) -> tuple[list[str], dict[str, list[str]]]:
    """Load accepted agy tool vocabulary and Claude -> agy tool map from TOML."""
    if not path.exists():
        raise BuildError(f"Tool map declaration not found: {path}")

    try:
        data: dict[str, Any] = tomllib.loads(path.read_text(encoding="utf-8"))
    except Exception as e:
        raise BuildError(f"{path}: failed to parse TOML: {e}") from e

    accepted_tools = data.get("accepted_tools")
    if accepted_tools is None and isinstance(data.get("vocabulary"), dict):
        accepted_tools = data["vocabulary"].get("accepted_tools")
    if not isinstance(accepted_tools, list) or not all(isinstance(x, str) for x in accepted_tools):
        raise BuildError(f"{path}: 'accepted_tools' must be a list of strings")

    tool_map: Any = data.get("tool_map")
    if not isinstance(tool_map, dict):
        raise BuildError(f"{path}: 'tool_map' must be a dictionary")
    for k, v in tool_map.items():
        if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
            raise BuildError(f"{path}: tool_map entry for {k!r} must be a list of strings")

    return accepted_tools, tool_map


def validate_agent_name_and_desc(name: Any, description: Any, file_path: Path) -> str:
    if not name or not isinstance(name, str) or not _VALID_NAME_RE.match(name):
        raise BuildError(
            f"{file_path}: invalid agent name {name!r} — must be lowercase letters and hyphens only (no colons, underscores, or uppercase)"
        )
    if not description or not isinstance(description, str) or not description.strip():
        raise BuildError(f"{file_path}: missing required frontmatter field 'description'")
    return name


def _parse_tool_list(raw: Any) -> list[str]:
    if isinstance(raw, str):
        return [t.strip() for t in raw.split(",") if t.strip()]
    if isinstance(raw, list):
        return [t.strip() for t in raw if isinstance(t, str) and t.strip()]
    return []


def _split_scope(tool_name: str) -> tuple[str, bool]:
    has_scope = "(" in tool_name
    base_name = tool_name.split("(", 1)[0].strip() if has_scope else tool_name
    return base_name, has_scope


def process_agent_tools_agy(
    raw_tools: Any,
    has_tools_key: bool,
    agent_name: str,
    file_path: Path,
    accepted_tools: list[str],
    tool_map: dict[str, list[str]],
    plugin_name: str = "",
    raw_disallowed_tools: Any = None,
    has_disallowed_tools_key: bool = False,
) -> list[str]:
    """Translate source agent frontmatter 'tools' and 'disallowedTools' into agy's accepted tools."""
    prefix = f"{plugin_name}/" if plugin_name else ""
    rejected: set[str] = set()
    dropped_mcp: list[str] = []
    disallowed_list = (
        _parse_tool_list(raw_disallowed_tools)
        if has_disallowed_tools_key and raw_disallowed_tools is not None
        else []
    )

    def expand(names: list[str], *, warn_scope: bool) -> list[str]:
        out: list[str] = []
        for tool_name in names:
            base_name, has_scope = _split_scope(tool_name)
            if "*" in base_name and not base_name.startswith("mcp__"):
                matches = [k for k in tool_map if fnmatch.fnmatch(k, base_name)]
                if matches:
                    for k in matches:
                        out.extend(tool_map[k])
                elif warn_scope:
                    rejected.add(tool_name)
            elif base_name.startswith("mcp__"):
                dropped_mcp.append(tool_name)
            elif base_name in tool_map:
                mapped = tool_map[base_name]
                if warn_scope and has_scope:
                    unrestricted = mapped[0] if mapped else "tool"
                    if not (
                        has_disallowed_tools_key
                        and (base_name in disallowed_list or unrestricted in disallowed_list)
                    ):
                        print(
                            f"warning: {prefix}{agent_name}: '{tool_name}' scope dropped for agy; {unrestricted} is unrestricted"
                        )
                out.extend(mapped)
            elif base_name in accepted_tools:
                # Already agy-native (e.g. a `<name>.agy.md` variant).
                out.append(base_name)
            else:
                rejected.add(tool_name)
        return out

    if not has_tools_key:
        initial_tools = list(accepted_tools)
    else:
        tools_list = _parse_tool_list(raw_tools)
        if not tools_list:
            raise BuildError(
                f"{file_path}: agent {agent_name!r} has empty 'tools' list (tools: [])"
            )
        initial_tools = list(dict.fromkeys(expand(tools_list, warn_scope=True)))

    denied_tools = set(expand(disallowed_list, warn_scope=False)) if disallowed_list else set()

    if dropped_mcp:
        print(
            f"warning: {prefix}{agent_name}: {sorted(set(dropped_mcp))} scoping dropped because MCP tools attach unfiltered on agy"
        )
    if rejected:
        print(
            f"warning: {prefix}{agent_name}: dropped tools with no agy equivalent {sorted(rejected)}"
        )

    final_tools = [t for t in initial_tools if t not in rejected and t not in denied_tools]
    if not final_tools:
        raise BuildError(f"{file_path}: agent {agent_name!r} tool expansion yielded 0 tools")

    for t in final_tools:
        if t not in accepted_tools:
            raise BuildError(
                f"{file_path}: agent {agent_name!r} emitted tool {t!r} which is not in agy accepted tool vocabulary"
            )
    return final_tools


def process_agent_tools_claude(
    raw_tools: Any,
    has_tools_key: bool,
    agent_name: str,
    file_path: Path,
    tool_map: dict[str, list[str]],
) -> list[str] | None:
    """Validate and format source agent frontmatter 'tools' for Claude Code / OpenClaw."""
    if not has_tools_key:
        return None

    tools_list = _parse_tool_list(raw_tools)
    if not tools_list:
        raise BuildError(f"{file_path}: agent {agent_name!r} has empty 'tools' list (tools: [])")

    final_tools: list[str] = []
    seen: set[str] = set()
    rejected: set[str] = set()

    for tool_name in tools_list:
        base_name, _ = _split_scope(tool_name)
        if "*" in base_name and not base_name.startswith("mcp__"):
            matches = [k for k in tool_map if fnmatch.fnmatch(k, base_name)]
            if matches:
                for k in matches:
                    if k not in seen:
                        seen.add(k)
                        final_tools.append(k)
            else:
                rejected.add(tool_name)
        elif base_name.startswith("mcp__") or base_name in tool_map:
            if tool_name not in seen:
                seen.add(tool_name)
                final_tools.append(tool_name)
        else:
            rejected.add(tool_name)

    if rejected:
        print(f"{file_path}: agent {agent_name!r} has unknown/unmappable tools {list(rejected)}")
    if not final_tools:
        raise BuildError(f"{file_path}: agent {agent_name!r} tool expansion yielded 0 tools")

    return final_tools

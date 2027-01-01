"""Antigravity (agy) client adapter.

- manifest/plugin.json    -> plugin.json
- manifest/hooks.agy.json -> hooks.json (native agy format, shipped verbatim)
- agents/*.md             -> agents/<name>.md (agy tool vocabulary, strips
  `ida:`/`crew:` prefixes, ensures `# Agent System Instructions`)
- rules/**/*.md           -> rules/<filename>.md (flattened; agy does not recurse)
- skills/**               -> strips `ida:`/`crew:` prefixes from skills/**/*.md
"""

import shutil
from pathlib import Path

from build.agents import PLUGIN_PREFIX_RE, adapt_agents
from build.context import BuildContext
from build.errors import BuildError
from build.manifest import write_json
from build.tree import expand_append_sections, flatten_rules


def adapt(build_dir: Path, ctx: BuildContext) -> None:
    manifests = ctx.manifests
    if "plugin" not in manifests:
        raise BuildError(f"{ctx.plugin.directory}: manifest/plugin.json is required (client=agy)")
    write_json(build_dir / "plugin.json", manifests["plugin"])

    if manifests.get("hooks"):
        write_json(build_dir / "hooks.json", manifests["hooks"])

    _adapt_skills(build_dir)
    adapt_agents(build_dir, "agy", plugin_name=ctx.plugin.marketplace_name)
    flatten_rules(build_dir / "rules", ctx.plugin.directory)
    expand_append_sections(build_dir / "rules", build_dir)
    if (build_dir / "output-styles").is_dir():
        shutil.rmtree(build_dir / "output-styles")


def _adapt_skills(build_dir: Path) -> None:
    """Strip Claude-Code-only `ida:`/`crew:` prefixes from skill markdown files on agy."""
    skills_dir = build_dir / "skills"
    if not skills_dir.is_dir():
        return
    for md_file in sorted(skills_dir.rglob("*.md")):
        content = md_file.read_text(encoding="utf-8")
        updated = PLUGIN_PREFIX_RE.sub(r"\1", content)
        if updated != content:
            md_file.write_text(updated, encoding="utf-8")

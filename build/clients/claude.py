"""Claude Code client adapter.

- manifest/plugin.json       -> .claude-plugin/plugin.json
- manifest/hooks.claude.json -> hooks/hooks.json (the ONLY path Claude Code reads)
- manifest/auto-mode.json + rules/{environment,allow,soft_deny,hard_deny}/*.md
                             -> auto-mode.json (`rules/none/*.md` excluded)
- agents/*.md                -> validated and rewritten for Claude Code
- rules/**/*.md              -> rules/<filename>.md (flattened; excludes any rule
                                matching an output-styles/*.md filename)
- skills/**                  -> passed through directly from plugin source
- output-styles/*.md         -> output-styles/*.md, with `append-section: <path>#<heading>`
                                appended to the body (fails closed if missing)
"""

from pathlib import Path

from build.agents import adapt_agents, strip_frontmatter
from build.context import BuildContext
from build.errors import BuildError
from build.manifest import write_json
from build.tree import expand_append_sections, flatten_rules

_AUTO_MODE_BUCKETS = ("environment", "allow", "soft_deny", "hard_deny")


def _compile_auto_mode(ctx: BuildContext) -> dict[str, list[str]]:
    """Compile Claude Code autoMode sections from bucketed rules/ and manifest/auto-mode.json."""
    manifest_auto = ctx.manifests.get("auto-mode") or {}
    rules_dir = ctx.plugin.source_dir / "rules"
    sections = [*_AUTO_MODE_BUCKETS, *(s for s in manifest_auto if s not in _AUTO_MODE_BUCKETS)]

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
            # "$defaults" first in every section so Claude Code's built-in rules stay intact.
            compiled[section] = ["$defaults", *entries]

    return compiled


def adapt(build_dir: Path, ctx: BuildContext) -> None:
    manifests = ctx.manifests
    if "plugin" not in manifests:
        raise BuildError(
            f"{ctx.plugin.directory}: manifest/plugin.json is required (client=claude)"
        )
    write_json(build_dir / ".claude-plugin" / "plugin.json", manifests["plugin"])

    if manifests.get("hooks"):
        write_json(build_dir / "hooks" / "hooks.json", manifests["hooks"])

    auto_mode = _compile_auto_mode(ctx)
    if auto_mode:
        write_json(build_dir / "auto-mode.json", {"autoMode": auto_mode})

    adapt_agents(build_dir, "claude")
    expand_append_sections(build_dir / "output-styles", build_dir)
    flatten_rules(build_dir / "rules", ctx.plugin.directory)
    output_styles_dir = build_dir / "output-styles"
    rules_dir = build_dir / "rules"
    if output_styles_dir.is_dir() and rules_dir.is_dir():
        for style in sorted(output_styles_dir.glob("*.md")):
            rule_dup = rules_dir / style.name
            if rule_dup.is_file():
                rule_dup.unlink()

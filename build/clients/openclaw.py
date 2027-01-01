"""OpenClaw client adapter.

- manifest/plugin.json         -> .claude-plugin/plugin.json
- manifest/hooks.openclaw.json -> hooks/hooks.json (explicit per-client; no fallback)
- agents/*.md                  -> validated and rewritten for OpenClaw
- rules/**/*.md                -> rules/<filename>.md (flattened)
- skills/**                    -> passed through directly from plugin source
"""

import shutil
from pathlib import Path

from build.agents import adapt_agents
from build.context import BuildContext
from build.errors import BuildError
from build.manifest import write_json
from build.tree import expand_append_sections, flatten_rules


def adapt(build_dir: Path, ctx: BuildContext) -> None:
    manifests = ctx.manifests
    if "plugin" not in manifests:
        raise BuildError(
            f"{ctx.plugin.directory}: manifest/plugin.json is required (client=openclaw)"
        )
    write_json(build_dir / ".claude-plugin" / "plugin.json", manifests["plugin"])

    if manifests.get("hooks"):
        write_json(build_dir / "hooks" / "hooks.json", manifests["hooks"])

    adapt_agents(build_dir, "openclaw")
    flatten_rules(build_dir / "rules", ctx.plugin.directory)
    expand_append_sections(build_dir / "rules", build_dir)
    if (build_dir / "output-styles").is_dir():
        shutil.rmtree(build_dir / "output-styles")

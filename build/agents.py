"""Per-client agent variants and frontmatter overrides.

Most agents ship one `agents/<name>.md` for every client: the frontmatter is
expressible in both schemas, and the client adapters translate what differs.

An agent whose frontmatter differs per client while sharing one body ships
`agents/<name>.md` alongside `agents/<name>.<client>.yaml`. The YAML keys in
the overlay replace matching keys in `<name>.md`'s frontmatter for that client,
keeping one copy of the markdown body with no hidden tool translation.

An agent whose frontmatter or body cannot be expressed once for both ships as
`agents/<name>.<client>.md` instead — one file per client, each written natively
against that client's own vocabulary, with no translation step to get wrong.

`resolve_client_agents` runs first in each adapter's `_adapt_agents`, before it
globs `*.md`. It selects matching `<name>.<client>.md` variants, merges any
matching `<name>.<client>.yaml` frontmatter overrides onto `<name>.md`, and
deletes every other client's variant and overlay files. From that point the
adapter sees an ordinary agents tree and needs no further knowledge of the
mechanism.

An agent may ship `<name>.md` (optionally with `<name>.<client>.yaml` overlays)
or `<name>.<client>.md`, never both: mixing them fails the build rather than
picking a winner.
"""

import re
from pathlib import Path

import yaml

from build.context import BuildContext
from build.errors import BuildError

CLIENTS = ("claude", "agy", "openclaw")
_FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n?(.*)$", re.DOTALL)
_RECEIVER_CHECK_PREFIX = "**Check every incoming brief before acting**:"
_RECEIVER_CHECK_KEY = "receiver_check"
_RECEIVER_CHECK_CUSTOM = "custom"


def has_custom_receiver_check(frontmatter: dict, source_path: Path) -> bool:
    """Validate optional build-only `receiver_check` frontmatter opt-out flag.

    Returns True when an agent declares `receiver_check: custom` (carrying its own
    owner-directed brief check in body prose and opting out of the generic crew
    receiver-check prepend). Raises BuildError on any unrecognized value so typos
    fail closed instead of silently opting out or leaking an unknown key.
    """
    if _RECEIVER_CHECK_KEY not in frontmatter:
        return False
    value = frontmatter[_RECEIVER_CHECK_KEY]
    if value == _RECEIVER_CHECK_CUSTOM:
        return True
    raise BuildError(
        f"{source_path}: unsupported {_RECEIVER_CHECK_KEY!r} value {value!r}; "
        f"expected {_RECEIVER_CHECK_CUSTOM!r}"
    )


def strip_frontmatter(text: str) -> str:
    """Return markdown body with any leading YAML frontmatter removed."""
    m = _FRONTMATTER_RE.match(text)
    if m:
        return m.group(2).strip()
    return text.strip()


def extract_crew_receiver_check(ctx: BuildContext) -> str:
    """Read the closing receiver-check paragraph from crew's rules/none/do-one-thing.md.

    Reads from `ctx.plugin.source_dir` because `_stage_plugin` flattens the staged
    `rules/` tree before client adapters run. Fails closed if the file or its
    closing receiver-check paragraph is missing.
    """
    rule_path = ctx.plugin.source_dir / "rules" / "none" / "do-one-thing.md"
    if not rule_path.is_file():
        raise BuildError(
            f"{ctx.plugin.directory}: missing rules/none/do-one-thing.md required for "
            f"{ctx.client} crew agent receiver-check injection"
        )
    body = strip_frontmatter(rule_path.read_text(encoding="utf-8"))
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
    if not paragraphs or not paragraphs[-1].startswith(_RECEIVER_CHECK_PREFIX):
        raise BuildError(
            f"{ctx.plugin.directory}: rules/none/do-one-thing.md is missing its closing "
            "receiver-check paragraph"
        )
    return paragraphs[-1]


def _merge_frontmatter_overlay(target: Path, overlay: Path) -> None:
    try:
        overlay_fm = yaml.safe_load(overlay.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        raise BuildError(f"{overlay}: failed to parse YAML frontmatter override: {e}") from e

    if not isinstance(overlay_fm, dict):
        raise BuildError(f"{overlay}: frontmatter override must be a YAML mapping")

    content = target.read_text(encoding="utf-8")
    m = _FRONTMATTER_RE.match(content)
    if not m:
        raise BuildError(f"{target}: cannot apply {overlay.name}; missing YAML frontmatter")

    try:
        base_fm = yaml.safe_load(m.group(1))
    except yaml.YAMLError as e:
        raise BuildError(f"{target}: failed to parse YAML frontmatter: {e}") from e

    if not isinstance(base_fm, dict):
        raise BuildError(f"{target}: frontmatter must be a YAML mapping")

    merged = {**base_fm, **overlay_fm}
    dumped = yaml.safe_dump(merged, sort_keys=False, allow_unicode=True)
    body = m.group(2).lstrip("\n")
    target.write_text(f"---\n{dumped}---\n\n{body}", encoding="utf-8")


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

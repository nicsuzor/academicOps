#!/usr/bin/env bash
# Publish a finished build onto `main`, the branch Claude Code installs from.
#
#   scripts/publish-dist-to-main.sh <dist-dir> <version>
#
# Run from a checkout of the commit that was built, after
# `python -m build.build --set-version <version>` has filled <dist-dir>. The one
# path that writes built objects to `main`: publish-release.yml calls it for
# every tag (release candidates included), build-extension.yml for a merge into
# or a manual build of `main`.
#
# It commits onto the tip of origin/main, in a separate worktree, so the built
# source checkout is never what gets pushed:
#   - every built directory in <dist-dir> except `plugins` (the Antigravity
#     multi-plugin bundle) at the branch root, replaced whole: <plugin>-claude,
#     <plugin>-agy, and the rest;
#   - <dist-dir>/marketplace-production.json as .claude-plugin/marketplace.json;
#   - <dist-dir>/.aops-image-metadata.json, when the build wrote one;
#   - this checkout's auto-retarget-pr.yml, which fires only from the default
#     branch.
#
# A candidate is pushed to `main` directly; a full release goes through a pull
# request merged at once, so claude.ai's organisation marketplace syncs it
# (specs/decisions/0025-publish-releases-to-main-through-a-merged-pull-request.md).
set -euo pipefail

DIST="$(realpath "${1:?usage: publish-dist-to-main.sh <dist-dir> <version>}")"
VERSION="${2:?usage: publish-dist-to-main.sh <dist-dir> <version>}"
SRC="$(git rev-parse --show-toplevel)"

[ -f "$DIST/marketplace-production.json" ] || {
    echo "::error::$DIST/marketplace-production.json missing: nothing to publish" >&2
    exit 1
}

WT="$(mktemp -d)"
git fetch --quiet origin main
git worktree add --quiet --detach "$WT" origin/main
trap 'git -C "$SRC" worktree remove --force "$WT"' EXIT
cd "$WT"

# Refuse to move `main` to a lower version than it carries, in semantic-version
# order (a release ranks above its own candidates).
if [ -f .claude-plugin/marketplace.json ]; then
    python3 - "$VERSION" .claude-plugin/marketplace.json <<'PY'
import json, re, sys
def key(v):
    m = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?(?:\+.*)?", v)
    if not m:
        sys.exit(f"::error::cannot order version {v!r}")
    pre = m.group(4)
    ids = [(0, int(p)) if p.isdigit() else (1, p) for p in pre.split(".")] if pre else []
    return (tuple(int(m.group(i)) for i in (1, 2, 3)), 0 if pre else 1, ids)
new = sys.argv[1]
on_main = {p.get("version") for p in json.load(open(sys.argv[2])).get("plugins", []) if p.get("version")}
for cur in on_main:
    if key(new) < key(cur):
        sys.exit(f"::error::refusing to publish v{new}: main carries v{cur}, a higher version")
PY
fi

paths=()
for d in "$DIST"/*/; do
    name="$(basename "$d")"
    [ "$name" = plugins ] && continue
    rm -rf "$name"
    cp -a "$d" "$name"
    paths+=("$name")
done

mkdir -p .claude-plugin
cp "$DIST/marketplace-production.json" .claude-plugin/marketplace.json
paths+=(.claude-plugin/marketplace.json)

if [ -f "$DIST/.aops-image-metadata.json" ]; then
    cp "$DIST/.aops-image-metadata.json" .aops-image-metadata.json
    paths+=(.aops-image-metadata.json)
fi

rm -rf .github/workflows
if [ -f "$SRC/.github/workflows/auto-retarget-pr.yml" ]; then
    mkdir -p .github/workflows
    cp "$SRC/.github/workflows/auto-retarget-pr.yml" .github/workflows/auto-retarget-pr.yml
    paths+=(.github/workflows)
fi

git add -f -A -- "${paths[@]}"
if git diff --cached --quiet; then
    echo "main already carries v$VERSION: nothing to publish"
    exit 0
fi
git -c user.name="github-actions[bot]" \
    -c user.email="github-actions[bot]@users.noreply.github.com" \
    commit --quiet --no-verify -m "chore: publish v$VERSION distribution to main [skip ci]"

REPO="${GITHUB_REPOSITORY:-nicsuzor/academicOps}"
if [ -n "${GITHUB_TOKEN:-}" ]; then
    REMOTE="https://x-access-token:${GITHUB_TOKEN}@github.com/${REPO}.git"
else
    REMOTE=origin
fi

# A candidate (a version with a pre-release part) is pushed straight to `main`.
# A full release reaches `main` through a pull request merged at once, because
# claude.ai syncs its organisation marketplace on a merged pull request, not on
# a direct push. No fallback: if the pull request cannot be opened or merged,
# this fails and the release run goes red.
case "$VERSION" in
*-* | *+*)
    git push "$REMOTE" HEAD:main
    echo "Published candidate v$VERSION to main ($(git rev-parse --short HEAD))"
    exit 0
    ;;
esac

: "${GITHUB_TOKEN:?a full release publishes through a pull request and needs GITHUB_TOKEN}"
export GH_TOKEN="$GITHUB_TOKEN"
BRANCH="publish/v$VERSION"
git push --force "$REMOTE" "HEAD:refs/heads/$BRANCH"
# A re-run after a failed merge reuses the pull request it already opened.
PR="$(gh api "repos/$REPO/pulls?state=open&base=main&head=${REPO%%/*}:$BRANCH" --jq '.[0].number // empty')"
if [ -z "$PR" ]; then
    PR="$(gh api "repos/$REPO/pulls" -f head="$BRANCH" -f base=main \
        -f title="chore: publish v$VERSION distribution to main" \
        -f body="Release v$VERSION, published by the release pipeline. Merged at once so claude.ai syncs it." \
        --jq .number)" || {
        echo "::error::could not open the publish pull request for v$VERSION into main; check that GitHub Actions may create pull requests in this repository" >&2
        exit 1
    }
fi
# GitHub may still be computing mergeability just after the pull request opens.
merged=""
for attempt in 1 2 3 4 5; do
    if gh api -X PUT "repos/$REPO/pulls/$PR/merge" -f merge_method=squash \
        -f commit_title="chore: publish v$VERSION distribution to main [skip ci]" \
        --jq .sha >/dev/null; then
        merged=yes
        break
    fi
    sleep $((attempt * 5))
done
[ -n "$merged" ] || {
    echo "::error::could not merge publish pull request #$PR for v$VERSION into main" >&2
    exit 1
}
echo "Published v$VERSION to main through pull request #$PR"

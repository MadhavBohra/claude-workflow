#!/usr/bin/env bash
# Tests for plugins/flow/scripts/wt.sh. Run: bash tests/test_wt.sh
set -euo pipefail

WT="$(cd "$(dirname "$0")/.." && pwd)/plugins/flow/scripts/wt.sh"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

fail() { echo "FAIL: $*" >&2; exit 1; }
pass() { echo "ok - $*"; }

export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@example.com GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@example.com
mkdir "$tmp/repo" && cd "$tmp/repo"
git init -q -b main
echo hi > README.md && git add . && git -c commit.gpgsign=false commit -q -m init

dir=$("$WT" new feat/alpha 2>/dev/null)
[ -d "$dir" ] || fail "new did not create a directory"
[ "$(git -C "$dir" branch --show-current)" = "feat/alpha" ] || fail "wrong branch in worktree"
case "$dir" in *-worktrees/feat-alpha) ;; *) fail "unexpected path: $dir" ;; esac
pass "new creates worktree on its branch"

[ "$("$WT" path feat/alpha)" = "$dir" ] || fail "path mismatch"
pass "path prints the directory"

"$WT" list | grep -q "feat/alpha" || fail "list does not show the worktree"
pass "list shows the worktree"

if "$WT" new feat/alpha >/dev/null 2>&1; then fail "duplicate new should fail"; fi
pass "new refuses a duplicate"

# Works from inside another worktree, and still places siblings next to the main repo.
dir2=$(cd "$dir" && "$WT" new feat/beta main 2>/dev/null)
[ "$(dirname "$dir2")" = "$(dirname "$dir")" ] || fail "sibling created in the wrong place: $dir2"
pass "new works from inside a worktree"

echo dirty > "$dir/scratch.txt" && git -C "$dir" add scratch.txt
if "$WT" rm feat/alpha >/dev/null 2>&1; then fail "rm should refuse a dirty worktree"; fi
[ -d "$dir" ] || fail "dirty worktree was deleted"
pass "rm refuses a dirty worktree"

git -C "$dir" -c commit.gpgsign=false commit -q -m wip
"$WT" rm feat/alpha >/dev/null
[ ! -d "$dir" ] || fail "rm left the directory"
git show-ref --verify --quiet refs/heads/feat/alpha || fail "rm deleted the branch"
pass "rm removes a clean worktree and keeps the branch"

if "$WT" new "bad..name" >/dev/null 2>&1; then fail "invalid branch name accepted"; fi
pass "new rejects an invalid branch name"

echo "all wt.sh tests passed"

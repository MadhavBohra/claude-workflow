#!/usr/bin/env bash
# wt.sh - small helper for running parallel work in git worktrees.
#
#   wt.sh new <branch> [base]   create a worktree for <branch> (from [base], default: current HEAD)
#   wt.sh list                  list worktrees
#   wt.sh path <branch>         print the directory for <branch>
#   wt.sh rm <branch>           remove the worktree (refuses if it has uncommitted changes)
#
# Worktrees are created next to the repository, in <repo>-worktrees/<branch-with-slashes-as-dashes>.
# Override the parent directory with WT_ROOT.

set -euo pipefail

die() { echo "wt: $*" >&2; exit 1; }

# Main checkout, even when called from inside another worktree.
common_dir=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null) || die "not inside a git repository"
repo_root=$(dirname "$common_dir")
wt_root=${WT_ROOT:-"${repo_root}-worktrees"}

dir_for() {
  local branch=$1
  printf '%s/%s\n' "$wt_root" "${branch//\//-}"
}

cmd=${1:-}
case "$cmd" in
  new)
    branch=${2:-}; base=${3:-HEAD}
    [ -n "$branch" ] || die "usage: wt.sh new <branch> [base]"
    git check-ref-format --branch "$branch" >/dev/null 2>&1 || die "invalid branch name: $branch"
    dir=$(dir_for "$branch")
    [ -e "$dir" ] && die "already exists: $dir"
    mkdir -p "$wt_root"
    if git show-ref --verify --quiet "refs/heads/$branch"; then
      git worktree add "$dir" "$branch" >&2
    else
      git worktree add -b "$branch" "$dir" "$base" >&2
    fi
    echo "$dir"
    ;;
  list)
    git worktree list
    ;;
  path)
    branch=${2:-}
    [ -n "$branch" ] || die "usage: wt.sh path <branch>"
    dir=$(dir_for "$branch")
    [ -d "$dir" ] || die "no worktree for $branch"
    echo "$dir"
    ;;
  rm)
    branch=${2:-}
    [ -n "$branch" ] || die "usage: wt.sh rm <branch>"
    dir=$(dir_for "$branch")
    [ -d "$dir" ] || die "no worktree for $branch"
    # No --force: git refuses when the worktree has uncommitted changes.
    git worktree remove "$dir" || die "not removed; commit or discard the changes in $dir first"
    echo "removed $dir (branch $branch kept)"
    ;;
  *)
    sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'
    [ -z "$cmd" ] || [ "$cmd" = "-h" ] || [ "$cmd" = "--help" ] || exit 1
    ;;
esac

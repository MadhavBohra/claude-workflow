#!/usr/bin/env bash
# Install the claude-workflow marketplace and its plugins on this machine.
#
#   ./install.sh            install everything
#   ./install.sh flow       install only the named plugins
#
# Works from a clone, or without one:
#   curl -fsSL https://raw.githubusercontent.com/MadhavBohra/claude-workflow/main/install.sh | bash
set -euo pipefail

MARKETPLACE=claude-workflow
REPO=MadhavBohra/claude-workflow
OFFICIAL=claude-plugins-official
OFFICIAL_REPO=anthropics/claude-plugins-official
# plugin@marketplace. Anthropic's own plugins, Superpowers and Cloudflare come from
# Anthropic's official marketplace, which pins and updates them.
ALL=(
  "flow@$MARKETPLACE"
  "differential-review@$MARKETPLACE" "static-analysis@$MARKETPLACE" "insecure-defaults@$MARKETPLACE"
  "sharp-edges@$MARKETPLACE" "supply-chain-risk-auditor@$MARKETPLACE" "variant-analysis@$MARKETPLACE"
  "caveman@$MARKETPLACE" "i-have-adhd@$MARKETPLACE" "visual-explainer@$MARKETPLACE" "understand-anything@$MARKETPLACE"
  "feature-dev@$OFFICIAL" "security-guidance@$OFFICIAL" "hookify@$OFFICIAL"
  "claude-md-management@$OFFICIAL" "commit-commands@$OFFICIAL"
  "superpowers@$OFFICIAL" "cloudflare@$OFFICIAL"
)

command -v claude >/dev/null 2>&1 || { echo "claude CLI not found; install Claude Code first" >&2; exit 1; }

if claude plugin marketplace list 2>/dev/null | grep -q "$MARKETPLACE"; then
  claude plugin marketplace update "$MARKETPLACE"
else
  claude plugin marketplace add "$REPO"
fi

claude plugin marketplace list 2>/dev/null | grep -q "$OFFICIAL" || claude plugin marketplace add "$OFFICIAL_REPO"

if [ "$#" -gt 0 ]; then plugins=("$@"); else plugins=("${ALL[@]}"); fi

failed=()
for p in "${plugins[@]}"; do
  echo "==> $p"
  case "$p" in *@*) ;; *) p="$p@$MARKETPLACE" ;; esac
  claude plugin install "$p" || failed+=("$p")
done

if [ "${#failed[@]}" -gt 0 ]; then
  echo "failed to install: ${failed[*]}" >&2
  exit 1
fi
echo "done. Start a new Claude Code session to load the plugins."

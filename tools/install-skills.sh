#!/bin/bash
# Copies every skill in this repo into your personal ~/.claude/skills so ALL your Claude Code chats
# (any folder, any project) can use them. Run once on your computer from the repo folder:
#   bash tools/install-skills.sh
# Re-run after pulling to get updates. It only adds and updates; it never deletes your own skills.
set -e
SRC="$(cd "$(dirname "$0")/.." && pwd)/.claude/skills"
DST="$HOME/.claude/skills"
mkdir -p "$DST"
for d in "$SRC"/*/; do cp -R "$d" "$DST/"; done
echo "Installed $(ls -d "$SRC"/*/ | wc -l | tr -d ' ') skills into $DST"

# Context Mode plugin (github.com/mksglu/context-mode, free, local, zero telemetry, Elastic License 2.0).
# Keeps big tool output (web pages, files, logs) out of Claude's memory so your usage limit lasts much longer.
# Needs Node 24.15+ and the claude command. Installs for your user, so it works in every chat.
# Don't sign up for its paid "Gateway"; the free plugin is all we need.
if command -v claude >/dev/null 2>&1; then
  NODE_MAJOR=$(node -v 2>/dev/null | sed 's/^v\([0-9]*\).*/\1/')
  if [ -n "$NODE_MAJOR" ] && [ "$NODE_MAJOR" -ge 24 ]; then
    claude plugin marketplace add mksglu/context-mode || true
    claude plugin install context-mode@context-mode || claude plugin update context-mode@context-mode || true
    echo "Context Mode plugin installed. Check with: claude plugin list"
  else
    echo "Context Mode skipped: needs Node 24 or newer (you have $(node -v 2>/dev/null || echo none)). Get it from nodejs.org, then run this again."
  fi
else
  echo "Context Mode skipped: the claude command isn't installed on this computer."
fi

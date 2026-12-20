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

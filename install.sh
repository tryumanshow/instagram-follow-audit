#!/usr/bin/env bash
set -euo pipefail
dir="$(cd "$(dirname "$0")" && pwd)"
case "${1:-claude}" in
  codex) root="${CODEX_HOME:-$HOME/.codex}/skills" ;;
  claude) root="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}" ;;
  *) echo "Usage: $0 [claude|codex]" >&2; exit 2 ;;
esac
skill=instagram-follow-audit
mkdir -p "$root/$skill/scripts"
install -m 644 "$dir/$skill/scripts/compare.py" "$root/$skill/scripts/compare.py"
install -m 644 "$dir/$skill/SKILL.md" "$root/$skill/SKILL.md"
echo "Installed $root/$skill"

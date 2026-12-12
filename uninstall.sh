#!/usr/bin/env bash
set -euo pipefail
case "${1:-claude}" in
  codex) root="${CODEX_HOME:-$HOME/.codex}/skills" ;;
  claude) root="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}" ;;
  *) echo "Usage: $0 [claude|codex]" >&2; exit 2 ;;
esac
skill="$root/instagram-follow-audit"
rm -f "$skill/SKILL.md" "$skill/scripts/compare.py"
rmdir "$skill/scripts" "$skill" 2>/dev/null || true

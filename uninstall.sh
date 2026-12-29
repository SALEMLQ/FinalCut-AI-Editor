#!/bin/bash
# FinalCut AI Editor uninstaller. Copyright © 2026 SALEM ALAWBATHANI. MIT License.
# Removes only what install.sh created. Libraries, projects, media, backups and Claude settings stay.
set -euo pipefail
: "${HOME:?HOME is not set}"
ROOT="$HOME/.local/share/salem-ai-editor"
SKILL="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/salem-ai-editor"
LAUNCHER="$HOME/.local/bin/sae"
KEEP="$HOME/Movies/FinalCut-AI-Editor/Skill-Backups"
YES=0
for a in "$@"; do case "$a" in --yes) YES=1;; *) echo "Usage: ./uninstall.sh [--yes]"; [ "$a" = --help ] && exit 0; exit 2;; esac; done
[ -f "$ROOT/install.json" ] || { echo "No installation made by install.sh was found. Nothing was removed."; exit 1; }

echo "This will remove:"
echo "  $SKILL"
echo "  $ROOT (Python environment and tools)"
echo "  $LAUNCHER"
echo "Your lessons file will be saved in $KEEP."
if [ "$YES" = 0 ]; then
  [ -t 0 ] || { echo "No terminal to ask in; run again with --yes" >&2; exit 1; }
  read -r -p "Continue? [y/N] " R; case "$R" in y|Y|yes) ;; *) echo "Cancelled."; exit 0;; esac
fi

if grep -q '"mcp": true' "$ROOT/install.json"; then
  C="$(command -v claude || true)"; [ -z "$C" ] && [ -x "$HOME/.local/bin/claude" ] && C="$HOME/.local/bin/claude"
  if [ -z "$C" ] || ! "$C" mcp remove --scope user finalcut-ai-editor >/dev/null 2>&1; then echo "Note: remove the MCP server yourself: claude mcp remove --scope user finalcut-ai-editor"; fi
fi
if [ -f "$SKILL/SKILL.md" ] && grep -q '^name: salem-ai-editor$' "$SKILL/SKILL.md"; then
  if [ -f "$SKILL/memory/lessons.md" ] && ! cmp -s "$SKILL/memory/lessons.md" "$SKILL/templates/lessons.md"; then
    mkdir -p "$KEEP"; cp -p "$SKILL/memory/lessons.md" "$KEEP/lessons-$(date +%Y%m%d-%H%M%S).md"; echo "Lessons saved in $KEEP"
  fi
  rm -rf "${SKILL:?}"
fi
if [ -f "$LAUNCHER" ] && grep -q salem-ai-editor "$LAUNCHER"; then rm -f "${LAUNCHER:?}"; fi
rm -rf "${ROOT:?}/venv" "${ROOT:?}/python"
for t in uv ffmpeg ffprobe sae-vision; do rm -f "${ROOT:?}/bin/$t"; done
rm -f "${ROOT:?}/install.json"
rmdir "${ROOT:?}/bin" "${ROOT:?}" 2>/dev/null || echo "Left in place because it holds other files: $ROOT"
echo "Removed. Libraries, projects, media and Claude settings were not touched."
echo "The speech model, if you downloaded it, stays in the shared Hugging Face cache (~/.cache/huggingface)."

#!/bin/bash
# Installs, updates and uninstalls in an isolated home folder that starts with none of the tools installed.
# Usage: tests/install_test.sh <new folder>      (downloads about 250 MB)
set -uo pipefail
cd "$(dirname "$0")/.."; H="${1:?new folder}"; [ ! -e "$H" ] || { echo "$H already exists"; exit 2; }
mkdir -p "$H/.claude/skills/other-skill" "$H/Movies/MyFilm.fcpbundle" "$H/.local/bin"; H="$(cd "$H" && pwd)"; X=0
echo '{"theme":"dark"}' > "$H/.claude/settings.json"; echo '{"mcpServers":{"mine":{"command":"x"}}}' > "$H/.claude.json"
echo other > "$H/.claude/skills/other-skill/SKILL.md"; echo 'export A=1' > "$H/.zshrc"; echo film > "$H/Movies/MyFilm.fcpbundle/data"
sums() { (cd "$H" && shasum .claude/settings.json .claude.json .claude/skills/other-skill/SKILL.md .zshrc Movies/MyFilm.fcpbundle/data); }
clean() { env -i HOME="$H" PATH=/usr/bin:/bin:/usr/sbin:/sbin TERM=dumb "$@"; }
check() { local n="$1"; shift; if "$@" >/dev/null 2>&1; then echo "PASS  $n"; else echo "FAIL  $n"; X=$((X+1)); fi; }
not() { ! "$@"; }
BEFORE="$(sums)"; SK="$H/.claude/skills/salem-ai-editor"; ROOT="$H/.local/share/salem-ai-editor"
check "refuses without a terminal or --yes" not clean ./install.sh </dev/null
check "nothing written after the refusal" test ! -e "$ROOT"
echo '#!/bin/sh' > "$H/.local/bin/sae"
check "refuses to replace another program's command" not clean ./install.sh --yes
rm "$H/.local/bin/sae"
T=$SECONDS; check "clean install" clean ./install.sh --yes; echo "      $((SECONDS-T)) s, $(du -sh "$ROOT" | cut -f1)"
check "command runs" clean "$H/.local/bin/sae" --version
check "MCP server is not registered by default" not grep -q finalcut "$H/.claude.json"
echo "- my own lesson" >> "$SK/memory/lessons.md"
T=$SECONDS; check "update over an existing install" clean ./install.sh --yes; echo "      $((SECONDS-T)) s"
check "lessons kept after the update" grep -q "my own lesson" "$SK/memory/lessons.md"
check "previous skill backed up" ls "$H"/Movies/FinalCut-AI-Editor/Skill-Backups/skill-*/SKILL.md
check "no process left running" not pgrep -f "$ROOT"
check "uninstall refuses without --yes" not clean ./uninstall.sh </dev/null
check "uninstall" clean ./uninstall.sh --yes
check "skill, tools and command removed" test ! -e "$SK" -a ! -e "$ROOT" -a ! -e "$H/.local/bin/sae"
check "lessons saved outside the skill" grep -rq "my own lesson" "$H/Movies/FinalCut-AI-Editor/Skill-Backups"
check "settings, other skills, shell profile and libraries unchanged" test "$BEFORE" = "$(sums)"
check "second uninstall removes nothing" not clean ./uninstall.sh --yes
echo "failed: $X"; [ "$X" = 0 ]

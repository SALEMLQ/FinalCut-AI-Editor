#!/bin/bash
# FinalCut AI Editor installer. Copyright © 2026 SALEM ALAWBATHANI. MIT License.
# User level only: no sudo, no background services, no shell profile or Claude settings changes.
set -euo pipefail
: "${HOME:?HOME is not set}"
VERSION="1.0.0"
SRC="$(cd "$(dirname "$0")" && pwd)"
ROOT="$HOME/.local/share/salem-ai-editor"
SKILL="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/salem-ai-editor"
LAUNCHER="$HOME/.local/bin/sae"
KEEP="$HOME/Movies/FinalCut-AI-Editor/Skill-Backups"
UV_URL="https://github.com/astral-sh/uv/releases/download/0.14.0/uv-aarch64-apple-darwin.tar.gz"
UV_SHA="9f29a3f22aff771cb5695eb5e3f77e359177e6d09ea0278b0aa3928ec6b63fb1"
FF_URL="https://ffmpeg.martin-riedl.de/download/macos/arm64/1795207104_9.1"
FFMPEG_SHA="1f66e9a690a7f1c9e60b012379f8869c11818d1797f45b21dbb2f2564ba61ae1"
FFPROBE_SHA="6ef2df5f575042923a28537ab37adf936f28bf3e7b85de23a1447ed447ec1dbd"

YES=0 CHECK=0 MODEL=0 MCP=0
usage() { cat <<U
Usage: ./install.sh [options]
  --check         check requirements only; install nothing
  --yes           do not ask for confirmation
  --with-model    also download the speech model for transcription (about 1.6 GB)
  --register-mcp  register the optional Hybrid Mode MCP server in Claude Code (user scope)
  --help          show this help
U
}
for a in "$@"; do case "$a" in
  --check) CHECK=1;; --yes) YES=1;; --with-model) MODEL=1;; --register-mcp) MCP=1;;
  --help|-h) usage; exit 0;; *) echo "Unknown option: $a" >&2; usage >&2; exit 2;;
esac; done

ok() { echo "  ✓ $*"; }
note() { echo "  • $*"; }
bad() { echo "  ✗ $*"; FAILED=1; }
die() { echo "Error: $*" >&2; exit 1; }
FAILED=0

echo "FinalCut AI Editor $VERSION — requirements"
[ "$(uname -s)" = Darwin ] || die "macOS only"
[ "$(id -u)" -ne 0 ] || die "do not run as root; the installation is per user"
OS="$(sw_vers -productVersion)"
if [ "${OS%%.*}" -ge 26 ]; then ok "macOS $OS (tested on 27.3.1)"; else bad "macOS $OS: 26.6 or later is needed (Final Cut Pro 13.0.1 requires it)"; fi
if [ "$(uname -m)" = arm64 ]; then ok "Apple Silicon"; else bad "Apple Silicon is needed (MLX does not run on Intel)"; fi

FCP=""
for n in "Final Cut Pro Creator Studio" "Final Cut Pro"; do
  [ -d "/Applications/$n.app" ] && { FCP="/Applications/$n.app"; break; }
done
if [ -z "$FCP" ]; then bad "Final Cut Pro is not in /Applications"
else
  V="$(/usr/libexec/PlistBuddy -c 'Print CFBundleShortVersionString' "$FCP/Contents/Info.plist")"
  if [ -x "$FCP/Contents/MacOS/fcptool" ]; then ok "Final Cut Pro $V (tested on 13.0.1)"
  else bad "Final Cut Pro $V has no fcptool: version 13 or later is needed"; fi
fi

CLAUDE="$(command -v claude || true)"
[ -z "$CLAUDE" ] && [ -x "$HOME/.local/bin/claude" ] && CLAUDE="$HOME/.local/bin/claude"
if [ -n "$CLAUDE" ]; then ok "Claude Code $("$CLAUDE" --version 2>/dev/null | head -1)"
elif [ -d "/Applications/Claude.app" ]; then ok "Claude Desktop (the claude command was not found)"
else bad "Claude Code or Claude Desktop is not installed"; fi
if xcrun --find swiftc >/dev/null 2>&1; then ok "Swift compiler"
else bad "Command Line Tools are missing. Run: xcode-select --install"; fi

UV="$(command -v uv || true)"; FFMPEG="$(command -v ffmpeg || true)"; FFPROBE="$(command -v ffprobe || true)"
[ -z "$UV" ] && [ -x "$ROOT/bin/uv" ] && UV="$ROOT/bin/uv"
if [ -z "$FFMPEG" ] || [ -z "$FFPROBE" ]; then
  if [ -x "$ROOT/bin/ffmpeg" ] && [ -x "$ROOT/bin/ffprobe" ]; then FFMPEG="$ROOT/bin/ffmpeg"; FFPROBE="$ROOT/bin/ffprobe"; else FFMPEG=""; FFPROBE=""; fi
fi
FREE="$(df -g "$HOME" | awk 'NR==2{print $4}')"; NEED=$((2 + MODEL * 2))
if [ "$FREE" -ge "$NEED" ]; then ok "Free space: ${FREE} GB"; else bad "Free space: ${FREE} GB; ${NEED} GB is needed"; fi
[ "$FAILED" = 0 ] || die "some requirements are missing; nothing was installed"
[ "$CHECK" = 0 ] || { echo "All requirements are met. Nothing was installed."; exit 0; }

echo; echo "This will:"
note "install the /salem-ai-editor skill in $SKILL"
[ -d "$SKILL" ] && note "back up the skill already there to $KEEP and keep its lessons"
note "create a private Python environment in $ROOT"
[ -n "$UV" ] || note "download uv 0.14.0 from github.com/astral-sh (15 MB, checksum verified)"
[ -n "$FFMPEG" ] || note "download FFmpeg 9.1 from ffmpeg.martin-riedl.de (57 MB, GPL build, checksum verified)"
note "add one command: $LAUNCHER"
[ "$MODEL" = 0 ] || note "download the speech model from huggingface.co (about 1.6 GB)"
[ "$MCP" = 0 ] || note "register the MCP server 'finalcut-ai-editor' in Claude Code"
if [ "$YES" = 0 ]; then
  [ -t 0 ] || die "no terminal to ask in; run again with --yes"
  read -r -p "Continue? [y/N] " R; case "$R" in y|Y|yes) ;; *) echo "Cancelled. Nothing was installed."; exit 0;; esac
fi
if [ -e "$LAUNCHER" ] && ! grep -q salem-ai-editor "$LAUNCHER"; then die "$LAUNCHER belongs to another program; nothing was installed"; fi

TMP="$(mktemp -d)"; trap 'rm -rf "${TMP:?}"' EXIT
fetch() { # url sha256 file
  curl -fsSL --proto '=https' --retry 2 -o "$3" "$1" || die "download failed: $1"
  [ "$(shasum -a 256 "$3" | cut -d' ' -f1)" = "$2" ] || die "checksum mismatch: $1"
}
mkdir -p "$ROOT/bin" "$HOME/.local/bin" "$(dirname "$SKILL")"

echo; echo "1/5 Tools"
if [ -z "$UV" ]; then
  fetch "$UV_URL" "$UV_SHA" "$TMP/uv.tgz"; mkdir "$TMP/uv"; tar -xzf "$TMP/uv.tgz" -C "$TMP/uv" --strip-components 1
  install -m 755 "$TMP/uv/uv" "$ROOT/bin/uv"; UV="$ROOT/bin/uv"
fi
if [ -z "$FFMPEG" ]; then
  fetch "$FF_URL/ffmpeg.zip" "$FFMPEG_SHA" "$TMP/ffmpeg.zip"; fetch "$FF_URL/ffprobe.zip" "$FFPROBE_SHA" "$TMP/ffprobe.zip"
  for t in ffmpeg ffprobe; do mkdir "$TMP/$t"; ditto -xk "$TMP/$t.zip" "$TMP/$t"; install -m 755 "$TMP/$t/$t" "$ROOT/bin/$t"; done
else # apps started from the Dock do not see Homebrew's PATH, so link what was found
  for t in "$FFMPEG" "$FFPROBE"; do [ "$t" = "$ROOT/bin/$(basename "$t")" ] || ln -sfn "$t" "$ROOT/bin/$(basename "$t")"; done
fi
ok "uv, ffmpeg, ffprobe"

echo "2/5 Python environment"
# A private uv leaves no cache behind; your own uv keeps using its own cache.
[ "$UV" = "$ROOT/bin/uv" ] && export UV_CACHE_DIR="$TMP/uv-cache"
export UV_PYTHON_INSTALL_DIR="$ROOT/python"
[ -x "$ROOT/venv/bin/python" ] || "$UV" venv -q --python 3.12 "$ROOT/venv"
"$UV" pip sync -q --python "$ROOT/venv/bin/python" --only-binary :all: --no-binary fcp-mcp "$SRC/requirements.lock"
ok "$("$ROOT/venv/bin/python" --version), $(du -sh "$ROOT/venv" | cut -f1 | tr -d ' ')"

echo "3/5 Vision helper"
xcrun swiftc -O "$SRC/skill/salem-ai-editor/scripts/vision.swift" -o "$TMP/sae-vision" 2>"$TMP/swift.log" || { cat "$TMP/swift.log" >&2; die "swiftc failed"; }
install -m 755 "$TMP/sae-vision" "$ROOT/bin/sae-vision"; ok "built on this Mac"

echo "4/5 Skill"
STAGE="$(mktemp -d "$(dirname "$SKILL")/.salem-ai-editor.XXXXXX")"
cp -R "$SRC/skill/salem-ai-editor/." "$STAGE/"; chmod 755 "$STAGE"
mkdir -p "$STAGE/memory"
if [ -f "$SKILL/memory/lessons.md" ]; then cp -p "$SKILL/memory/lessons.md" "$STAGE/memory/lessons.md"; else cp "$STAGE/templates/lessons.md" "$STAGE/memory/lessons.md"; fi
cat > "$STAGE/mcp-on-demand.json" <<J
{"mcpServers": {"finalcut-ai-editor": {"type": "stdio", "command": "$ROOT/venv/bin/fcp-mcp", "args": [], "env": {"PATH": "$ROOT/bin:/usr/bin:/bin:/usr/sbin:/sbin"}}}}
J
if [ -d "$SKILL" ]; then
  mkdir -p "$KEEP"; B="$KEEP/skill-$(date +%Y%m%d-%H%M%S)"; while [ -e "$B" ]; do B="$B-1"; done
  mv "$SKILL" "$B"; note "previous skill saved: $B"
fi
mv "$STAGE" "$SKILL"
cat > "$LAUNCHER" <<L
#!/bin/bash
# FinalCut AI Editor (salem-ai-editor) launcher
export SAE_HOME="$ROOT" PYTHONPATH="$SKILL/scripts" PYTHONDONTWRITEBYTECODE=1
exec "$ROOT/venv/bin/python" -m sae "\$@"
L
chmod 755 "$LAUNCHER"; ok "$SKILL"

HAD_MCP=false; grep -q '"mcp": true' "$ROOT/install.json" 2>/dev/null && HAD_MCP=true
manifest() { printf '{"version": "%s", "skill": "%s", "mcp": %s}\n' "$VERSION" "$SKILL" "$HAD_MCP" > "$ROOT/install.json"; }
manifest
if [ "$MCP" = 1 ] && [ "$HAD_MCP" = false ]; then
  [ -n "$CLAUDE" ] || die "the claude command is needed for --register-mcp; the skill itself is installed"
  "$CLAUDE" mcp add --scope user finalcut-ai-editor -- "$ROOT/venv/bin/fcp-mcp" >/dev/null || die "MCP registration failed; the skill itself is installed"
  HAD_MCP=true; manifest; ok "MCP server registered"
fi
[ "$MODEL" = 0 ] || "$LAUNCHER" model --download

echo "5/5 Verification"
"$LAUNCHER" doctor || die "verification failed"
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) note "$HOME/.local/bin is not in your PATH. The skill still works; to use sae in Terminal, add it yourself.";; esac
cat <<D

Installed. Open a new Claude Code session (or a local Code session in Claude Desktop) and type:
  /salem-ai-editor
Editing inside Final Cut Pro also needs Computer Use turned on. See INSTALL.md.
D

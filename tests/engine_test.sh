#!/bin/bash
# End-to-end engine test on synthetic footage, through Apple's fcptool. Never opens the Final Cut Pro interface.
# Usage: tests/engine_test.sh <empty work folder>     (needs an installed sae; the speech part needs the model)
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; W="${1:?work folder}"; mkdir -p "$W/foot" "$W/log"; W="$(cd "$W" && pwd)"
SAE="${SAE:-$HOME/.local/bin/sae}"; ROOT="$HOME/.local/share/salem-ai-editor"; FF="$ROOT/bin/ffmpeg"; F="$W/foot"; P=0; X=0
pass() { echo "PASS  $1"; P=$((P+1)); }
fail() { echo "FAIL  $1"; X=$((X+1)); }
t() { local n="$1"; shift; if "$@" >"$W/log/$n.txt" 2>&1; then pass "$n"; else fail "$n (see $W/log/$n.txt)"; fi; }
has() { if grep -q "$2" "$W/log/$1.txt" 2>/dev/null; then pass "$3"; else fail "$3"; fi; }
m() { local n="$1"; shift; if /usr/bin/time -l "$@" >"$W/log/$n.txt" 2>"$W/log/$n.err"; then
  pass "$n — $(awk '/ real /{r=$1} /maximum resident/{m=$1} /peak memory/{p=$1} END{v=(m>p?m:p); printf "%.1f s, peak %.2f GB", r, v/1073741824}' "$W/log/$n.err")"; else fail "$n (see $W/log/$n.err)"; fi; }

"$ROOT/venv/bin/python" "$HERE/scene.py" "$F" || exit 1
VOICE="$(say -v '?' | awk '/ar_/{print $1; exit}')"; [ -n "$VOICE" ] || { echo "No Arabic system voice; add one in System Settings"; exit 1; }
say -v "$VOICE" -o "$F/v1.aiff" "أهلا بكم، اليوم سنتحدث عن تصميم مكتب هادئ. [[slnc 1600]] أول عنصر هو الإضاءة، الضوء الناعم يريح العين. [[slnc 900]] لاحظوا هذا المصباح على الطاولة."
"$FF" -v error -y -loop 1 -i "$F/s1.png" -i "$F/v1.aiff" -r 25 -c:v libx264 -preset veryfast -pix_fmt yuv420p -c:a aac -ar 48000 -ac 2 -shortest "$F/A.mov" &
"$FF" -v error -y -loop 1 -t 6 -i "$F/s3.png" -vf "crop=1880:1040:20+8*sin(n):20+8*cos(n*1.3),scale=1920:1080" -r 25 -c:v libx264 -preset veryfast -pix_fmt yuv420p "$F/B.mov" & wait
"$FF" -v error -y -t 3 -i "$F/A.mov" -t 3 -i "$F/B.mov" -filter_complex "[0:v][1:v]concat=n=2:v=1[v]" -map "[v]" -c:v libx264 -preset veryfast -pix_fmt yuv420p "$F/C.mov"
shasum "$F/A.mov" "$F/B.mov" > "$W/source.sum"
m "analyze picture and sound" "$SAE" analyze "$F/A.mov" "$F/B.mov" "$F/C.mov" --project "$W/fast" --no-transcript &
t "synthesize sound effects" "$SAE" sfx "$W/sfx" &
t "track an object" "$SAE" track "$F/A.mov" 1 1 0.70 0.41 0.10 0.34 & wait
if "$ROOT/venv/bin/python" -c 'import json,sys; f={x["name"]:x["visual"]["scene_cuts"] for x in json.load(open(sys.argv[1]))["files"]}; print(f); assert len(f["C.mov"])==1 and abs(f["C.mov"][0]-3)<.3 and not f["A.mov"]' "$W/fast/analysis/analysis.json" >"$W/log/scenes.txt" 2>&1; then pass "scene change found at the right time, none invented"; else fail "scene detection"; fi
m "Arabic transcription" "$SAE" analyze "$F/A.mov" "$F/B.mov" --project "$W/q" --language ar
if grep -q "المصباح" "$W/q/analysis/report.md" && grep -q "الإضاءة" "$W/q/analysis/report.md"; then pass "Arabic words recognised"; else fail "Arabic words recognised"; fi
t "draft a paper edit with captions" "$SAE" draft "$W/q/analysis/analysis.json" --name "Demo" --subtitles -o "$W/q/plan.json"
"$ROOT/venv/bin/python" - "$W/q/plan.json" "$F/B.mov" <<'Y'
import json,sys
p=json.load(open(sys.argv[1])); d=sum(c["out"]-c["in"] for c in p["primary"])
p["titles"].append({"text":"مكتب هادئ","at":.6,"duration":2,"preset":"title","y":18})
p["connected"].append({"src":sys.argv[2],"in":1,"at":3,"duration":1.6,"lane":1,"only":"video"})
p["primary"][0]["color"]={"exposure":8,"saturation":6}; p["primary"][0]["audio"]["gain_db"]=2
json.dump(p,open(sys.argv[1],"w"),ensure_ascii=False)
Y
if "$SAE" build "$W/q/plan.json" >"$W/log/lock.txt" 2>&1; then fail "FCPXML refused without approval"; else has lock "fcpxml-approved" "FCPXML refused without approval"; fi
m "build FCPXML" "$SAE" build "$W/q/plan.json" --fcpxml-approved
X1="$W/q/Demo.fcpxml"
t "quality check" "$SAE" qc "$W/q/plan.json" "$X1" &
m "FCPXML round trip through Final Cut Pro" "$SAE" test "$X1" &
t "layered preview" "$SAE" look "$X1" & wait
t "suggest vertical clips" "$SAE" reels "$W/q/plan.json" --count 1
if [ -f "$W/q/reel_1.json" ]; then t "build a vertical project" "$SAE" build "$W/q/reel_1.json" --fcpxml-approved; else fail "vertical plan written"; fi
t "import into a new library" "$SAE" import "$X1" --library "$W/Test.fcpbundle" --fcpxml-approved
t "back up the library" "$SAE" backup "$W/Test.fcpbundle"
t "read back" "$SAE" readback "$W/Test.fcpbundle" -o "$W/first.fcpxml"
t "read back and compare" "$SAE" readback "$W/Test.fcpbundle" --before "$W/first.fcpxml"
has "read back and compare" "مطابق" "unchanged project reported as identical"
if grep -q "مكتب هادئ" "$W/first.fcpxml"; then pass "Arabic title intact in the library"; else fail "Arabic title intact in the library"; fi
if shasum -c "$W/source.sum" >/dev/null 2>&1; then pass "source footage unchanged"; else fail "source footage unchanged"; fi
echo "failed: $X"
[ "$X" = 0 ] && ! grep -rq "Traceback" "$W/log"

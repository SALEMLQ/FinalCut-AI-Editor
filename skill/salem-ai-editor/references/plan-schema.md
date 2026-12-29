# plan.json (Hybrid Mode)
All times are in seconds. `at` is on the timeline; `in`/`out` are inside the source file. Edit the file, then run `sae build`.
```json
{ "project": "Name", "event": "FinalCut AI Editor", "style": "youtube", "analysis": "/…/analysis.json",
  "format": {"width": 1920, "height": 1080, "fps": 25},
  "primary": [
    {"src": "/…/A.mov", "in": 1.2, "out": 8.4, "role": "dialogue", "name": "…", "keywords": ["dialogue"],
     "j_cut": 0.2, "l_cut": 0.3, "transition_out": 0.6, "conform": "fill", "focus_x": 0.62, "focus_track": [[0, 0.5], [2, 0.6]],
     "scale": 1.12, "position": [0, 0], "rotation": 0, "moves": [{"t": 0, "scale": 1, "position": [0, 0]}, {"t": 5, "scale": 1.06}],
     "stabilize": true, "color": {"exposure": 12, "midtones_warmth": -5},
     "audio": {"gain_db": 3, "fade_in": 0.04, "fade_out": 0.06, "voice_isolation": 40, "eq": "voice_enhance", "hum": 50}},
    {"gap": 0.8} ],
  "connected": [
    {"src": "/…/B.mov", "in": 2, "at": 14.0, "duration": 3, "lane": 1, "only": "video"},
    {"src": "/…/music.wav", "at": 0, "lane": -2, "only": "audio", "role": "music.music-1", "to_end": true, "duck": true, "duck_db": 9, "audio": {"gain_db": -14, "fade_in": 1.5, "fade_out": 2.5}}],
  "titles": [{"text": "سطر أول\nسطر ثانٍ", "at": 1, "duration": 2.6, "preset": "title", "x": 0, "y": 18, "size": 92, "face": "Semi Bold", "color": "#F5F5F7", "rise": 1.2}],
  "highlights": [{"at": 12.6, "duration": 3.2, "box": [0.71, 0.41, 0.08, 0.34], "track": [[0, 0.71, 0.41, 0.08, 0.34]], "zoom": 1.1, "dim": 0.25}],
  "markers": [{"at": 0, "text": "Intro", "kind": "chapter"}, {"at": 9, "text": "Review", "kind": "todo"}] }
```
- `position` and `x`/`y` are percentages of the frame **height**; positive is right/up. `position` in `moves` uses the clip's own time.
- Lanes: B-roll 1 · dim 2 · frame 3 · titles 5 · captions 8 · effects −1 · music −2.
- A highlight must fall entirely inside one primary clip.
- `sae draft --subtitles` turns speech into titles. After any change to the cut, retime `at` for every later element.

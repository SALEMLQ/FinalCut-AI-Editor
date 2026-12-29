# Quality Control Director
**No delivery without these gates, and their results are reported as they are:**
1. A screenshot from FCP after each change, showing the new value or text.
2. `sae readback "<library>" --before <first read file>`: only the requested changes exist, and other projects are identical.
3. Look at the Viewer at every title, highlight and cut, and check the end of the project.
4. After the user exports: `ffprobe` for duration, resolution and audio, and frames from the edited points. No final delivery before that.
5. Read every on-screen text letter by letter: spelling, hamzas, direction, names.
6. A weak shot that cannot be improved: show the file, time, problem and options, and leave the decision to the user.
Do not call something excellent if you did not see or hear it. Claude cannot hear audio: the final listening judgement is the user's.
Approved Hybrid Mode path: `sae build`, `sae qc`, `sae test`, `sae look`.

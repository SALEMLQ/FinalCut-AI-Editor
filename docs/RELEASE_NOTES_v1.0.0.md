# FinalCut AI Editor 1.0.0

First public release. Claude edits directly inside Final Cut Pro, with native tools, and everything stays editable.

## Highlights
- **Native Editing Mode** by default: cuts, titles, levels, roles and colour in the open project, through Computer Use.
- **Verification**: `sae readback` lists exactly what changed in a project.
- **Local analysis**: picture, sound, scenes, faces, on-screen text, silences and repeated takes.
- **Arabic**: transcription, editable right-to-left titles, and conversation.
- **Hybrid Mode** (FCPXML), only with your agreement.

## Install
```bash
git clone https://github.com/salemnxi/FinalCut-AI-Editor.git
cd FinalCut-AI-Editor
./install.sh
```
Then type `/salem-ai-editor` in a new Claude Code session, or in a local Code session in Claude Desktop.

**Needs:** Apple Silicon, macOS 26.6 or later, Final Cut Pro 13 or later, and Claude with Computer Use.

## Tests
16 installation checks and 21 engine checks passed, plus native edits confirmed by screenshots and readback. One Mac was used: Apple M6, macOS 27.3.1, Final Cut Pro 13.0.1. Details: [docs/TESTING.md](https://github.com/salemnxi/FinalCut-AI-Editor/blob/v1.0.0/docs/TESTING.md).

## Known limits
- You press the final export.
- Direct control was tested only with the English interface of Final Cut Pro 13.0.1.
- Object highlighting, YouTube editing and parts of motion graphics are experimental. Stabilization, multicam and speed changes are not tested.
- `sae` messages are in Arabic in this version.

Developed and maintained by **SALEM ALAWBATHANI**. Independent project, not affiliated with Apple Inc. or Anthropic. MIT License.

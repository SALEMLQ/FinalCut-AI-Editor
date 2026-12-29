# FinalCut AI Editor

**English** · [العربية](README.ar.md)

AI-powered professional video editing for Claude Code. You describe the edit; Claude performs it **inside the Final Cut Pro interface**, with Final Cut Pro's own tools, and every cut, title, colour slider and audio level stays editable.

Version 1.0.0 · macOS · MIT License · Developed and maintained by **SALEM ALAWBATHANI**

![An Arabic title changed directly in Final Cut Pro](docs/images/native-arabic-title.jpg)

*A real session: the title text was changed by the skill in the Inspector of an open project. The footage is synthetic.*

## Why it is different

- **Native Editing Mode by default.** Claude works in the open project through Computer Use. It does not hand you a rendered video or a generated file to import.
- **Checks its own work.** After editing, `sae readback` reads a temporary copy of the library and lists exactly what changed, and what did not.
- **Local.** Analysis, transcription and vision run on your Mac. No footage is uploaded by this project's tools. (Claude itself is a cloud service: see [Permissions and risks](#permissions-and-risks).)
- **Arabic is a first-class language**, in speech, titles and conversation.

## What works today

**Completed and tested** means it was run on the versions listed under [Requirements](#requirements), with results in [docs/TESTING.md](docs/TESTING.md).

| Feature | Status | Notes |
|---|---|---|
| Native Final Cut Pro editing | Completed and tested | Cutting, reordering, trimming, roll edits, titles, volume, roles, colour |
| Claude Code integration | Completed and tested | `/salem-ai-editor`, or simply ask for an edit |
| Computer Use integration | Completed and tested | Background control, or full-screen control when you allow it |
| Intelligent video analysis | Completed and tested | Exposure, sharpness, shake, faces, objects, on-screen text, loudness, noise |
| Automatic scene detection | Completed and tested | Hard cuts only; checked on synthetic footage |
| Smart cutting and trimming | Completed and tested | Silence, repeated takes, a paper edit with timecodes |
| Colour correction | Completed and tested | Native Color Adjustments sliders |
| Sound design | Completed and tested | Native levels and roles, locally synthesized effects, music ducking |
| Arabic transcription | Completed and tested | Whisper large-v3-turbo on Apple Silicon; optional 1.6 GB model |
| Arabic RTL support | Completed and tested | Editable native titles with joined letters and correct direction |
| Reels and Shorts editing | Completed and tested | One 48-second vertical reel edited natively, then exported by its owner |
| FCPXML hybrid workflow | Completed and tested | Off until you approve it |
| Quality control | Completed and tested | Before and after comparison, exported file checks |
| Motion graphics | Partly experimental | Titles and scale changes work natively; keyframes were tested only through Hybrid Mode |
| Object highlighting | Experimental | Works through Hybrid Mode; not yet performed natively. Tracking runs, but was not tested on real moving footage |
| Cinematic storytelling | Experimental | Editorial guidance for Claude. Quality depends on the footage and needs your judgement |
| YouTube editing | Experimental | Style, chapters and 16:9 guidance exist; no full-length video has been edited yet |
| Stabilization, multicam, speed changes | Planned | Not tested |

![Native colour sliders](docs/images/native-color.jpg)

*Saturation dragged from 0 to 14 in the native Color Adjustments panel, then confirmed by readback.*

## Requirements

| | Needed | Tested on |
|---|---|---|
| Mac | Apple Silicon | Apple M6, 24 GB |
| macOS | 26.6 or later (required by Final Cut Pro 13.0.1) | 27.3.1 |
| Final Cut Pro | 13 or later, installed in `/Applications` | 13.0.1, English interface |
| Claude | Claude Code, or Claude Desktop with local Code sessions, on a plan with Computer Use | Claude Code 2.1.358, Claude Desktop 20.3155.2 |
| Apple Command Line Tools | `xcode-select --install` | |
| Free space | About 0.9 GB, plus 1.6 GB for the optional speech model | |

## Install

```bash
git clone https://github.com/salemnxi/FinalCut-AI-Editor.git
cd FinalCut-AI-Editor
./install.sh
```

The installer checks your system, shows everything it is about to do, and asks before starting. It needs no `sudo`, does not edit your shell profile or Claude settings, and keeps an existing copy of the skill as a backup. Options, manual checks and uninstalling are in [INSTALL.md](INSTALL.md).

## Use

Open a new Claude Code session and type `/salem-ai-editor`, or just ask:

```text
Open my library "Travel" and cut the silences from the project "Day 1".
Make a 30-second vertical reel from ~/Movies/interview.mov with Arabic titles.
Change the second title to "مساحة هادئة" and lower the music by 3 dB.
Check the exported file on my Desktop before I publish it.
```

Claude asks for access to Final Cut Pro, backs up the library, duplicates the project and edits the duplicate. **You press the final export yourself** (File › Share); Claude then checks the file.

### From Claude Desktop

1. Install as above. The skill is shared by Claude Code and Claude Desktop.
2. In Claude Desktop, open the Code tab and start a **local** session. Cloud sessions cannot reach your Mac or Final Cut Pro.
3. Turn on Computer Use when asked, and grant the macOS permissions.
4. Type `/salem-ai-editor` and describe the edit.

### Command line

`sae` runs the local tools without Claude: `sae doctor`, `sae analyze`, `sae backup`, `sae readback`, `sae sfx` and others. See `sae --help`. Its messages are in Arabic in this version.

## Native Editing Mode and Hybrid Mode

| | Native Editing Mode (default) | Hybrid Mode (optional) |
|---|---|---|
| How | Computer Use inside the open project | Builds an FCPXML project and imports it |
| Best for | Real edits, changes to an existing project | A fast first assembly of a long timeline |
| Result | Editable project | Editable **new** project; never changes an existing one |
| Approval | Computer Use access each session | Your explicit agreement for each job |

In Hybrid Mode, `sae build` and `sae import` refuse to run until you agree. Files are validated by Apple's own `fcptool`.

![Object highlighting](docs/images/object-highlight.jpg)

*A highlight frame and dimming layer built through Hybrid Mode as separate, editable clips.*

## Arabic support

- Transcription with word timings, and Arabic captions made from them.
- Native titles that keep letters joined; no text is burned into images.
- Replies and reports in Arabic when you write in Arabic.
- Transcription can mishear names, numbers and dialects. Read every on-screen text before publishing.

## Permissions and risks

| Permission | Why | Risk |
|---|---|---|
| Computer Use for Final Cut Pro, **approved by you in each session** | To click and type in the app | Claude can make a wrong edit. It works on a duplicate, after a backup |
| Screen Recording and Accessibility (macOS) | Needed by Computer Use | Screenshots of the approved app are sent to Claude, including names and pictures visible in it. Close private projects first |
| Full-screen control (optional) | Faster work on large projects | Takes your mouse and keyboard until released. Leave it off if you are unsure |
| Reading your footage | Local analysis | Contact sheets and transcripts that Claude opens are sent to Claude |

The project never re-signs or patches Final Cut Pro, never disables macOS protections, and runs nothing in the background. See [SECURITY.md](SECURITY.md).

## Known limits

- Final export must be pressed by you: Computer Use refuses the Share menu.
- Claude cannot hear. Judge the sound yourself.
- Direct control was tested only with the English interface of Final Cut Pro 13.0.1. A new version may need new steps.
- Editing through the interface is slower than a person on simple cuts, and uses your Claude plan.
- `sae` cannot confirm Stabilization, because `fcptool` does not return it.
- Intel Macs are not supported.

## Performance

Measured on an Apple M6 with 24 GB, on 1080p25 synthetic footage. The table shows the largest process, not the whole system.

| Task | Time | Peak memory |
|---|---|---|
| Picture and sound analysis, 3 clips, 29 s in total | 5.7 s | 0.13 GB |
| Arabic transcription and analysis, 17 s of speech and a 6 s clip | 9.4 s | 2.46 GB |
| Build and validate FCPXML | 2.8 s | 0.23 GB |
| FCPXML round trip through Final Cut Pro | 8.7 s | 0.52 GB |

Each command exits when it is done. Installed size is 848 MB; leaving out PyTorch, which is not used at run time, saves about 540 MB.

## Roadmap

- English messages in the `sae` command
- Native keyframes, highlighting and tracking on real footage
- Stabilization, retiming and multicam recipes
- A complete YouTube edit as a documented test
- Final Cut Pro interfaces in other languages
- A lighter optional speech model

## Developer and ownership

Developed and maintained by **SALEM ALAWBATHANI**. Copyright © 2026 SALEM ALAWBATHANI, released under the [MIT License](LICENSE). This copyright covers the original parts of the project only; other components belong to their authors and are credited in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

This is an independent project. It is not affiliated with, endorsed by or sponsored by Apple Inc. or Anthropic. Final Cut Pro, macOS and Apple Silicon are trademarks of Apple Inc. Claude is a trademark of Anthropic.

[Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md) · [Test report](docs/TESTING.md)

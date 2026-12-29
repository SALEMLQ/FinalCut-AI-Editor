# Test report — version 1.0.0

29 December 2026 · Apple M6, 24 GB · macOS 27.3.1 · Final Cut Pro 13.0.1 (English interface) · Claude Code 2.1.358 · Claude Desktop 20.3155.2

One Mac was used for everything below. Footage in the automated tests is synthetic.

## 1. Installation — automated, `tests/install_test.sh`: 16 of 16 passed

Run in an isolated home folder with only macOS system tools in the PATH.

- Clean install in 33 s, 848 MB. Update over an existing install in 8 s.
- Refuses to run without confirmation, and refuses to replace another program's `sae` command.
- Lessons survive the update; the previous skill is backed up.
- No process stays running. No MCP server is registered by default.
- After uninstalling, the settings file, another skill, the shell profile, the Claude configuration and a library folder were byte-for-byte unchanged.

An isolated home folder is not a new Mac: the operating system, Final Cut Pro and Command Line Tools were already there.

## 2. Engine — automated, `tests/engine_test.sh`: 21 of 21 passed

Analysis, scene change at the right time, Arabic transcription, paper edit with captions, sound effects, tracking, FCPXML refused without approval, FCPXML build and round trip through Apple's `fcptool`, vertical project, import, backup, readback, Arabic title intact, source footage unchanged. `tests/test_readback.py`: 2 of 2 passed.

Tracking was checked only for running correctly on a still subject. Arabic speech came from a system voice; the reel below used a real speaker.

## 3. Inside Final Cut Pro — by Claude, through Computer Use

**With this packaged version, on a duplicate of a demo project:**

| Action | Confirmed by screenshot | Confirmed by readback |
|---|---|---|
| Duplicate the project | Yes | Yes |
| Change an Arabic title | Yes | Yes |
| Lower a clip by 1 dB | No | Yes, 5.3 dB to 4.3 dB |
| Raise saturation to 14 | Yes | Yes |

Those three edits were the only differences, and the three existing projects in the library were identical.

**With the development version the same day, using the same control recipes:** a 48-second vertical reel was created and edited natively: 17 clips cut and reordered, 13 Arabic titles, 18 sound effects, music, roles, levels, an adjustment clip and a roll edit. The project owner pressed the export. The exported file was checked: 1080×1920, 24 fps, 1155 frames, ProRes 422, −16.1 LUFS, −1.3 dBTP, no black or frozen frames, complete Arabic speech. A first export had cut the last word by 5 frames; it was corrected and exported again. That footage is private and is not published.

## 4. Claude

| Test | Result |
|---|---|
| Packaged skill called by name in a new Claude Code session | Passed. A temporary copy with another name was used, so as not to replace the installed skill |
| It stated the default mode, the FCPXML rule and the export rule correctly | Passed |
| Claude Desktop, local session | The development version ran there, from the same skill folder. The packaged version has not been called by name there yet |

## 5. Not tested

- A second Mac, other macOS or Final Cut Pro versions, other interface languages.
- The full 1.6 GB model download by the packaged version. Its download step was tested with one small file from the same source; transcription used a model already on the Mac.
- `--register-mcp`. The optional server itself starts and lists its 19 tools.
- Stabilization, multicam, speed changes, native keyframes, native highlighting, and tracking of a moving subject.
- A complete YouTube-length edit.

# Controlling Final Cut Pro directly: proven recipes
Source: real sessions on FCP 13.0.1, macOS 27.3, English interface, 29 December 2026. Other versions or interface languages may differ: confirm with a screenshot. Add new discoveries to `memory/lessons.md`.

## Connection
- Bundle id `com.apple.FinalCutApp`. The app may be named `Final Cut Pro.app` or `Final Cut Pro Creator Studio.app`.
- Use the background `app_*` tools. The main window is titled "Final Cut Pro"; ignore Background Tasks and OSC Overlay.
- Minimized window: `app_bring_to_current_space`, then a new screenshot, because coordinates change.
- Never reuse coordinates from an earlier session. Take them from the latest screenshot or `app_ax_find`.
- Full-screen control fails while the user is moving the mouse. Go back to background control instead of retrying.

## Recipes that worked in the background
| Task | How |
|---|---|
| Open a project | Expand the library triangle, select it, double-click the project in the browser, then View › Zoom to Fit |
| Select a clip or title | **Index** button at the lower left, then click its row. This selects it, moves the playhead to its start and shows its position |
| Move the playhead | **Window › Go To › Timeline first**, then Mark › Next/Previous › Frame, Edit or Marker. Edit also stops at the edges of titles and connected clips |
| Title text | Select it from Index, Text tab in the Inspector, then `app_type` with `mode: replace` and `overwrite_existing` on the Text box |
| See a title | Step at least 6 frames in; it is transparent on its first frame |
| Volume | Select the clip, Modify › Adjust Volume › Up/Down (1 dB per press), and read the value in the Audio tab |
| Colour | Select the clip, Color tab, **drag** the slider. On Exposure, 9 points were about 25 units; drag, read, correct |
| Trim | Select the clip, place the playhead, **confirm the timecode with a screenshot**, then Trim › Trim End. What follows ripples |
| Undo | Edit › Undo |

## Failed in the background: do not try
- Timeline keyboard shortcuts, arrows included.
- Clicking the time ruler, or typing a timecode in the timecode display.
- Typing a number in the colour fields.
- Context menus and pop-up menus: use the menu bar.
- `File › Share`: refused by the control tool. Do not work around it with a script or another button; ask the user to export.

## Present in the menus, not tested yet
Try on the duplicate, verify with a screenshot, then record what works:
- Project: File › New, File › Import, Edit › Snapshot Project.
- Editing: Trim › Blade / Trim Start / Extend Edit / Nudge; Edit › Insert / Append to Storyline / Overwrite / Connect to Primary Storyline / Replace with Gap.
- Titles and motion: Edit › Connect Title / Insert Generator / Generate Captions; Find and Replace Title Text; Modify › Add Magnetic Mask.
- Colour: Edit › Add Color Board; Modify › Balance Color / Match Color.
- Sound: Modify › Adjust Volume › Absolute / Relative, Enhance Audio, Match Audio; Voice Isolation in the Inspector.
- Pacing and transitions: Modify › Retime / Change Duration; Edit › Add Cross Dissolve; Smart Conform for vertical.
- Stabilization and Rolling Shutter: two checkboxes in the Video tab.

## Traps
- A menu command answers "Pressed" even when nothing happened. The screenshot is the proof, not the answer.
- Trimming clips does not shorten connected music: a black tail of that length remains. Check the end of the project after cutting.
- Selecting a clip from Index can outline its connected items with a dashed line; check the selection duration above the timeline.
- `fcptool` cannot read an open library. Use `sae readback`, which reads a temporary copy and deletes it.

## Full-screen control
Much faster than the background for larger projects. Ask with `request_full_control` (also needed for save and import dialogs), run steps with `computer_batch`, then `release_full_control`.
- **Keyboard:** shortcuts are refused under an Arabic layout. Press `ctrl+space` for ABC, switch back at the end and check with `defaults read com.apple.HIToolbox AppleSelectedInputSources`. Typing Arabic text works under ABC.
- **Focus:** `cmd+2` before every timeline shortcut. `cmd+shift+a` deselects.
- **Move the playhead:** `ctrl+p`, digits (SSFF), Return. **Duration of an item:** select it from Index, `cmd+2`, `ctrl+d`, digits, Return.
- **Cut from source:** select the clip in the browser, `ctrl+p` to the start then `i`, `ctrl+p` to the last frame then `o`, then `e`. Frame accurate.
- **Place an effect or music:** move the playhead in the timeline, click the clip in the browser, `q`.
- **Copy a styled title:** select it, Edit › Copy from the menu, then `alt+v` at each position. Paste Attributes is not reliable.
- **Change a two-line title and keep each line's style:** click the end of the text, Return, type the new small line; triple-click the old small line, Backspace; triple-click the first line, type the new one, Return. Do not use `cmd+Down` in the text: it moves the selection to another clip.
- **Batch changes:** search in Index, click the first, `shift`-click the last, then double-click the Volume, Transform or title parameter field. Do not click a selected row again: that starts renaming.
- **Roles:** `ctrl+alt+m` music, `ctrl+alt+e` effects.
- **Roll edit:** tool `t`, zoom with `cmd+=`, click the edit in the primary storyline, `,` or `.`, then `a`. The `\` key may select a title edge instead.
- **New vertical project:** the default is 720×1280; choose 1080×1920.

### Confirmed traps
- `Adjust Audio Fades › Apply Fades` puts half a second on both ends of **every** clip and eats words. Do not use it on cut speech; Remove Fades undoes it.
- The Custom title template: its Out animation starts about 54 frames in, not at the end of the title. Set Out Opacity to 100 and Out Blur to 0, and end the title on the cut. In Unit Size = Line keeps Arabic letters joined.
- `cmd+alt+x` also removes Transform, from everything selected.
- Check every title near its **end**, not only in its middle, and review fades with `sae readback -o`.

## Confirmed 30 December 2026
- Library: File › New › Library and File › New › Project work in the background; choose pop-up values with `app_type` on the pop-up. The import window's folder list needs full-screen control.
- Browser list view: click the Start column, not the name (a click on the name starts renaming), wait after scrolling (the list bounces), then `e` to append.
- A font copied to `~/Library/Fonts` was not visible to apps until registered with CTFontManagerRegisterFontURLs (persistent); FCP must be relaunched after that.
- Basic Title for the channel: IBM Plex Sans Arabic Medium 46, right aligned, X 840, Y 410, colour 9CA7C1 (Face › Color › RGB sliders › Hex).
- Never let two render processes write the same file; decode every clip fully before importing.
- Many clips to a new project in the background: import the folder (it becomes a keyword collection), select one row, Edit › Select All, then **drag** the selection by a clip icon to the empty timeline. Append to Storyline added only the first clip there. Copy and Paste menu items are refused.
- Connect at an exact place: Window › Go To › Timeline, Mark › Go To › Beginning (then Mark › Next › Edit), click the clip in the browser, Edit › Connect to Primary Storyline. Do not position with an Index row right after scrolling: the list moves and another row is selected.
- Connected audio one frame longer than the picture leaves a black last frame: Trim › Nudge Left fixes it.
- Attaching audio from the browser: select the row by its **Start** cell. A click on the row's icon can count as a double-click and append the clip to the storyline end; a click on the name keeps the old selection. If the pointer is over the timeline, Connect uses the skimmer, not the playhead: turn View › Skimming off first, then back on. Check the item count and total length after each Connect.

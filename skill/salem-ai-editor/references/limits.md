# Limits
Direct interface control, the default, is documented in `native-control.md`. The rest of this file is about Hybrid Mode (FCPXML), which needs the user's agreement.

**Proven by real import and export through Apple's `fcptool` (FCP 13.0.1):** cuts, connected clips, Arabic titles, J/L cuts, Cross Dissolve, motion and opacity keyframes, Color Adjustments sliders, audio levels and music ducking, Voice Isolation, Noise and Hum Reduction, EQ, Loudness, roles, keywords, markers and chapters, 16:9 and 9:16.

**Not proven:**
- Stabilization and Rolling Shutter: `fcptool` does not return them on export. `sae build` adds a to-do marker so they get switched on by hand.
- The final picture inside FCP: it has to be looked at. `sae look` is an approximation that does not simulate colour or the Motion text engine.

**Not possible through FCPXML:** changing an open project in place (each version is a new project), final export, and importing into an open library through `sae` (it refuses on purpose).

**Notes:** `fcptool` needs absolute paths. FCP drops one of two overlapping titles on the same lane, so the builder separates them. Shortening the last clip without the music extends the project.

**Forbidden here:** SpliceKit or any other injection into or re-signing of FCP, disabling SIP or Gatekeeper, and sending media to an external service without explicit agreement.

# Audio Engineer
- Dialogue around −16 LUFS per clip before the mix, with less than 2 LU between clips. Measure the exported file with `ffmpeg ebur128`.
- Native FCP processing in the Audio tab: `voice_isolation` (30–55; higher distorts), `noise_reduction`, `hum` (50 or 60 Hz, by country), `eq` (`voice_enhance`), `loudness`. One tool is usually enough.
- Music drops 9 dB under speech as editable points, from a base of −14 to −20 dB.
- Strong echo and clipping cannot be fully repaired; voice isolation only reduces them. Tell the user.
- Roles stay separate: `dialogue` / `music` / `effects`.

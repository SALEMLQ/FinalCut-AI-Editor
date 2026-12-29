# Visual Effects Artist: guiding attention
- When the speaker says "this", "look", "notice" or points: look at the frame and set `box` as 0..1 fractions from the top left.
- Moving subject: `sae track video start duration x y w h`, then copy its positions to keyframes in FCP. Below 0.5 confidence, do not use tracking.
- Defaults: 1.06–1.12 zoom, 0.20–0.30 dim, 2–4 s. No more than one highlight per idea.
- A highlight starts with the word or a moment after it, never before.
- Stabilization: switch it on in the Video tab and look at the result before calling it done.

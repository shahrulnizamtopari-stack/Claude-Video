---
name: 3d-styles
description: Library of 73 ready-made real-3D (Three.js) animation styles with their own small render engine, for looks the house styles don't cover - size and money comparisons (giant cubes in a city, planets or statues lined up by size), 3D crime-scene and vault reconstructions, car and motorsport crash replays, aircraft incidents, refinery / cable / microchip / motor cutaways, bridges, ancient buildings, human anatomy and cells, black holes and spacecraft, falling dominoes, and minimal product objects. Use whenever the user says "3d-styles", "style 3D library", names a style id from the catalogue (e.g. "wealth-scale-skyscraper", "fern-3d-crime-room"), or asks for a 3D animation of a kind listed here. For the user's own house looks use explainer-style (default 3D explainer), bongkar-style (teardown of one object), map-animation, globe-merah or map-shorts-malay instead.
---

# 3D styles library

73 Three.js styles, each a working 20-24 s demo film, copied from
[doorlessai/explainer-video](https://github.com/doorlessai/explainer-video) (MIT, commit `54a75ec`; keep `LICENSE`).
Only styles with real 3D were kept, and the upstream sponsor promotion was removed. Don't add it back.

- `references/catalogue.md`: every style by topic, what it suits, and which preview sheet shows it
- `references/previews/group1..9.jpg`: one 9:16 frame of each style. **Look at the sheet before recommending a style.**
- `references/director-playbook.md`, `retention-hooks.md`, `dual-aspect-qa.md`: upstream guidance on staging, hooks and layout
- `engine/`: `core/` (runtime, render, audio) and `styles/<id>/` (`STYLE.md`, `style.json`, `demo/index.html`)

## Setup (once per new container)

```bash
E=.claude/skills/3d-styles/engine
npm --prefix $E ci --ignore-scripts      # three + playwright-core
pip install -q numpy scipy pillow        # audio mix and layout check
```

It needs `ffmpeg` and Chrome/Chromium, which it finds by itself (or set `CHROME_PATH`).

## Making a video

House rules from `CLAUDE.md` still apply: casual Malay, 9:16, and the approval stops
(storyboard, wait; 540x960 preview, wait; then the 1080x1920 final).

1. **Pick.** Offer 2-3 styles from the catalogue and show their preview sheet. If a house skill already covers the topic, say so.
2. **Read** that style's `STYLE.md` and all of its `demo/index.html`. The demo is the quality bar and the starting code.
3. **Storyboard** timed to the user's voiceover. Verify facts and numbers; the demo's names and figures are fictional or
   English examples, so replace every one of them.
4. **Build** in `<topic>-video/index.html` at the repo root, starting from a copy of the demo. The engine's server resolves
   `/core/...` and `/node_modules/three/...` for a project in any folder. Don't edit the demos in place.
   - The picture is a pure function of `t`: no `Math.random()` or `Date.now()`; use `createRng(seed)`.
   - Draw text with `st.drawText` / `st.drawChip` so the layout check can see it.
   - Set `duration` to the length of the voiceover. Sound cues go in `events: [{ t, sfx, gain }]`.
   - Draw captions only when `new URLSearchParams(location.search).get("captions") !== "0"`, so a clean plate can be
     rendered from `"<project>/index.html?captions=0"` and captions composited later (explainer-style §5 step 4).
5. **Check, preview, render:**

```bash
node $E/core/render/readcheck.mjs <topic>-video --aspect 9:16
node $E/core/render/render-video.mjs <topic>-video --aspect 9:16 --scale 0.5 --fps 15 --out <topic>-video/renders/preview.mp4
node $E/core/build-film.mjs <topic>-video --aspect 9:16 --voice <vo.wav> --out <topic>-video/renders/final.mp4
```

`build-film` runs the check, mixes voice + effects + ducked music to -14 LUFS, then renders. A bare style id works as the
target too, to render a demo. Add `<topic>-video/renders/` to `.gitignore`.

## Voice

- Use the user's own recording with `--voice`. This flag is a local addition; upstream only had synthetic voices.
- Without `--voice`, the film has music and effects only.
- `--tts` reads `meta.narration` with a synthetic voice; set `meta.lang` to `ms` or `ms-female` for Malay. It needs
  `pip install edge-tts` and sends the script text to Microsoft, so only use it if the user asks. If the service can't be
  reached the engine falls back to a silent track, so listen before delivering. Not tested here.

## Good to know

- Rendering is CPU-only in the cloud container and slow: a 3 s test at 1080x1920 took about 90 s including checks, with
  another job running. Preview small, and run long renders in the background.
- Some demos imitate a known channel's look. Take the technique, not the channel's name, logo or mascot.
- `clinical-procedure-3d` shows childbirth surgery and `fern-3d-crime-room` a break-in: check that the tone suits the topic.

---
name: globe-merah
description: House style "GLOBE MERAH" for vertical news / current-affairs explainers on a flat dark vector globe (no satellite) - near-black warm map with thin grey borders, the story's countries filled dark red with a glowing edge that SPREADS like ink from an origin city, a top bar with chapter progress dashes, ONE headline per beat in "Setup: punch." form with the punch phrase in a red box, huge white count-up numbers with mono sub-labels, red pills, pins with flags and pulsing rings, a real 3D virus (Three.js) that crashes into the globe with a shockwave, flight arcs with glowing heads, 3D planes, 3D bars, risk gauge, hex shield dome, source cards with a red highlight sweep, small photo B-roll windows with Ken Burns, blur/dim cuts between beats, zoom punches, floating particles, follow-card outro. Use whenever the user says "Globe Merah", "style globe merah", "macam video Perijove / COVID / varian tu", or asks for a fast data-driven news explainer (outbreak, spread, numbers by country) in this look. For the satellite globe with one continuous camera use map-animation instead.
---

# Globe Merah: data news on a dark red globe

**Reference project: `perijove-video/`** ("Perijove dah sampai Malaysia", Dec 2026, the first film in this style).
A new topic copies it and replaces only the story parts. The look was taken from a TikTok the user sent; the study is in
`research/rujukan-globe-merah/STUDY.md` (frames included). **Never copy that video's brand** (name, red chevron logo,
handle). The TikTok logo and end card in it are TikTok's own watermark. With no brand, the brand slot in the top bar
holds the topic name ("PERIJOVE").

Engine: **HyperFrames** (read `/hyperframes` first) + **Three.js**, every frame a pure function of time:
`renderAt(t)` in `index.html` (also `window.__renderAt`, `hf-seek`). The user likes **lots of real 3D animation**
("bagi lagi menarik", Dec 2026): keep the full vocabulary in §2, don't fall back to flat cards over a still map.

## 1. The look (1080×1920)

- **Colours:** background `#0D0807`, ocean `#120D0C`, land `#1E1719`, borders `#3B3436`, focus fill `#6A1C19` with a
  glowing edge `#E4221B`, accent red `#E4221B`, white, mono grey `#8A8380`. Nothing blue, no satellite, no atmosphere.
  Globe shader darkens toward the limb and adds a faint warm rim.
- **Map:** `assets/globe.js` paints an 8192×4096 equirect texture from Natural Earth 50m (land + borders) as the base.
  Close-ups use `layer().detail(f10 features)` (own lon/lat window, high ppd) so borders stay crisp; red fills go on a
  separate layer above (`layer().red(geom)` = fill + inner glow edge).
- **Top bar (whole film except hook/outro), y≈396** (user: "kebawahkan sikit", y≈286 sat under TikTok's top tabs;
  everything below moved down 110 px): left = red dot + topic name Inter 800 36 px; right = 4 dashes (red when reached)
  + chapter label JetBrains Mono 700 25 px, 0.2em. Last 1.3 s before a chapter change: `SETERUSNYA › NEXT`.
- **Headline (one per beat, not a transcript), y≈462, left 66:** Inter 800 66 px, −0.035em. Form **`Setup: punch.`**,
  punch phrase in a red box. Keep it to one line where possible (≈ 26 characters); long punches wrap badly.
- **Big number, y≈580 left:** Inter 900 190 px, −0.06em; mono caps source label under it (y≈782), e.g.
  `SAMPEL DIJUJUK · OKT 2026 · FLUWATCH+`. Every number on screen names its source.
- **Pill:** red, radius 9, Inter 800 40 px. **Mono sub-line** grey 20 px for caveats ("NEGARA ASAL TIDAK DIDEDAHKAN").
- **Pin:** black label (mono 30 px name + 17 px grey sub), white stem 150 px, flag (SVG) waving on the stem, target dot
  with a red border, ring pulsing every 1.2 s. Class `l` puts the label on the left (pins near the right edge).
- **Source card:** 820 wide, `#1A0F0D`, black header (white chip "FMT · BERNAMA", date in mono), real original headline
  Inter 700 42 px, one word highlighted by a red sweep, mono footer `TAJUK ASAL · SITE.COM`.
- **B-roll window:** 520 wide, black header strip (red dot + caps label left, credit right in mono), **a still photo**
  with a slow Ken Burns push (user, Dec 2026: "guna gambar je"). Sources: Wikimedia Commons (free licence, credit
  `NAMA · CC BY-SA 4.0` in the header). Stock video is optional; Pexels was not reachable (401 on the stored key).
- **Bottom ~22 % stays clear** (TikTok UI). Nothing important below y≈1450 except the outro "KOMEN ↓" pill.

## 2. Animation vocabulary (all in `perijove-video/`)

- **Hook virus crash:** `makeVirus()` (props.js: bumpy body, instanced red spikes) in a screen-space **hero scene**
  (orthographic camera in pixel units, own lights) rendered after the globe (`renderer.autoClear=false`, clear, globe,
  clearDepth, hero). It spins under the hook headline, then flies (ease-in) to the country's projected point and
  shrinks; at impact: white flash 0.25 s, small camera shake, two **globe shockwaves** (`makeWaves`: additive shell
  shader, ring at angle `ang` around a lat/lon) and the country turns red.
- **Spreading red:** `spread(layer, key, geom, [lon,lat], p, maxR)` grows a noisy blob from an origin city, clipped to the
  country, with a glowing front; at p=1 it becomes the normal fill. Redraws only when p changes (cache key).
- **Arcs with heads:** `g.ribbon(pts,{lift, glow})` + `u.prog` grows the arc; an HTML glowing dot rides `ribbon.at(prog)`;
  on arrival the destination fills and a small shockwave pops; the counter rises with the arrivals.
- **3D planes:** `makePlane()` flown along a ribbon (position on the arc, `up` = surface normal, `lookAt` the next point),
  glowing trail = the ribbon's `prog`; pulse at the destination. Draw routes from unnamed origins only as illustration
  and say so on screen.
- **3D bars on the map:** `makeBar(lat, lon)` grows along the normal; HTML label projected at its top. Tilt the camera
  (~20°) so bars read as standing.
- **Virus drops:** virus sprites (`assets/img/virus.png`, rendered by `tools/virus.html`) fall onto cities with gravity
  ease, ring on landing; a 50-dot grid fills with virus icons as the count rises.
- **Timeline:** points pop in VO order, the red line flows between them, day counter runs with it.
- **Risk gauge (SVG):** needle swings to the verdict with a damped wobble, verdict text + "KEYAKINAN" caveat.
- **Hex shield dome** (`makeShield`): additive hex cells build up to a share (e.g. 62 % = "belum siap") over the country
  for a "lebih bersedia?" ending. Keep it flattened (y 0.62) and faint or it reads as a disco ball.
- **Always on:** floating soft red particles in the hero scene; zoom punches on key words (`ZP`, about 9 a minute);
  slow breathing; cuts between beats = blur 16 px + darken on the WebGL wrapper (0.3 s out, 0.5 s in) with a 0.6× intro
  zoom; cards enter with a 3D tilt (`show(...,"card")`), pills pop, B-roll comes in from blur; glitch on the topic's
  name word (deterministic per frame).
- **Outro:** question headline centred, follow card (`Ikuti` → press → `Mengikuti`), bouncing `KOMEN ↓`, fade out.

## 3. Code (`perijove-video/`)

- `assets/globe.js`: `loadWorld`, `createGlobe` (vector texture, limb shader), `layer()` with `.detail/.red/.clear`,
  `ribbon()` (with `lift`, `prog`, `at(t)`), `setView`, `project`, `projectV`.
- `assets/props.js`: `makeVirus`, `makePlane`, `makeWaves`, `makeShield`, `makeBar`, `rng`.
- `assets/gm.css`: every overlay component. `assets/story.js`: beat times `B` and key word times `K` (replace with
  transcript times when the VO is in; keep the keys).
- `index.html`: the film. Helpers `show()` (rise / pop / card / blur), `headline()` + `runHeadline()`, `runPin()`,
  `marker()`, `view(t)` (per-beat camera, cuts, zoom punches).
- `boards/frame.html?f=N` + `boards/storyboard.html`: static storyboard. `tools/shoot.cjs page out.png w h` serves the
  project from disk (no server) and screenshots; `tools/animatic.cjs out.mp4 t0 t1` renders a silent 540×960 preview
  (≈0.3 s a frame, 65 s ≈ 10 min); `tools/stills.cjs prefix t1 t2 …` shoots 540×960 checks at given times.
- Final: `tools/final.cjs out.mp4 t0 t1 30` renders the clean 1080×1920 (≈0.7 s a frame). Run three chunks in parallel
  (0-25, 25-50, 50-75), concat with ffmpeg (`-f concat -c copy`), then `tools/remix_audio.sh in.mp4 out.mp4 <dur>` adds
  VO + SFX at −13 LUFS. `make_sfx.py` reads `B` and `K` straight from `story.js`.

## 4. Sound and pace

- ~10 beats a minute, VO continuous. `make_sfx.py` sounds on visible events: impact + flash on the hook, whoosh on each
  cut, ticks on count-ups, pops on pins/pills/cards, a soft hum for planes, click on Ikuti.
- Ask before speeding up the VO. Loud and clear VO (−13 LUFS final, `remix_audio.sh`), as in `map-animation` §8.

## 5. Process (approval stops, from CLAUDE.md)

1. Research (`research/<topic>.md`, ✅/⚠️/❌ with sources). Tell the user what can be improved in their script
   (dates instead of "semalam", balance lines for health topics, add origin facts).
2. `SCRIPT.md`: beat table + paragraph to record.
3. **Storyboard, then stop.** 4. Animatic if the user wants to see motion before the VO.
5. VO in: transcribe (`--language ms`), set `story.js` times by hand from the transcript (K = word times, B = beat
   starts; hold a headline until its punch word, e.g. `runHeadline(el,t,a,b,K.word)`), `make_sfx.py`. 6. **540×960 preview, then stop.**
7. Final 1080×1920 (one full pass + `remix_audio.sh`, two layers only if asked). Commit after each stage.

## 5b. Next film: fix the slow opening (user feedback on Perijove)

The user said the first ~8 s of Perijove felt slow ("takde ape yg gerak"): only a slow globe turn, a virus spinning in
place and a very slow Ken Burns; from the end of the hook text to the impact word (~3 s) nothing happened. Next time:
1. Frame 0 moves: the hero object starts huge near the camera and shrinks onto the globe (0-0.6 s) with a shake + whoosh.
2. Camera never still in the hook: slow push-in, faster globe spin, hero bobs and sheds red particles.
3. Memory layer for "remember when": red dots blinking city by city + a mono ticker (e.g. "MAC 2020 · PKP").
4. B-roll window slides/glitches in, stronger zoom, and cuts to a second crop or a second photo mid-hook.
5. No dead air before the impact word: start the dive on the line before it, with a red lock-on ring pulsing over the
   target country and beeps speeding up into the hit.
Rule of thumb: something visibly new every ≤1.5 s in the first 8 s.

**Whole film, not just the hook (user: "Bnyakkan scene… taknak bnyak static… nnti org skip"):** plan SHOTS, not beats.
A 70 s film is ~24 shots of 2-3 s (Perijove had 10 beats of 6-10 s and felt static). Each beat splits into 2-4 shots,
each with its own move: a full-screen object (padlock, server rack, phone, waveform, dial), a blurred-map card shot,
a stamp ("3×") slamming on 3D bars, a donut filling, icons switching on/off one by one, a camera flight between
countries. The storyboard shows every shot (`ransomware-video/boards/storyboard.jpg` = the template, 24 frames).

## 6. Pitfalls already hit

- Disk-served pages: `.css` needs `text/css` or Chromium drops the stylesheet (overlays render unstyled under the canvas).
- Close-up camera distance: Malaysia whole = dist ≈1.25 (0.62 was far too close); Canada with US border ≈3.0; US ≈2.1.
- Detail layers must extend well past the frame or their edge shows as a seam against the base texture.
- Ribbons as arcs: use `lift` on long routes; thin glow (`width` 0.3-0.9, `glow` 1.4-1.6). Thick ribbons read as lasers.
- 3D bars too tall cover the big number: keep the tallest ≈0.19 globe radii at dist 3.
- A VO slower than the draft timing: don't stretch the hook; keep the hook text short and let the virus fly in on the
  impact word. Retime with one script that asserts every replacement before writing (a failed assertion = nothing saved).
- Commons API rate-limits fast repeated searches ("too many requests"): space them out; `Special:FilePath/<name>?width=1280`
  downloads a resized file.
- Health topics: no fear beyond the sources; show what is NOT known (risk low, low confidence, not dominant locally).

## Sound v2 (lesson from ransomware-video)
- First mix had SFX ~19 dB under the VO: too weak. Target: SFX ~8 dB and music ~8–9 dB under the VO (pre-duck), measured per stem.
- Layers that made it full: whoosh on every shot cut, glitch on every red key box, riser into every number/stamp + bass hit when the count lands, typing clicks on text/phone screens.
- Background music: `ransomware-video/tools/make_music.py` (numpy, D minor 112 BPM, level per chapter, risers/booms at chapter starts). No copyright issue.
- Mix: `ransomware-video/tools/remix_music.sh clean.mp4 out.mp4 <dur>` (SFX compressed + light duck 3:1, music ducked 5:1 under VO, loudnorm −13). No video re-render.

## Cartoon character (from jholow-video, "Lapan Tahun Lari")
- `jholow-video/assets/runner.js`: `makeRunner({disguise})` → `{group, pose(phase, opts)}`. Big-head caricature built from Three.js
  primitives (no photo likeness): round glasses, cheeks, suit, red tie, money bag, sweat drops. Opts: `run, lean, look, jump,
  armsUp, headPop, grin, bag`. Run cycle: `phase = t * 2.6`.
- Draw him on his OWN transparent WebGL canvas (`#hero` inside `#ui`, ortho camera in pixels), so he stays sharp when the map is
  blurred/dimmed. Feet = group origin; place with `place(R, x, y, heightPx, rotY, phase, opts)`.
- Running on the planet: rotate the globe's lon under him and put his feet on the limb:
  `horizon(v) = centre.y − (H/2)/sqrt((dist+1)²−1)/tan(15°)` (camera `dist` is altitude, not distance to centre).
  Globe low in frame: `yShift ≈ −0.9` so he runs below the hook text.
- Bills: CSS pool on a layer above the hero canvas (`#top`), `trail()` tosses them out behind a moving source.
- Real photo of a public figure: once only, inside a news/wanted card, with a small credit; the cartoon reacts to it.
  Words: "dikehendaki / dilaporkan / dakwaan"; his denial on screen near the end.
- Short VO (~36 s at speed 1.2) → 15 shots of ~2.4 s; render 3 chunks ≈ 3.5 min total.

## Many-country film (from siber-dunia-video, "Tanpa Sebutir Peluru", 28 shots in 85.6 s)
- **Latest and most complete code to copy** (`siber-dunia-video/`; `perijove-video/`, `ransomware-video/` and `jholow-video/` live on branch
  `ccr-21617f8c-j9x7s9`, not on main).
- `region(name, window)` = close-up borders + red layer per part of the world; `paint()` spreads red in several countries at once and
  **every country hit stays red** for the rest of the film. `fly(a, b, t, t0, t1, hump)` = camera hop between countries (hump = how far it pulls out).
- 3D objects sit on their own transparent canvas (`#hero`), so they stay sharp over a blurred map. Ready in `props.js`: phone, ATM, hospital
  (windows go dark), bullet, euro coins, train, ward with mother in bed. Hospital sign = "H", never a red cross (protected emblem).
- Light follows the camera (`sun.position.copy(camera.position)`), or planes and trains turn grey away from Malaysia.
- Checks: `tools/sheet.sh`, `tools/scan.cjs` (overlapping / off-frame text), `TINY=0.25 tools/final.cjs` (every frame in about a minute).
- **Transcribe the VO and read it for words that are not in the script.** Cartesia read "…" as "titik dot"; mute it in place, so times stay the same.
- Commons rate-limits: wait for `Retry-After`; listing a category works when the search comes back empty.

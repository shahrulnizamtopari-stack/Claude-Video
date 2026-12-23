---
name: merah-biru-style
description: House style "MERAH BIRU EXPLAINER" for vertical motion-graphic explainers on current issues (dark navy-black screen with a faint grid, only blue, red, black and white; spaced small labels, blue/red/white pills, glass cards, fake-netizen comment cards, one big counting number per scene, a persistent red countdown or status pill, one centred caption line whose words turn white as they are spoken, Malay voiceover-synced). Use whenever the user says "merah biru", "style merah biru", "merah biru explainer", "style PRU16", "macam video PRU16 / jaga negara", "macam video SARA tu", or asks for a clean, viral current-affairs or "duit/bantuan kerajaan" explainer in that look. Reference project: sara-video/ ("SARA Bulanan Hangus 31.12"). Holds the look in numbers, the layout, motion and sound, the process, the reusable builder and the pitfalls already solved.
---

# MERAH BIRU EXPLAINER

Reference film: `sara-video/` ("SARA Bulanan Hangus 31.12", 12 Dis 2026), 1080×1920, 53.5 s, Cartesia Malay voiceover.
The look comes from the user's earlier "PRU16 Jaga Negara" video (navy screen, Threads comment cards, map with state fills,
portrait circles, quote card, "Korang sebenarnya…" poll ending). The user approved SARA as the improved version and named
the style **"merah biru explainer"**. Sample stills: `docs/styles/merah-biru-sara-*.jpg`.

## 1. Look (numbers)

| Token | Value | Use |
|---|---|---|
| bg | `radial-gradient(ellipse 120% 60% at 50% 0%, #0f1a3a 0, #070a14 50%, #030407 100%)` | Always. Black with a blue glow at the top. |
| grid | 2 px lines `rgba(255,255,255,.03)` every 54 px | Static texture |
| blue | `#2f6bff` (pills, rings, bars), `#5b8cff` (text accents) | Info, the way out, key words |
| red | `#e5484d` (pills, numbers), `#c93c45` (blob) | Danger, loss, deadline |
| white | `#eef0ff` / `#fff` | Text, white pills (`color:#0a0f1f`) |
| dim | `#8a93ad`, `#5b6582` | Labels, notes |
| glass | `rgba(14,18,32,.82)`, 2 px `rgba(255,255,255,.09)` border, radius 32, shadow `0 24px 70px rgba(0,0,0,.45)` | Every card |

**Only blue, red, black and white** (user's rule). No green, amber or emoji in the picture. A ✓ is a blue circle with a
white ring. Two big soft blobs (radial gradients, not CSS blur) drift slowly: blue always, red fades in on bad-news beats.

Type: Inter 900 for everything big (numbers 190–200 px, headings 66–112 px), Inter 700 for body and captions.
Kicker labels: Inter 900 28 px, letter-spacing 9 px, `#8a93ad`, centred. Nothing readable under 28 px except tiny
decorative card text.

## 2. Layout (1080×1920)

| y (px) | What |
|---|---|
| 236 | Top bar, left: red dot + `TOPIK 2026 · ISU SEMASA` (900 28 px, spacing 5). Right: red pill, e.g. `● 19 HARI LAGI` (persistent, root level) |
| 318 | Kicker label of the scene |
| 390–1110 | The one graphic of the scene (number, card, rows, tiles, ring, chat) |
| 1452 | Caption: one centred line, Inter 700 50 px, max ~30 characters, text-shadow |
| 1560–1920 | Empty (app buttons) |

## 3. Recurring parts (all in `sara-video/tools/build.py`)

- **Glass ID card** `card(id, x, y, w, bal)`: a generic ID (no real emblem or number) with a live balance that counts.
- **Netizen comment cards** ("KAT THREADS, RAMAI INGAT…"), with the note `*ilustrasi berdasarkan komen netizen`.
- **Big counting number** per scene (`count_js`), colour tweened blue → red when the story turns.
- **Month pills** that light one by one; **rate rows** (glass rows with a white pill on the right); **stair bars**
  (blue turning red); **ring** with a red gap and a `KAU?` pill; **icon tiles** with blue ✓; **numbered steps**;
  **official quote card** (blue “, the damning phrase swept red, source line under it).
- **Ending**: not a poll. A share card ("Group Family" chat with a typed message + reply) and `SHARE KAT FAMILY ↓`,
  then the deadline pill. Any topic: end on a reason to send it to someone.

### Politics add-ons (`bersatu-video/`, "Bersatu Kosong", Dec 2026)

- **Malaysia state map** in 4 colours: `bersatu-video/tools/make_map.py` turns `assets/geo/my-states.json` into an inset
  layout (Peninsula drawn larger, Borneo smaller bottom-right) → `assets/geo/map.json`; `malaysia()` in `tools/build.py`
  draws it with one id per state so GSAP can tween `fill`. Party colours: lead party blue, second white, small ones
  `#8a93ad` / `#5b6582`, the losing party red. Numbered tags pop on each state; a view box zooms to the Peninsula.
- **Portrait circles** (`portrait()`): real photos, greyscale (keeps the 4-colour rule), ring colour = their side (red =
  dropped, white = the new man, blue = neutral). Photos from Wikimedia Commons (Commons API rate-limits this machine:
  space requests ~10 s apart, `upload.wikimedia.org/.../960px-` thumbs work) or from the user.
- **Ending for a question VO:** A/B glass cards + `KAU RASA A ATAU B? KOMEN ↓` instead of the share card.
- The user said "proceed final" after the storyboard: skip the 540×960 preview when they say so.

### World-region map add-on (`siasatan-video/`, "Siasat Diri Sendiri?", Dec 2026)

- `siasatan-video/tools/make_map.py` cuts any countries out of world-atlas `countries-10m.json` (copy in
  `sabah-video/assets/geo/`) into SVG paths with an equirectangular box (x scaled by cos(lat)) → `assets/geo/map.json`,
  plus points of interest. Palestine is split into Gaza / West Bank by longitude.
- Look: neighbours `#0c1226` with faint white borders, the main country `#16224a` with a glowing `#5b8cff` outline,
  the hot spot filled red, red pulse rings, white city dot. Labels Inter 900 ≥ 28 px, letter-spacing 5.
- Zoom punch = scale a wrapper around the hot spot; labels sit OUTSIDE the zoom: the full-map labels fade out as the
  zoom starts and a second set placed at zoomed positions (`ZP()`) fades in. Start the zoom on a later word than the
  scene cut, or it fights the labels' fade-in.
- A year can count DOWN (2023 → 2014) over the map to show an inquiry's scope going back.
- The user said "proceed terus final" with a VO: build, check, snapshot, render delivery, no preview stop.

### Route map + 2D character add-on (`ecrl-video/`, "RM50 Bilion, Pintu Tak Buka", Dec 2026)

- Route map: `ecrl-video/tools/make_map.py` adds a schematic line (stations with lon/lat, `route`, `route_len`,
  `route_at`) to the Peninsula states. `map_svg()` in `tools/build.py` draws the lit route (dashoffset tween) and a red
  train dot moved with `getPointAtLength()` in a GSAP `onUpdate`; stations pop when the line reaches them.
- 2D character (watak scene): flat SVG person (blue shirt, red suitcase, skin `#e6cdb6`) behind the glass of a train door;
  bob, blink, frown, sweat, "?!" / "BUKA LA!!" bubbles, knocking arm, then the train slides out carrying them. Wrap the
  character in an outer `<g transform>` and animate the inner group. The user asked for this ("karakter pegang beg").
- "Buat lagi org marah": angrier script through framing and real numbers (RM50.27 bilion cost, 3+ hours lost), never
  invented claims; dramatisation starts with "Bayangkan".
- Portable write-up of the whole style (for other assistants): `docs/MERAH-BIRU-EXPLAINER-SKILL.md`.

### Full 3D version (`pru16-video/`, "Harga Mengundi", Dec 2026)

The user asked "buat segempak boleh" and loved it ("pergh style gile"). Same colours, top bar and captions, but every graphic is
real Three.js: use it when they ask for "merah biru 3D" or "macam video PRU16 3D".

- `assets/engine.js`: mirror floor, bloom, whip / zoom blur, `textGeo()` (real extruded Inter from `assets/font3d.json`,
  made by `tools/make_assets.py`), `rbox`, `merge`, `canvasTex`. `assets/film.js`: one `setN(t)` per 3D set, the `SH` shot table
  (start, set, camera, blue / red light) and `HITS` (shake). Every frame is a pure function of time: `renderAt(t)`.
- About 24 shots a minute, camera never still, each hit on its spoken word. Two sides of an argument get mirrored shots.
- Keep the cut flash very low (`.05`): a stronger one reads as grey fog on every cut.
- Cover: never a plain film frame (the user asked for "lagi dramatic"). Build its own 3D scene: `cover.html` + `assets/cover.js`,
  render with `tools/cover.cjs`. Object torn in two, blue left / red right, light from the crack, black around, 2-3 huge words.
  Colour papers and labels with unlit materials, since blue + red lights on white turn purple.
- `tools/stills.cjs dir 0.5 t1 t2 …` + `tools/sheet.py` for checks. `tools/render.cjs out size layer` renders 4 segments in parallel
  (preview at 0.5 = 3 min). Layers: `plate`, `caps` (ProRes with alpha). `tools/remix_music.sh` adds VO, SFX and music.

## 4. Captions

One line, centred at y 1452. The whole group appears dim (`rgba(255,255,255,.36)`), and each word turns white (or blue/red if
it is a key word) at its spoken time. Groups split at sentences, then commas, then balanced, ≤ 30 characters. Fix
transcription with `FIX` and merge multi-token words (Cartesia/Whisper hears "sara.gov.my" as "Sara titik golf titik Mai",
"MyKasih" as "Mai Kaseh", "MyKad" as "Mycat", "eKasih" as "Ekasi", "Kewangan" as "keuangan").

## 5. Motion and sound

- Each scene: fade in from y +40, scale .985 → 1 (0.28 s), then a slow push-in to 1.035, fade out 0.16 s before the cut.
  The first scene has no fade so frame 0 is a usable thumbnail.
- Pops: `scale 1.35–1.7 → 1`, `back.out(2.2)`, 0.3 s. Rows slide from x −120. Bars grow `scaleY` from the bottom.
- Every beat lands on its word (local time = word time − scene start).
- SFX (`tools/make_sfx.py`, synthesised): whoosh on every cut, pop per pill/card/✓, ticks per month or bar, chings on
  counts, a hit on the bad-news word, a falling "drain" when a balance drops, a ding when a ring completes, a send swoosh
  for the chat. SFX at volume 0.5; the mix lands around −12 LUFS. No music unless the user asks (CapCut or HyperFrames login).

## 6. Process

1. Research → `research/<topic>.md` with ✅/⚠️/❌ per claim, official sources first (FAQ PDFs: extract with `pdftotext`).
2. Storyboard image (`boards/storyboard.html` → `.png`, frames 405×720 = 0.375 scale, real caption position drawn), stop.
3. Script short: the user wants **45–55 s** (~120–130 words). `SCRIPT.md` with a table and the paragraph to record.
4. VO (the user used Cartesia sonic, ms, speed 1.1) → `assets/voiceover.mp3`, then
   `npx hyperframes@0.9.6 transcribe assets/voiceover.mp3 --model small --language ms --json`.
5. Set `SCENES` and beats from the transcript, `python3 tools/build.py && python3 tools/make_sfx.py`, `check --json`,
   `snapshot --at …`, look at the contact sheets.
6. Preview: `render --quality draft`, scale to 540×960 with ffmpeg, stop. Final: `render --quality delivery`
   (single pass, ~3 min). Then a cover (`boards/cover.html` → `cover.jpg`, reuses `card()`), `TIKTOK.txt`.

## 7. Pitfalls already hit

- **`font:` shorthand resets `line-height`.** Put `line-height` after `font` or pill/circle text sits at the top.
- A big number inside a ring needs ≤ 110 px or it touches the ring.
- A pill near the top of a ring collides with the kicker: keep it below y ~365.
- Date-bound numbers ("19 hari lagi") are in the VO, the pill and the cover: say so, and upload that day.
- `tl.fromTo` repeated on one target (the clock pill) → set a baseline once and use `.to`.

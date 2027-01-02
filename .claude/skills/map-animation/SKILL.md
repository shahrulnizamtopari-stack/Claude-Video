---
name: map-animation
description: House style "MAP ANIMATION" (PETA) for vertical geopolitics / current-affairs explainers on a dark satellite 3D globe - continuous flying camera with zoom punches, country flag fills and red-tinted rival countries, flag/location pins, glowing dashed lines and routes, news headline cards with a pink highlight sweep, big red serif count-up stat cards, small framed AI B-roll windows over the map, word-by-word captions, hook title and a Follow + Subscribe outro, Malay voiceover-synced. Use whenever the user says "map animation", "style peta", "macam video laut china selatan / LCS", "macam Motion Media", or asks for a geopolitics, border, conflict, trade-route or country-vs-country explainer on a map. Also "macam video Iran". Reference projects: iran-video/ (current look) and lcs-video/ (original). Holds the look, the process with its approval stops, the reusable code and the pitfalls already solved.
---

# Map Animation style (PETA): geopolitics on a 3D globe

Original film: **`lcs-video/`** ("Laut Yang Direbut", South China Sea, 67.7 s). New topics now copy **`iran-video/`** (§0) and
replace only the story-specific parts. Inspiration: TikTok geopolitics explainers (e.g. @motionmedialabs). **Never** use their
name, logo or handle; the outro has no channel name (the user asked), just a Follow + Subscribe call to action.

Engine: **HyperFrames** (read `/hyperframes` first) with a **Three.js** globe driven by the seek protocol (every frame a
pure function of time). For 3D object explainers see `explainer-style`; for text-only news see `readout-style`.

## 0. Current look: the "Iran" version (Jan 2027). Start here

Copy source: **`iran-video/`** (finished film, 76 s). Next one in the same look: `devid-peta-video/` (storyboard only so far; Malaysia map).
**Where this section and a later one disagree, this section wins.** The later sections are kept for engine details, extras and pitfalls.

**Colours:** ink `#05070b`, panel `rgba(10,12,17,.94)`, red `#ff2d46` (key word, number, pin, stamp), dark red `#d5162e` (headers, option A),
yellow `#ffcf4a` (secondary emphasis, caution), blue `#2b5fd0` (other side, option B), grey text `#b4bcc6`.
**Type:** Inter 800 titles, Inter 700 captions, EB Garamond italic 700 for big numbers, JetBrains Mono 700 for labels and sources (24 px or more).

| y (px) | What |
|---|---|
| 200 | Title, hook and ending only: white line 74 px + red line(s) ~150 px |
| 200 to 840 | The map subject. Use `yShift` .13 to .20 to lift it clear of the cards |
| 840 to 1420 | One panel, or two cards of 465 px side by side. Nothing ends below ~1420 |
| 1490 | Caption, 50 px, soft dark band behind, spoken words white, key words red |
| 1650 to 1920 | Empty (app buttons) |

**Pieces** (all in `iran-video/index.html`; static versions in `devid-peta-video/boards/frame.html`):
- `.pin` (`.hit` red pulse, `.big` red label, `.l` label on the left), country fill with scanlines, flag painted inside the country, dashed ribbon.
- `.panel` with `.k` kicker, `.num` count-up, `.un` unit, `.src` source; `.cal` calendar page; `.stamp` slammed on the spoken word; `.opt` A/B buttons.
- Small window: white 5 px frame, radius 18, tag `ILUSTRASI 3D` or `ILUSTRASI · AI`. Stills from another project's 3D sets work well here.
- Person card: real photo 292 × 400 with a credit strip, name, role, status stamp.

**Rhythm:** hook (title by ~1 s) → one fact per beat, a new map view on most beats → doubt beat ("belum disahkan") → question → two options + KOMEN ↓ → outro.
Camera `K` and punches `ZP` are keyed on spoken words (`T.*`); ~15 punches a minute; screen shake on slams must fade to zero, never stop dead.
An emotional line gets silence: map dims, one image, no panel.

**Voice:** the user records it. Do **not** speed it up unless asked.

**Process:** facts and sources → `SCRIPT.md` → storyboard (12 frames) → **stop** → VO → 540×960 preview → **stop** (skip only when the user says "proceed final") → final.
1. `node tools/shoot_frames.cjs 1 2 3 4` (three jobs in parallel), then `node tools/shoot_board.cjs`.
2. VO in → transcribe → `tools/build_story.py` → `tools/make_sfx.py`. Both hold story-specific words and times: rewrite them per film.
3. Preflight: full-size stills (`tools/snap.cjs`, 3 per shot), then every frame tiny: `node tools/scan.cjs out part 4`, parts 0 to 3 in parallel.
4. Final in **one pass** (no captions layer): `node tools/capture.cjs out part 4` ×4 in parallel (~8 min; it resumes), ffmpeg x264 crf 17 at 30 fps,
   then `tools/remix_audio.sh IN OUT DUR`. The official HyperFrames render took ~32 min for the same film.
5. Contact sheet of the MP4, then send MP4, cover and `TIKTOK.txt`. MP4s are not in git.

**New place on the map:** `assets/globe.js` has one sharp patch (`hi`). Iran uses `tex/iran-hi.jpg` (lon 28 to 70, lat 10 to 45); Southeast Asia uses
`tex/scs-hi.jpg` (lon 92 to 140, lat 0 to 34). Malaysian states: `assets/geo/my-states.json`. All Malaysia fits at `lat 4.2, lon 109.4, dist 1.5`.

**People and accusations:**
- Never an AI face of a real person. Real photo with its source on screen; prefer an official handout (PDRM). A handout is not copyright-free: say so to the user.
- A suspect's photo appears only in the card that names them, with the true status (DITAHAN, BELUM DIDAKWA). Never next to the drugs, penalties, the emotional beat or on the cover.
- Keep "didakwa", "belum disahkan", "kalau terbukti" in the voice **and** on screen. No party name or logo in a penalty beat. Leave unknown names blank.
- A line between two places is an illustration unless a source gives the route: say so in the notes.

## 1. The look

- **Globe:** NASA Blue Marble *topo + bathy* (August) on a sphere, dark space around it, **no atmosphere rim** (the user found the blue band at the edge too thick; `scene.add(atm)` is commented out in `taiwan-video/assets/globe.js`).
  A hi-res regional patch (cropped from the 21600² BMNG tile) sits on top with a feathered edge so close-ups stay sharp.
  Base and patch **must be the same product** (bathy) or the ocean colour jumps.
- **Borders:** thin white country lines from Natural Earth (`world-atlas@2.0.2` countries-10m TopoJSON), drawn on
  canvas-texture overlay layers (each layer has its own lon/lat window and pixels-per-degree).
- **Rival country:** red fill with scanlines (China in the reference), fades in on its beats.
- **Home country:** flag fill (Jalur Gemilang stripes) on the Malaysia shape, fades in on its beats and at the close.
- **Lines on the globe:** ribbon meshes along great circles: glowing red dashes (claims), dotted moving shipping lanes,
  a white dashed measure line, a moving vessel path. Width scales with camera distance so they read at any zoom.
- **Pins (HTML, projected):** flag pins (small SVG flag + label) that pop on the spoken name; location pins (dot + mono
  label + red sub-tag); a soft serif sea label; a "GARISAN ANGGARAN" tag when a line is approximate.
- **Cards** (lower-middle of the frame):
  - *News card:* black header (red dot, outlet in caps, date in mono), white body with the **original headline in
    serif**, a pink highlight that sweeps across the key phrase on the spoken word, "Tajuk asal · site.com" footer.
  - *Stat card:* dark, mono kicker, **huge red italic serif number counting up**, white unit, thin red progress bar.
    Extras: strike-through + red rotated stamp ("TERLEPAS", "CHINA: TAK TERIMA").
- **B-roll (FLOW AI):** a **small framed window** (640×800, white 3px border, rounded, shadow) over the map at
  top 380, popping in with a slight scale; label "ILUSTRASI · AI" in the corner. Map pins/fx hide while it shows.
  The user found full-screen B-roll too much - keep it a window. News card sits below the window.
- **Captions:** top of frame (y≈168), Inter 700 48px, phrase groups revealed word by word: white = spoken,
  grey = coming, **red = key word**.
- **Tension tint:** full-screen red pulse on impacts (hook word, "terlepas", "100+ kapal").
- **Hook:** title slams in over the spinning globe ("LAUT YANG / DIREBUT / 6 NEGARA").
- **Outro:** dark overlay, white chevrons, "JANGAN TERLEPAS", tagline, pill "Untuk part seterusnya [Follow] [Subscribe]"
  that flip to "Following" / "Subscribed" with clicks.

## 2. Camera and motion

- **One continuous camera**, keyframes `[t, lat, lon, dist, tilt, yShift]` keyed on VO beat times; cubic ease, log-dist
  interpolation, a small "hop" between far-apart views, `setViewOffset` for yShift (keeps the subject above the cards).
- **Zoom punches** (`ZP` list): on key words the distance pushes in (−0.08…−0.18) or pulls out (+0.08…+0.10) in 0.3 s,
  holds, settles back in 1.3 s. Plus a slow breathing push (±3.5 %) so holds never sit still. The user asked for
  *more* zoom in/out - keep ~15 punches per minute.
- Typical distances: whole globe 4.4-6.2, region 1.5-2.0, coast close-up 0.3-0.4.

## 3. Sound and pace

- **Pace:** the user wants it fast. Their Cartesia VO is recorded at speed 1.2 and still felt slow: speed it up another
  **1.15×** with `atempo` (keep `voiceover-orig.mp3` and `transcript-orig.json`, scale word times by 1/1.15).
  Outro is 3.0 s after the last word.
  **Exception (Nov 2026):** for `myid-gaduh-video/` the user said "takyah lajukan voiceover" (VO recorded at Cartesia speed 1.1, kept
  as is). Ask/confirm before speeding up a new VO; when not sped up, use the transcript as-is (no 1/1.15 scaling).
- **VO** normalised to about −14 LUFS; SFX track `data-volume` 0.9; the final mix is loudnormed to **−14 LUFS, TP −1.2**.
- `tools/make_sfx.py` (numpy, every sound on a visible event): low drone bed, whooshes on camera flights and zoom
  punches, impacts on slams, pings for dashes/flags/locations, pops for cards, count-up ticks, ship crackle,
  whoosh + low hit on B-roll windows, two clicks for Follow/Subscribe.

## 4. Code (`lcs-video/`)

- `assets/globe.js` - engine: `createGlobe(canvas,{W,H,base,scale})` → `setView`, `project(lat,lon)`, `layer()`,
  `ribbon(pts,{color,width,dash,glow})`, `render`. Ribbons need `side: DoubleSide`; `setView` must call
  `camera.updateMatrixWorld(true)` or projected pins land off-screen.
- `index.html` - the film: country layers, ribbons, camera `K` + `ZP`, `PINS`, cards `C` + schedule `SCH` + highlights
  `HL`, fx canvas (ships, pulses), B-roll windows (timing lives on the `<video>` tags), captions, hook, outro.
  Variables: `previewScale` (0.5 for previews) and `layer` (0 full, 1 clean plate, 2 captions only).
- `tools/build_story.py` - transcript → `assets/story.js` (`DURATION`, `T` named beat times, `CAPS`). Has the spelling
  `FIX` map, `KEY` words, weak-word rule and tiny-group merge. `at(word, n)` = nth occurrence; check every T.
- `tools/make_sfx.py`, `tools/snap.cjs` (stills at times, needs `python3 -m http.server 8765` in lcs-video/),
  `tools/shoot_frames.cjs` + `boards/` (storyboard).
- Fonts: Inter, JetBrains Mono, EB Garamond. Libs: three, gsap, topojson-client (local in `assets/lib`).
- Country ids (Natural Earth): CN 156, MY 458, VN 704, PH 608, BN 96, TW 158.

## 5. Process (with stops for approval)

1. **Topic + research.** Offer 2-3 topics with a Malaysia angle. Research facts and write
   `research/<topic>.md` marking each claim ✅ / ⚠️ / ❌ with sources. Hedge weak claims in the VO
   ("pegawai Taiwan kata", "anggaran CSIS"); drop ❌ claims. Approximate lines get an on-screen "ANGGARAN" tag.
2. **Script** (`SCRIPT.md`): table of beats + one paragraph for the user to record (≈165 words / 60-70 s), numbers
   written as words. List the FLOW B-roll needed.
3. **Storyboard, then stop.** 9 frames + notes (`boards/storyboard.png`). Wait.
4. **VO in:** transcribe (`npx hyperframes transcribe … --language ms`), speed 1.15×, `build_story.py`, `make_sfx.py`.
5. **B-roll prompts for FLOW:** 9:16, 4-8 s, no text, no logos, no readable flags, no real faces, no fake news footage.
   Clips go to `assets/broll/` re-encoded `scale=1080:1920,fps=30 -g 15 -an`; each is a `<video class="clip" muted>`
   inside a wrapper whose opacity JS controls (time the video, not the wrapper). Keep each window ≤ clip length.
6. **540×960 preview, then stop.** `render --quality draft --variables '{"previewScale":0.5}'` (≈15 min on software
   GL), ffmpeg scale + loudnorm. Send, wait for feedback.
7. **Final in two layers** (standing request):
   - captions: `render --format mov --variables '{"layer":2}' -o renders/lcs_captions.mov` (no 3D, fast)
   - clean plate: `render --quality delivery --variables '{"previewScale":1,"layer":1}'`, loudnorm audio
   - composite: `overlay=0:0:format=auto`, keep the plate's audio → `renders/<name>_final_1080x1920.mp4`.
   Verify size, frames, duration, LUFS, a frame strip. Send; keep both layers for CapCut.
8. Commit after each stage.

## 6. Pitfalls already hit

- Hi-res non-bathy tile had a black ocean against the bathy base → use BMNG topo+bathy for both, feather the patch.
- A country fill cut off at the overlay edge → give each layer its own lon/lat window.
- `#include <colorspace_fragment>` must be on its own line in the shader.
- Ribbons invisible until `side: THREE.DoubleSide`; width factor 0.0011 × width × dist (0.0042 was far too thick).
- `at()` grabbed the wrong occurrence for repeated words (tahun, garisan, laut) → pass the occurrence index.
- B-roll window showed a black block below it in Chromium (video layer escaping `overflow:hidden` + border-radius +
  transform) → add `clip-path: inset(0 round 18px)` and no rotate.
- `render --start/--end` only does MP4; transparent MOV needs the full film.
- Playwright: plain `chromium.launch()`; start the static server with `run_in_background`, not inline `&`.
- China never published nine-dash coordinates: draw approximate dashes and label them "GARISAN ANGGARAN".
- Captions moved down: first to y≈255 (Taiwan); for `emas-kasut-video/` the user asked for a **bottom band** (y≈1490,
  dark backing) under the cards - keep every card ending ≤ ~1420 so nothing covers the subtitles, and don't go lower
  (TikTok's username/caption UI).
- Later films in this style: `mb9-video/` (state politics: state outline glow, timeline strip, 36-seat hemicycle, user
  portraits), `tudm-video/` (crime: bag icons + X-ray scan, people grids, "BELUM DIDAKWA" stamp), `emas-kasut-video/`
  (AI stills with slow push + gold shine, flight line that stops, engagement ending with comment bubbles + "KOMEN ↓").
- Crime/politics: no suspect names or faces unless the user asks (then follow §0), "ditahan / direman / belum didakwa", show conflicting official numbers
  side by side with their source, never draw a route no source gives. The user likes an ending that asks viewers a
  question to comment on (risk vs reward), not a guess about who is guilty.

## 7. Later formats and tools (Nov 2026)

Reference films after LCS, newest first: `whatif-sg-video/` (WHAT IF Singapura tak keluar: history what-if),
`whatif-mi-video/` (WHAT IF two countries merge), `emas-negara-video/` (top 5 gold,
AI pour clip + animated hook), `nuklear-video/` (top 5 countdown with caricatures), `emas-kasut-video/`, `tudm-video/`,
`mb9-video/`, `taiwan-video/`.

- **Top 5 countdown:** camera flies country to country, `flagFill()` paints the flag inside the country (painters in
  `P.uk/fr/cn/us/ru/de/it`), rank card counts up, icon grid (1 icon = 100). Ending is a two-button poll + comment bubbles.
- **Leader caricatures:** the user prefers **AI-generated full-body big-head caricatures** (they generate them; give one
  shared prompt so the style matches). Cut out with `rembg` (`isnet-general-use`), split head/body at the neck (narrowest
  alpha row) so the head can wobble; drop-in with bounce. Real-photo bobbleheads looked bad - don't.
  Same treatment for every leader; name + title plate big enough to read on a phone; no "KARIKATUR · AI" label on screen
  (the user removed it; put "karikatur dijana AI" in the TikTok caption). Check who holds office before drawing anyone
  (e.g. UK PM changed in Jul 2026). For a two-country what-if, put real leaders only in a "friendly neighbours" beat,
  never as if they endorse the merger; add a small "VIDEO HIPOTETIKAL" tag.
- **Hook animations in SVG** (`emas-negara-video/boards/hook.html`): isometric gold bars melt, pour and rise into a
  to-scale cube beside a house, over a dimmed map of the country. Can follow a 2 s AI B-roll clip with a white flash cut.
- **WHAT IF effects** (`whatif-mi-video/index.html`): zip seam (gold ribbon grows, reversed dashed ribbon shrinks, spark at
  the slider), gold shockwave + screen shake on the merge, leaderboard rows that merge and climb (`runBoard`), lift-fly-slam
  of the merged shape onto Europe at **true size** (stretch lon by 1/cos(lat) when moving a shape north), name slot machine.
- **History what-if** (`whatif-sg-video/index.html`): city-scale close-up layer (`JB` window, ppd 1200) redrawn every
  frame for the zip along a strait and an animated water-flow dash; timeline bar (`.tl2`) 1963 → 1965 with "23 BULAN";
  founding-leader caricatures drop in side by side, then slide apart with a dashed split line + red tint on "berpisah";
  leaderboard where two ranked rows (#28 + #34) merge and climb (row number overridden until merged); pulsing ping +
  "0.2%" tag for a tiny country; little cars shuttling across a causeway between two projected points.
  Historical leaders in a history beat are fine (not endorsing anything); still no merged flag.
- **Later films (Nov–Dec 2026):** `air-johor-video/` (flags painted inside country shapes at close zoom: keep the whole
  flag box in view or the Jalur Gemilang reads as the US flag; animated SVG cutaway pipe with coins moving opposite ways;
  plot-twist + 3 re-hooks), `rohingya-video/` (ICJ ruling, camera flies Asia → Africa → Asia via a high midpoint key),
  `myid-gaduh-video/` (user's own script, Sukarno vs Tunku). The user likes extra visual life: flags, caricatures, simple
  animated diagrams, not just cards over the map. Ask before speeding the VO up (recent videos kept it as recorded).
- **Caricature pairs must face each other** (user caught Prabowo/Anwar facing away on a cover). Check each figure's
  facing direction and mirror with `transform:scaleX(-1)` when needed, in the film and on the cover.
- **Faster final render (user choice, Dec 2026):** the user does NOT use the transparent captions .mov. Render the full film
  in ONE pass (`render --quality delivery --variables '{"previewScale":1,"layer":0}'`), then `tools/remix_audio.sh` for the
  loud VO mix. No separate captions layer, no overlay step. (This overrides the two-layer rule for map videos.)
- **No local server?** If starting `python3 -m http.server` is refused, take stills with Playwright `page.route`
  serving files from disk (a small `snapr.cjs`), and `addStyleTag` to hide captions for the cover background.
- **AI stills as B-roll** work: show them in the window with a slow push (Ken Burns) and, for gold, a light sweep.
- **Captions** can sit in a bottom band (y≈1490); keep cards ending ≤ ~1420.

## 8. Audio: the voice must be loud and clear

The user complained twice the VO was too quiet. Now: VO through `acompressor` + loudnorm to about −13 LUFS before the
render, SFX track `data-volume` 0.5, and after the render run `tools/remix_audio.sh` (compressed VO, SFX side-chain
ducked under the voice, final −13 LUFS, TP −1). The remix only touches audio, so a quiet video can be fixed in minutes.

## 9. More pitfalls

- **Horizontal lines across the globe:** polygons crossing the antimeridian (Russia, Fiji) drew straight lines across the
  whole world layer. Fixed in `globe.js` `path()` and the borders loop: break the ring where |Δlon| > 180. Copy the
  fixed `globe.js` into new projects.
- Composite command: map the overlay output (`-filter_complex "...overlay...[v]" -map "[v]"`), not `-map 0:v`, or the
  captions silently vanish. Always look at a frame strip of the final.
- CSS class names collide (`.hd` card header vs a head image) - give new elements distinct classes.
- Several SVGs with the same gradient `id` break when the first one is hidden: give each a unique id.
- Killing a shell that runs a render chain also cancels the running render ("render_cancelled_parent_exited").
- `at()` must strip the punctuation used in FIX (`.,?:`), or words like "Maphilindo:" are not found.

## Faces of leaders (added with `iran-balas-video/`, user's favourite touch)
- User: big faces of the real people make it "lagi padu". Use them in four places: hook face-off (blue/red halves, slanted light line, the two part
  like doors and the map attack plays), "X kata / Y janji" (speaker bright, the other dimmed), "yang buat keputusan" (both go grey, fade, victims' lights appear), vote buttons.
- Code: `FT`, `FP`, `put(face, cx, y, scale, opacity, brightness, grey)` in `iran-balas-video/index.html`. Real photos only, never AI: whitehouse.gov portraits,
  kremlin.ru (CC BY 4.0, many heads of state). Cut with `npx hyperframes remove-background`, rim light baked into the PNG. Name plate with the office, credit line on screen.
- A quote card under a face must name who said it; if it was someone else, title the card with that person or body.
- `#cards` gets a transform while shaking, so full-screen layers inside it need explicit width and height, not `inset:0`.

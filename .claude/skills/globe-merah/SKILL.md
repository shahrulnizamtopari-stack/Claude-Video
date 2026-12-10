---
name: globe-merah
description: House style "GLOBE MERAH" for vertical news / current-affairs explainers on a flat dark vector globe (no satellite) - near-black warm map with thin grey borders, the story's countries filled dark red with a glowing red edge, a top bar with brand + chapter progress dashes, ONE headline per beat in "Setup: punch." form with the punch phrase in a red box, huge white heavy count-up numbers with mono sub-labels, red pills, black-label location pins with flags and pulsing rings, 3D virus/icon markers, source news cards with one red-highlighted word, small real stock-footage B-roll windows with a black header strip and credit, 3D clay icons, red flight arcs, blur/dim transitions between beats, follow-card outro. Use whenever the user says "Globe Merah", "style globe merah", "macam video COVID / varian tu", or asks for a fast data-driven news explainer (outbreak, spread, numbers by country) in this look. For the satellite globe with one continuous camera use map-animation instead.
---

# Globe Merah: data news on a dark red globe

Study of the reference (a 61.8 s TikTok about a new COVID variant): **`research/rujukan-globe-merah/STUDY.md`**,
with frames `frames-1..4.jpg`, `caption-reveal.jpg`, `transition.jpg`, `broll-entry.jpg`. Read it before a first build.
**Never copy the reference's brand** (its name, red chevron logo, handle). The TikTok logo and end card in the reference
are TikTok's own watermark, not part of the style. No reference project in this repo yet: the first film made in this
style becomes it (add its folder here and in `CLAUDE.md`, plus a still in `docs/styles/` and `STYLES.md`).

Engine: **HyperFrames** (read `/hyperframes` first) + **Three.js** globe driven by the seek protocol. Start from a copy of
the newest map film (e.g. `whatif-sg-video/`: `assets/globe.js` with the antimeridian fix, `tools/build_story.py`,
`tools/make_sfx.py`, `tools/remix_audio.sh`, `tools/snap.cjs`), then swap the look as below.

## 1. The look (numbers for 1080×1920; reference was 576×1024, ×1.875)

- **Colours:** background `#0D0807` (warm near-black), ocean on the globe `#120D0C`, land `#1C1517`–`#221B1D`,
  borders `#3A3333` ~1.5 px, focus country fill `#6A1C19`–`#711D19` with a glowing edge `#E4221B` (2-3 px + blur),
  accent red `#E4221B`, white `#FFFFFF`, mono grey `#8A8380`. Nothing blue, no satellite, no atmosphere.
  Globe rim: a very faint lighter edge on the sphere silhouette only.
- **Map texture:** paint an equirectangular canvas (8192×4096) from Natural Earth (`world-atlas` countries-10m, already
  in `assets/geo/`): ocean fill, land fill, border strokes. Use it as the globe's base texture in place of the BMNG
  image; drop the hi-res satellite patch. Country red fills go on `layer()` overlays (own lon/lat window per region)
  so they can fade/fill per beat. Close-ups (one country fills the frame) need a regional layer with a high ppd so
  borders stay crisp.
- **Top bar (whole film), y≈396** (user, Dec 2026: "kebawahkan sikit", the first try at y≈286 sat too high under TikTok's top tabs; everything under it moved down 110 px too): left = brand (small mark + wordmark, Inter 700 ~42 px); right = 4 dashes (~28×5 px,
  gap 8, grey `#3A3333`, red when the chapter is reached) + chapter label JetBrains Mono 700 ~28 px, letter-spacing
  0.18em ("VARIAN", "MEREBAK", "RISIKO", "WHO"). Just before a chapter change show `NEXT › RISIKO` (Malay: `SETERUSNYA ›`
  is too long, use `› RISIKO`).
- **Headline caption (one per beat, not a transcript), y≈462, left 66 px, max width ~900:** Inter 800 ~64 px,
  letter-spacing −0.03em, line-height 1.05, white. Form **`Setup: punch.`**; the punch phrase sits in a red box
  `#E4221B` (padding 2px 10px, radius 3 px), white text. Two lines max. Stays for the whole beat.
- **Big number, under the headline (y≈580), left:** Inter 900 ~170 px, letter-spacing −0.05em, white. Under it a mono
  caps label ~22 px, letter-spacing 0.2em, grey (e.g. `DARIPADA 50 NEGERI`, `SAMPEL COVID SEDUNIA · WHO`).
  Variants: progress bar (full width ~700, 8 px, grey track, red fill, mono ticks `0% 5% 10% 15%`), dot grid (e.g. 50 dots
  that turn into virus icons as the count rises), multiplier `×2.6`.
- **Red pill:** `#E4221B`, radius 8 px, Inter 800 ~40 px white, padding 8px 18px ("150 kemasukan · seminggu",
  "Data belum cukup"). Optional mono grey line under it.
- **Location pin:** black label box (city in JetBrains Mono 800 ~30 px caps, sub in mono ~18 px grey caps), a white
  1.5 px stem down to a target (white dot + ring ~50 px), a small flag (~56×36) flying from the stem; the ring pulses.
- **Markers:** 3D virus image (or the story's own icon) on cities with a red glow and 1-2 expanding rings; spawn one
  by one along a border / across a country as numbers rise.
- **Source card (~760 wide, centre):** body `#1A0F0D`, radius 14, header row black with a white org logo chip and the
  date in mono at the right; body sentence Inter 700 ~40 px white with **one word highlighted red** (sweep on the spoken
  word); footer `● DISAHKAN · PENILAIAN RISIKO WHO` mono ~18 px. Real headlines only, from the research file.
- **B-roll window (~480×330 incl. header, centre-low y≈1000-1330):** black header strip (red dot + caps label Inter 800
  ~22 px left, credit in mono ~16 px right: `CDC · DOMAIN AWAM`, `CC BY-SA 4.0`, `PEXELS`), real stock footage
  (Pexels is connected), radius 10, soft shadow. Use `clip-path: inset(0 round 10px)` (Chromium video escape bug).
- **3D clay icons** (hospital, person + dog, mask, etc.): pop in standing on the map; the user can generate them or
  use cut-outs (`rembg`). Keep one consistent icon style per film.
- **Routes:** red arcs (ribbons) between city rings, small white dots travelling along them.
- **Org logo badge:** white rounded rect with the logo (only real orgs being quoted, never as endorsement).
- **Bottom ~22 % stays clear** (TikTok UI). Nothing important below y≈1450.

## 2. Motion

- **Beats, not one flight:** each beat (~3.5-5 s) has its own camera framing. Inside a beat the camera drifts (slow
  push 3-5 % or slow globe turn), never still.
- **Beat transition (~0.5 s):** headline, number and cards dim to ~40 % and fade, map blurs (CSS `filter: blur()` on
  the canvas wrapper, 0 → 12 px) and darkens; ~0.15 s with only the top bar; new framing comes in blurred and
  sharpens while the camera zooms in (globe → country). The focus country's red fill blurs in after the map is sharp.
  Optional: start the next beat from a small globe in the middle that grows (as in the reference's Canada beat).
- **Headline reveal:** words rise from below a line mask (translateY 100 % → 0, 0.12 s each, stagger 0.09-0.1 s,
  power3.out), keyed on the VO word times; the red box comes last: opacity 0 → 1 and blur 8 → 0 px in 0.12 s, slight
  scale 1.06 → 1.
- **Numbers:** count up 1.2-1.8 s, power2.out, keep the decimal format; hold to the end of the beat.
- **B-roll:** in from blur 20 px + scale 0.95 → sharp 1.0 in 0.25 s; out with the beat (blur + fade).
- **Pins:** stem grows 0.2 s, label slides in, flag waves (small skew loop), ring pulses every 1.2 s.
- **Hook (first ~4.5 s):** mono kicker centred (`18 NEGARA · WHO MEMANTAU`), big centred 3-line headline Inter 900
  ~110 px with the last word in the red box, a big 3D object centre that shrinks into the globe as the camera pulls
  back; countries light up red and markers pop while the globe turns. Then the hook text dims out and beat 1 starts.
- **Outro (~3.5 s):** pull back to the whole globe; brand big over the globe and a follow card (round avatar, name,
  tagline, button `Ikuti` → click → `Mengikuti`). Same Follow behaviour as other map films; no third-party brand.

## 3. Sound and pace

- ~13 beats per minute, VO continuous. Music bed low under the VO + `make_sfx.py` sounds on visible events: soft whoosh
  on each beat transition, tick on count-ups, pop on pills/cards/pins, low hit on the hook word.
- Ask before speeding up the VO. Loud and clear VO (−13 LUFS final, `remix_audio.sh`), as in `map-animation` §8.

## 4. Process (approval stops, from CLAUDE.md)

1. Topic + research (`research/<topic>.md`, claims ✅/⚠️/❌ with sources; real numbers only, every number on screen has
   a source in its mono label).
2. Script (`SCRIPT.md`): beat table, each beat = one headline `Setup: punch.` + its graphic (number / pin / card /
   B-roll), and one paragraph for the user to record.
3. **Storyboard, then stop.**
4. VO in: transcribe (`--language ms`), `build_story.py` (beat times + headline word times), `make_sfx.py`.
5. B-roll: Pexels search per beat (real footage, no faces of named people, credit shown), re-encode
   `scale=-2:720,fps=30 -g 15 -an`.
6. **540×960 preview, then stop.**
7. Final 1080×1920 (the user's current map choice: one full pass + `remix_audio.sh`; two layers only if asked).
8. Commit after each stage.

## 5. Pitfalls to expect

- Inherited from map films: antimeridian lines (use the fixed `globe.js`), `camera.updateMatrixWorld(true)` in
  `setView`, ribbons need `DoubleSide`, unique SVG gradient ids, distinct CSS class names.
- CSS blur on a WebGL canvas wrapper is costly in software GL: apply it only during transitions (0 otherwise).
- Health / outbreak topics: no fear-mongering beyond the sources; say what is NOT known (the reference ends on
  "WHO: no evidence it's more severe / but can't rule it out" - keep that honest balance).

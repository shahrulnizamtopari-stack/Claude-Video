---
name: lentera-style
description: House style "LENTERA" for the user's Islamic page - vertical Malay explainers of one ayat, hadith, doa or adab, told inside a real-3D papercut diorama (layered cut paper with soft shadows, Three.js) lit by hanging lanterns; light follows meaning (cold moonlight blue for lalai / dosa / sedih, warm lantern gold for rahmah / jawapan / harapan); Arabic text in gold as the hero with one key word ringed in ink, a deckle-edged "KATA KUNCI" paper card (word, sebutan, maksud, akar), tasbih-bead progress and a source chip on every claim; faceless figures seen from behind; ends on a cream paper "AMALAN MALAM NI" card with a share line. Use whenever the user says "style lentera", "video islamik", "page islamik", "macam video doa tu", "macam nurhabits / verse sakinah / tanzil quran", or asks for an Islamic / Quran / hadith / doa / adab / sirah-lesson video, or an edit to one. Holds the look in numbers, the content rules (accuracy, no faces, sources), the anti-AI-slop rules, the process with its approval stops, the code in lentera-style/ and the pitfalls already solved.
---

# LENTERA: Islamic explainers in a lantern-lit papercut diorama

Reference project: **`lentera-style/`** (style board + 12 s demo: Al-Baqarah 2:186 "فَإِنِّي قَرِيبٌ").
Why this look was chosen (frame-by-frame study of 4 top English Islamic pages): `research/islamik-analisis-rujukan.md`.
This is a **separate page** from animoro studio. Watermark placeholder `@lentera.kata` until the user names the page.

Engine: HyperFrames (read `/hyperframes` first) + Three.js world driven by `window.__renderAt(t)`, every frame a pure
function of time. Same seek / stills / two-layer render pipeline as the other house styles.

## 1. The look (numbers)

- **Format:** 1080×1920, 30 fps. Length = voiceover + ~3 s end card. **Aim 61-90 s** (TikTok Creator Rewards only pays
  on videos over 1 minute; FB Reels and YT Shorts take the same file).
- **World = papercut diorama, real 3D.** Every object is a `THREE.ExtrudeGeometry` of a 2D shape, depth 0.05, small
  bevel (that bevel is what catches light on the paper edge), on its own z layer. Layers from back: sky (z -7, crescent
  + punched stars) → far arcade wall with arched window holes (z -5) → glow plane behind the windows → mid wall with the
  big mihrab arch (z -3.2) + kraft rim → floor + sejadah → figure (z -1.7) → front arch frame with kraft rim (z -0.8).
  Paper material: `MeshStandardMaterial` roughness 0.95 with a procedural fibre texture as `map` + `bumpMap`.
  PCFSoft shadows from a cool moon key (top-left-front) so each layer drops a soft shadow on the one behind. That
  shadow between layers is the whole look; without it this is flat vector again.
- **Light follows meaning (the signature).** One number, `warmth` 0→1, drives everything:
  - 0 = *lalai / dosa / jauh / sedih*: hemisphere blue 0.95, moon key 1.7, windows cool blue `#3d6a96`, lanterns dark.
  - 1 = *rahmah / Allah menjawab / taubat diterima / harapan*: warm point light 16 at the mihrab, lantern halos, window
    glow `#ffb860`, mihrab glow sprite, dust motes drifting in the light. Lantern flicker ±4 %.
  Move warmth only on the sentence that earns it, over 1.2-1.6 s, smoothstep. Never warm at the start.
- **Palette:** night `#0f1a24`, walls `#1a2c3a / #223a4a / #2b4757`, paper `#efe4cc`, kraft `#c9a77a`, lantern gold
  `#f2b544`, ember `#ffcf7a`, terracotta `#a84a35` (warnings, "jangan", label text on cards), sage `#5f8a6a` ("buat",
  sejadah). No neon, no purple, no lens flares.
- **People:** faceless, **seen from behind** (back of head + kopiah, robe, hands raised in doa / in qiyam). Never a face,
  never a Prophet, Sahabah or angel as a figure. Angels / Allah's response are shown only as light.
- **Camera:** one continuous take; slow push (z 19.5 → 16.5 over the video), sideways sway ±0.25 so the paper layers
  parallax. Zoom-punch into the mihrab only on the climax line.
- **Grain + vignette** over everything (grain opacity 0.10 overlay), the "printed" feel.

## 2. Overlay layout (1080×1920)

| Band | y (px) | What |
|---|---|---|
| Tasbih progress | 132-160 | 5 beads on a string + one long "imam" bead (= bonus / penutup). Done beads kraft, current bead gold with glow. |
| Series label | ~190 | `SATU KATA · #01` (Jakarta 700, 24 px, tracking .24em, paper 75 %) |
| Source chip | ~230 | Literata 600 25 px: **surah / kitab in gold**, ayat / no. hadis, then grade in sage (`SAHIH`, `HASAN`, `AL-QURAN`). Present on screen whenever a claim is made. |
| Ayat | 370-560 | Amiri Quran 76 px ember with soft glow, RTL. Key word drawn in `#fff3d6` and **ringed by a hand-drawn ink ellipse** that draws on (stroke-dashoffset, 0.7 s) when the VO says it. Malay meaning under it: Literata italic 28 px. |
| KATA KUNCI card | 640-1000, left | Deckle-edged cream card (clip-path polygon), masking tape strip, rotated -2.2°. `KATA KUNCI` (terracotta, tracking .32em) / word in Amiri 700 104 px / sebutan Literata italic terracotta / maksud Jakarta 700 32 px / `akar ق ر ب`. Drops in from above with a small rotation settle. |
| Diorama focus | 700-1350 | figure + mihrab. Keep the figure's feet above y≈1360. |
| Caption | 1392-1530 | Jakarta 700 56 px, paper colour, 2 lines max. Whole sentence laid out at once; **unspoken words at 28 % opacity**, words light up at their VO time. Key word gold with a brush-stroke underline (SVG). No boxes, no selection rectangles. |
| Watermark | 1560 | small lantern icon + handle, paper 70 %. Below 1600 stays clear for TikTok UI. |

Fonts (in `lentera-style/assets/fonts/`, OFL): **Amiri Quran** (ayat only), **Amiri** (single words, hadith text),
**Literata** (sources, translations, end-card title), **Plus Jakarta Sans** (captions, labels). Latin-ext subsets are
loaded for transliteration (ā ī ū ḥ ṣ): without them "qarīb" falls back to another font.

## 3. Motion and sound vocabulary

- Card / chip in: 0.5 s, ease-out, 24-30 px travel, rotation settles. Out: fade 0.3 s. Nothing bounces.
- Ink ring and underline draw on with stroke-dashoffset. Arabic never "types"; it fades up as a whole phrase.
- Light changes are the biggest moves; graphics stay calm.
- **Sound:** no music by default (much of this audience avoids it, and it reads more sincere). Bed = quiet room tone +
  soft lantern crackle; paper slide for cards, soft pen scratch for the ink ring, a low warm swell (synth pad without
  melody, or a hum) when warmth rises. If the user wants nasheed, vocals-only. VO -14 LUFS, bed at least -24 dB under it.

## 4. Story shape (61-90 s)

1. **Hook (0-4 s, cold):** a feeling the viewer already has, in "kau" voice. *"Kau dah lama berdoa. Tapi rasa macam
   tiada siapa dengar."* World cold, figure alone.
2. **Turn (4-10 s):** "Ada satu ayat yang jawab perasaan ni." Source chip in.
3. **Ayat:** Arabic appears, read in VO (the user records it or uses a qari clip they have rights to), meaning under it.
4. **KATA KUNCI:** unpack one word (root, what it means in daily Arabic, why it's that word and not another).
   Warmth rises here, on the word.
5. **Metafora / scene (the middle 30-50 s):** one everyday picture that makes the meaning felt (verse.sakinah's horse).
   Built inside the same diorama: new paper props slide in on their own layers.
6. **Ulama say (optional):** one tafsir line with its source chip (Ibn Kathir, Hasan al-Basri...).
7. **AMALAN MALAM NI (end card):** cream paper with a faint 8-point-star pattern and a thin terracotta frame. One small,
   concrete action for tonight + "Hantar pada seseorang yang..." share line.

Series ideas that fit: **Satu Kata** (one Quran word per episode), **Doa yang kita baca tapi tak faham**, **Adab Nabi ﷺ
dalam 60 saat** (tasbih beads = 5 adab), **Ayat untuk waktu susah**.

## 5. Content rules (non-negotiable)

- **Ayat text** copied from Tanzil / quran.com (Uthmani), never typed from memory or OCR'd. Check every harakat in the
  still at full size. Translation from a named Malay source (e.g. Tafsir Pimpinan Ar-Rahman) or clearly marked as
  "maksud ringkas".
- **Hadith**: number + grade from sunnah.com / dorar.net. No da'if hadith presented as a teaching. If the grade is
  disputed, don't use it.
- Khilaf matters: say "ulama ada beberapa pandangan", don't rule. No fatwa, no takfir, no politics.
- ﷺ after the Prophet's name every time (glyph U+FDFA is in Amiri).
- The user approves the script **before** anything is built; flag anything that needs an ustaz check.

## 6. Anti-AI-slop rules

No AI-generated images or video anywhere (no glowing Kaaba renders, no galaxy skies, no fake calligraphy: AI cannot
write Arabic). No stock-footage montage, no Ken Burns over pictures, no epic trailer music, no "SubhanAllah 🤯" hooks, no
emoji in captions, no robotic TTS if it mispronounces Arabic. Every element on screen must say something the VO is
saying right now. One world per video. Real typography, real sources, one idea per sentence.

## 7. Code (`lentera-style/`)

- `assets/world.js`: `createWorld(canvas, W, H)` → `render(t, warmth, {push, x, y, ly})`. Holds `PAL`, the paper
  texture, `cut(shape, mat, z)` (extrude + bevel + shadows), `archPath()` (pointed Islamic arch, used for windows, mihrab,
  sejadah, front frame), the faceless figure, lanterns (frame with arched window holes, glowing core behind), lights.
- `index.html`: overlay (beads, series, source chip, ayat + ink ring, KATA KUNCI card, caption, watermark, end card) and
  `window.__renderAt(t)`; the demo timeline is a stand-in for VO word times.
- `tools/stills.cjs` (`DSF=1` for full size) and `tools/clip.cjs <out.mp4> <secs> [fps] [dsf]` for a silent preview.
- New video: copy `lentera-style/` to `<topic>-video/`, add `beats.js` + generated `story.js` like `lighter-video/`.

## 8. Process (approval stops, per CLAUDE.md)

1. Topic + script (casual Malay, one paragraph, hook in the first two sentences, ayat/hadith with sources). **Wait.**
2. Storyboard: one still per beat at 540×960 + contact sheet. **Wait.**
3. User records VO. Transcribe for word times; build captions.
4. 540×960 preview. **Wait.**
5. Final 1080×1920 in two layers (clean plate + transparent captions), composited with ffmpeg.

## 9. Pitfalls already solved

- Camera too close made the figure cover the captions: keep camera z ≥ 16.5 and lookAt y ≈ 0.55; figure scale 0.8.
- Lantern as a plain shape read as a "white blob": cut arched windows in a dark frame and put the glowing core behind.
- Cold state too dark to read: hemisphere 0.95 + moon key 1.7 + cool window plane at 35 %.
- A lantern dead-centre at the top collides with the beads: lanterns at x ±1-2 only.
- Card Arabic word: give 30 px top margin or the fatha hits the label rule.
- Amiri Quran draws dammatain in Uthmani style (looks like a hooked dhamma): that is correct, not a bug.

---
name: ugc3-style
description: House style "UGC style 3" for TikTok affiliate / UGC talking-head edits (Malay dialogue) - dark spotlight look with kinetic three-tier type - top spotlight cone on a dark-graded talking head, frosted glass "ID badge" card that later shrinks into a tick icon, small light sans line + lemon-yellow Great Vibes script inline with sans words + a giant white-to-grey Inter ExtraBold word with yellow punctuation, word swaps on the beat, full black re-hook cards with a dot grid and rotating arcs, glass pills and tiles, spinning yellow plus signs, blur-to-sharp cuts, a quiet dark synthesised bed with big impacts only on key words. Use whenever the user says "UGC style 3", "style spotlight", "macam video class editing tu", "macam video price/value tu", or sends talking-head + B-roll product footage and wants that look. Holds the look in numbers, the process, the reusable code in ugc3-careleaf/, and the pitfalls already solved.
---

# UGC style 3: spotlight + kinetic type

Reference project: **`ugc3-careleaf/`** (Careleaf Beetroot Gummies, 36.6 s, same takes and voice as
`careleaf-gummies/`). New edits start as a copy of it. Sample still: `docs/styles/ugc3-careleaf-spotlight.jpg`.
The look was copied from a 7.5 s teaser the user sent (a promo reel for an editing class: a man in a director's chair
under one spotlight, "You're not *competing* on **price.**" → "**value.**", a black "Does your content **show** it?" card,
"Let's make it **pay.**"). **Editing style only, never its content.** The reference has no voice and no music.

The user's UGC looks: "UGC style 1" = dark clean (`ugc-affiliate-style`, `careleaf-beetroot/`), "UGC style 2" = PUNCH
(`punch-style`, `careleaf-gummies/`), **"UGC style 3" = this one.**

Everything lives in data, so a new edit means editing lists, not code:

| File | Holds |
|---|---|
| `tools/import_footage.sh` | Re-encodes uploads to 1080×1920 @ 30 fps, `-g 12`; also makes `th4_hold.mp4` (freeze of the last CTA frame). Edit its filename patterns. |
| `tools/sfx.py` | The whole synthesised sound kit (tone, tick, impact, riser, whoosh, dun, tap, bed). Re-run when the black-card times change (`BLACKS`, `BED_LEN`). |
| `tools/build.py` | `SHOTS` + `GRADES`, `MOVES`, `BLURS`, `GROUPS` (captions), black cards, `TH_WINDOWS` / `CARD_WINDOWS`, `SFX` + `KEY_HITS`. Writes `index.html` + `compositions/film.html`. |
| `NOTES.md` | Edit table and decisions; write one for every new project. |

Voice and word times come from the PUNCH project's `tools/edl.py` + `transcribe.py` (copy them from
`careleaf-gummies/` when the footage is new). Engine: **HyperFrames** (read `/hyperframes` first).

## 1. The look (keep unless the user changes it)

**Format:** 1080×1920, 30 fps. ~35 s. Hold the CTA ≥ 2 s after the last word: if the take ends, add a freeze shot.

**Picture**
- Grades (`data-color-grading` on each `<video>`, never CSS filters):
  `std` `{"contrast":0.2,"highlights":-0.22,"shadows":-0.14,"blacks":-0.18,"vibrance":-0.3,"saturation":-0.22}` + vignette 0.55;
  `bw` = std + saturation −1, contrast 0.32, vignette 0.6 (bad-news line);
  `broll` = contrast 0.24, highlights −0.4, shadows −0.22, blacks −0.26, vibrance −0.35, saturation −0.32, temperature −0.06,
  vignette 0.72 (so bright outdoor B-roll sits in the same dark world); `warm` for the product shot (saturation −0.1).
- **Spotlight** on every talking-head shot: a white cone (`clip-path` trapezoid 450–630 px at the top to 80–1000 px at
  y 1700, gradient 0.2→0, blur 30 px, `mix-blend-mode: screen`) + a lamp ellipse at the top centre.
- **Blur-to-sharp** on cuts via a `#veil` div with an animated `backdropFilter` (14–24 px → 0 in 0.3–0.4 s); footage
  blurs away (0 → 18 px) into each black card. **Frame 0 is sharp** (thumbnail): first `BLURS` entry is `(0, 0, 0, 0.01)`.
- Camera: hard punch-ins on the giant word (1.14–1.3×) with a slow drift; footage `y` pushed down 60–200 px on talking
  heads so the head sits below the type. Keep `|x| ≤ 540(s−1)`, `|y| ≤ 960(s−1)`.

**Type (the signature), every word at its spoken time**
1. Small line: **Inter Tight 400**, 66 px, letter-spacing −0.05em, shadow `0 2px 6px rgba(0,0,0,.55), 0 4px 26px rgba(0,0,0,.75)`.
   Each word fades in with blur 10→0 while its letters slide in from scattered x offsets (`((j·37 + i·11) % 11 − 5)·7` px).
   A word timed at 0 is on screen from frame 0.
2. Middle line: **Great Vibes** script, lemon **`#F8F83C`**, 132 px, **inline with small sans words** ("*umur* baru",
   "nak *bangun* pun", "ambil *3* kotak lagi"). Script words are written on left to right (`clipPath` inset 100%→0, 0.4 s);
   sans words fade in. Tokens: `(text, t, "c" | "s")`.
3. Giant word: **Inter 800**, letter-spacing −0.065em, gradient `#fff 25% → #a3a3a3`, punctuation in yellow,
   size `min(250, 800 / (0.56 × chars))`. Lands with blur 16→0 + scale 1.28→1 in 0.26 s `power4.out`, then drifts to 1.035.
- Layout: small line at `top` (≈300 on talking heads, 790–1000 over B-roll where the head is high), middle line top+50,
  giant top+205 (top+100 with no middle line), trailing small line under the giant, right-aligned.
- **Swap** (the reference's price → value): the giant word changes on its spoken beat, old one blurs out in 0.12 s
  ("5 minit" → "semput.", "kurang" → "lancar.", "5 biji" → "beetroot."). `swap=dict(giant=…, script=[…])`.
- Group exit: blur + fade 0.14 s before the next cut; a bad-news line can **slide out right with a yellow glowing streak**
  and five "dun" pulses (`streak=True`).
- Extras: hand-drawn yellow **circle** round the product name (`circle=t`), yellow **strike** through a "don't need" word
  (`strike=t`, giant dims to 55%), giant turning **white→yellow** on the CTA (`glow=True`).

**Graphics vocabulary** (all glass: `linear-gradient(170deg, rgba(255,255,255,.1–.24), rgba(255,255,255,.02–.07))`,
2 px white border at 0.2–0.32, inset top highlight, soft black shadow)
- **Glass ID-badge card** (580–780 × 1230–1500, radius 72–90, glowing white notch pill) framing the speaker: opening
  (on screen at frame 0), the middle, and the CTA. On the product turn it **shrinks into a glass icon with a tick**
  (scale 0.27, y −760, 0.42 s) that sits at the top while the name lands.
- **Loading squares:** 5 yellow squares filling one by one with ticks (opening); reused as a **meter** filling on the
  words of a benefit line ("bantu / sokong / aliran / darah / dan" → **stamina.**), placed low, never over the face.
- **Black re-hook card** (one every ~12 s): near-black radial bg, dot grid (64 px), a rotating dashed white ring,
  small lines + a glowing white→yellow giant, or **glass pills** with a yellow dot (ingredients). Footage blurs out into it.
- **Glass pills** for short feature words over footage ("Zero sugar", "Halal"); **glass tiles 1 2 3** for a count
  ("ambil 3 kotak").
- Spinning **yellow plus signs** (4 sizes) on every shot, white **swoosh** lines on big entrances, a **cursor** that glides
  and clicks the first giant word and the CTA icon, three outline **bubbles** after the product name and the CTA.
- **CTA:** glass card returns, "Tekan *beg* **kuning.**" (giant glows yellow), big glass icon with a yellow bag over the chest,
  cursor click with ring + tick, bubbles; held on a freeze frame.

**Sound** (all synthesised in `tools/sfx.py`, safe for commercial use; voice first at about −14 LUFS)
- `bed.wav` at 0.2: low A/E drone + breathing filter + soft 76 BPM sub pulse, **dropping out inside every black card**.
- `impact.wav` (sub boom) **only on ~6 key words** (`KEY_HITS`: hook, worst problem, black-card word, product name,
  main benefit, CTA). Every other giant word gets `tap.wav`. Too many booms flattens the edit.
- `tone.wav` / `tone_short.wav` (thin 1 kHz tension tone) under the opening and a black card; `tick.wav` on squares,
  pills and the click; `riser.wav` into big turns; `whoosh.wav` on blur cuts; `dun.wav` on a streak exit.
- Target mix ≈ −11.5 LUFS integrated, peak ≤ −0.7 dBFS.

## 2. Mapping a new script onto the look

Split the dialogue into groups of one breath. For each: small line = the setup words, script = one or two words with
feeling (an adjective, a number, "macam", the brand), giant = the word that carries the meaning, with its punctuation.
- **Hook** → glass card + loading squares + cursor, giant on the age / pain word.
- **Pain lines** → B-roll (`broll` grade) with a swap; the worst line in `bw` with the streak exit.
- **Symptom list** → black card 1 with the worst symptom as the glowing giant.
- **Cause line** → swap ("kurang" → "lancar.").
- **Product name** → card shrinks to the tick icon, product shot, circle round the name.
- **Comparison / number** → swap ("5 biji" → "beetroot."), tiles for counts.
- **"Tak payah X"** → B&W B-roll of X, strike through the giant.
- **Ingredients** → black card 2 with glass pills.
- **Benefit** → yellow meter filling on the words.
- **Features** → glass pills; **promo** → tiles; **CTA** → glass card + bag icon + click + freeze.

## 3. Process

The user usually approves a short preview and does not need the full-size render for a sample. Follow what they ask.

1. `cp -r ugc3-careleaf <new>`; rename `package.json` / `meta.json`; clear `assets/footage`, `assets/audio/voice.wav`.
2. Ingest with `tools/import_footage.sh <uploads>`; contact sheet each clip and note where the head is (text goes above
   it on talking heads, low over B-roll whose subject is high).
3. Voice + word times: PUNCH tools (`edl.py` snaps cuts to quiet points; `transcribe.py`). Fill `GROUPS` from the words.
4. `python3 tools/sfx.py` (after setting `BLACKS` / `BED_LEN`), `python3 tools/build.py`, `npx --yes hyperframes@0.9.44 check`.
   Fix errors (text_occluded = small line under the giant: raise `gtop`), then `snapshot --at …` at every group.
5. Preview: `render --quality draft` (~13 min for 35 s, run it in the background), scale to 540×960 with ffmpeg, send.
   Final: `render -q delivery`. Renders and footage are git-ignored (`<project>/renders/` is in `.gitignore`).

## 4. Content rules (affiliate)

Same as `punch-style` §4: keep the dialogue's meaning, no invented prices / badges / claims, health wording as spoken,
don't zoom on AI-garbled print, flag uncertain words (e.g. "Hawthorn") to the user.

## 5. Pitfalls already solved

- Fonts: Great Vibes, Inter Tight 400 and Inter 800 load by `@font-face` from `assets/fonts/` (Fontsource, OFL).
  Yellowtail looked nothing like the reference's thin calligraphy; Inter Tight 300 was too thin on a phone.
- The middle line needs `font-size` on the `.sc` wrapper, or the spaces between inline-block tokens collapse ("darahdan").
- Elements GSAP transforms must not carry a CSS `transform` (chips centre with `xPercent: -50` in the tween, swooshes
  rotate in the tween).
- Several `fromTo` on `#veil` need `immediateRender: false` on all but the first, and the first must be at t = 0.
- The opening card must not fade in, or frame 0 is empty.
- A long script word line ("aliran darah kurang") overflows at 132 px: split it into script + sans tokens or use a swap.
- `line_unread` on a swapped word (0.3 s) is expected when the speaker says both words back to back.
- Render work files land in `renders/`; keep that folder in `.gitignore` or they get committed.

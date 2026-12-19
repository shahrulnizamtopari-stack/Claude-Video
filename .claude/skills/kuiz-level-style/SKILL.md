---
name: kuiz-level-style
description: House style "KUIZ LEVEL" for vertical 7-level quiz videos (flat 2D illustrated backgrounds that change per level, a little boy in baju Melayu walking a path of seven numbered stone arches to a golden seventh gate, LEVEL N title with an orange brush underline, dark glass question card whose words light up orange as they are spoken, A-D option pills, orange 3-2-1 countdown ring with clock ticks, correct answer turns green with a tick and a big answer banner, "?/7" score bubble ending, Malay voiceover-synced, synthesised music and SFX). Use whenever the user says "style kuiz", "kuiz level", "kuiz 7 level", "macam video kuiz Malaysia tu", "macam video Kenal Malaysia", or asks for a trivia / quiz / "berapa kau tahu" video, on any topic. Reference project: kuiz-malaysia-video/ ("Kau Kenal Malaysia?"). Holds the look, the format, the process, the reusable builder and the pitfalls already solved.
---

# KUIZ LEVEL

Reference films: `kuiz-badan-video/` ("Kau Kenal Badan Sendiri?", 19 Dis 2026, 116 s, the newest: start new videos as
a copy of it) and `kuiz-malaysia-video/` ("Kau Kenal Malaysia?", 18 Dis 2026), 1080×1920, 92 s, Cartesia Malay voiceover
(`sonic-3.6`, male, speed 1.2). Format taken from an English Islamic quiz short the user liked (7 levels, illustrated, by
another creator): we keep only the **format**; questions, art and branding are our own. Watermark: **animoro studio**.
Sample stills: `docs/styles/kuiz-malaysia-hook.jpg`, `docs/styles/kuiz-malaysia-jawapan.jpg`. Cover: `kuiz-malaysia-video/cover.jpg`.

## 0. The user's standing preferences

- **Countdown = 4 s** (from "tiga" to the answer, one beat every 1.33 s). The first video's 1.6 s TTS countdown felt
  too fast. Always run `tools/pad_vo.py … --count 4` on the voiceover before timing anything (§4 step 3).
  **No extra hold after the answer** (`--hold` stays 0): a 1.5 s hold was tried and the user found the move to the
  next question too slow.
- **The background must never give the answer away** while the question is open (the first badan cut showed the ear
  bones during "tulang paling kecil ada kat mana?"). Art that shows the answer goes in the reveal layer (§2).
- Questions must be **relatable** (things people feel or do every day: wrinkly fingers, sneezing, cracking knuckles,
  blinking) and need a **trap answer** (the option most people think is right): "soalan tak best" was the verdict on plain
  fact questions. Good traps: Tunku vs Tuanku, Putrajaya vs Kuala Lumpur, Sungai Pahang vs Sungai Rajang.
- The user gives the VO script to a TTS. Give the **VO-only text** for copy-paste: no headings, no "LEVEL 1" labels, no options.
- The user may say "proceed terus final": then skip the preview stop and render straight to MP4.
- Deliver the **cover + TikTok caption** too (they asked for it after the first video).

## 1. Format (fixed)

| Beat | Content |
|---|---|
| Hook (≈8 s) | Path of arches, boy walks toward arch 1. VO: "Ramai orang Malaysia tersangkut kat soalan empat… dan hampir takde siapa dapat soalan tujuh. Jom uji, …" Captions word by word, keywords orange. |
| Level 1–4 | Title "LEVEL N" → question card + 4 options → 3-2-1 → answer (+ 1–2 short notes) |
| Break (≈4 s) | Path again, front arch is 4, HUD shows 4 dots. VO: "Masih betul semua? Tiga soalan terakhir ni, hampir takde siapa dapat." Riser into level 5. |
| Level 5–7 | Same as above; music gets a snare (more drive). |
| Outro (≈8 s) | Path, front arch is the golden gate 7, "?/7" bubble pops. VO: "Tulis markah kau dengan jujur kat komen… dan hantar video ni kat kawan yang rasa dia boleh kalahkan kau." |

Difficulty rises 1 → 7; level 4 should hold the nastiest trap (the hook promises people get stuck there).
VO per level: "Level N. [soalan]" / "Tiga… dua… satu." / "[Jawapan]. [satu ayat pendek: kenapa / bukan X]".

## 2. Look (numbers)

| Token | Value |
|---|---|
| accent orange | `#ff9a2e` (ring, dots, letter discs, underline), text `#ffb85c` |
| correct green | `#2fb36b`, border `#7fe0a8`, white tick disc |
| card | `rgba(14,15,22,.88)`, 2 px `rgba(255,255,255,.14)`, radius 30, Inter 800 50 px / 1.28, centred |
| options | 84 px pills, gap 16, Inter 700 38 px, letter disc 52 px orange with dark letter; wrong ones → opacity .32 on reveal |
| stack | left/right 64, top 700: slot 220 px (ring 150 px or answer banner) → card → options |
| title | Inter 900 150 px white at top 470 on a dark radial blob, orange brush underline draws in |
| answer banner | Inter 900 76 px `#ffb85c` on `rgba(12,10,8,.82)`, 3 px orange border, glow; notes Inter 800 34 px white below |
| HUD | top 150 left 60: dark pill "LEVEL N" + 7 dots (done = filled orange, current = orange ring) |
| logo | `assets/animoro-logo.png` (from `brand/`), 118 px wide, top 126 right 52, on a dark glass chip (`.mark`); cover: 186 px top-centre |
| captions (hook/break/outro) | Inter 900 82 px white, top 1080, keywords orange with 8 px orange underline + scale pop |
| shade | bottom 1200 px gradient to `rgba(8,8,14,.82)` behind the card |

Backgrounds are hand-written SVG in `tools/build.py` (`bg_*` functions), three parallax groups (far / mid / near)
plus a slow push. One background per level, chosen for the question's subject (stadium, river, skyline, banknotes,
palace, flag, adat house…). Flat shapes, 3–5 colours, soft gradients, no outlines. Draw only generic versions of
real objects. A `bg_*` may return six parts `(defs, far, mid, near, neutral, reveal)`: `neutral` (e.g. `qlens()`, a
magnifier with an orange "?") shows during the question, `reveal` (the art that names the answer) pops in on the answer.
Use it whenever the picture would answer the question. Real objects that are generic (banknotes carry an "*ILUSTRASI, BUKAN REKA BENTUK SEBENAR" note). The Jalur Gemilang is drawn exactly
(`flag_svg`: 14 stripes, canton over 8 stripes, crescent + 14-point star).

## 3. Motion and sound

- Scene in: fade + scale 1.06 → 1 (0.34 s); out: fade 0.18 s. Whoosh on every cut.
- Title: pop at "Level" (back.out), underline draws, out (up + fade) just before the question. Impact + brush SFX.
- Card rises 70 px at the question; options slide in from the left, staggered .08 s, soft pops.
- Spoken-word highlight: each card word turns orange with a 6 px underline, timed char-weighted across the spoken span.
- Countdown: ring pops in, arc drains from "tiga" to the answer, numbers pop on each spoken number, ring pulses,
  card shakes ±5 px. SFX: loud "tock" on each number, quiet fast clock ticks between. Music dips to 25 %.
- Reveal: ring out, correct pill green + scale bump + tick, others dim, banner pops (back.out), 3-note chime + soft hit.
- Music: `tools/make_audio.py` synthesises D-minor pluck arps + pad at 100 BPM (kick/hats from level 1, snare from
  level 5), volume 0.32 under VO; SFX bed volume 0.55. Final mix ≈ −12 LUFS.

## 4. Process

1. **Topic + 7 questions with traps** (+ a background idea per level). Check every fact; list them in `storyboard.md`. Wait for OK.
2. **VO script, copy-paste ready** (text only). The user records/TTSes it and uploads.
3. Copy `kuiz-malaysia-video/` to `<topic>-video/` (drop `renders/`, `.hyperframes/`). Transcribe with faster-whisper
   (`small`, `language='ms'`, `word_timestamps=True`; feed a numpy array, the `av` decoder in this container is broken),
   save `[[start,end,word],…]`, then **pad the countdowns**:
   `python3 tools/pad_vo.py vo.wav words.json assets/voiceover.mp3 assets/transcript.json --count 4`
   (whisper may write the countdown as "3, 2, 1." — the tool accepts digits; check it reports 21 gaps padded)
4. Edit `tools/build.py` from the **padded** transcript: `VO_LEN`, `TOTAL` (VO + ~1.8 s), `LEVELS` (lvl = "Level" word,
   qs = first question word, qe ≈ end of question, cnt = the three number words, ans = first answer word, notes),
   `REHAT_ST` (just before "Masih"), `OUTRO_ST` (just before "Tulis"), `CAPS` (hook/break/outro words + times),
   `KEY`, `ENDS`. Add or swap `bg_*` art per level (`BGS` dict); per-background motion (blink, heartbeat, bubbles)
   sits in `level_scene` under `if L["bg"] == …`.
5. `tools/make_audio.py` (in kuiz-badan-video) reads every time from `tools/timing.json`, written by build.py: no edits needed.
6. `python3 tools/build.py && python3 tools/make_audio.py`, then `npx --yes hyperframes@0.9.6 check --json` and
   snapshots (`snapshot --at …`) of every title, countdown and reveal. Fix overlaps.
7. Preview 540×960 unless told "terus final"; final: `npx --yes hyperframes@0.9.6 render -q delivery -o renders/<name>.mp4`
   (≈4 min for 92 s). One layer only: card text is part of the graphics, no separate captions pass.
8. Cover: `python3 tools/make_cover.py` (edit title lines inside), and `TIKTOK.txt` caption with hashtags.

## 5. Pitfalls already solved

- Islam topics (`kuiz-quran-video/`): never draw prophets, companions or any religious figure; Arabic is never faked,
  use geometric patterns (`girih`, `star8`) and abstract text lines (`mushaf()`). Answer hints go in the reveal layer
  (parted sea for Nabi Musa, the hoopoe with a letter for An-Naml).
- Card words are `white-space:nowrap` inline-blocks, so "Al-Quran" never breaks at its hyphen.

- Scale pulses on the ring must go on the inner `.ri` wrapper; the outer `.ring` owns the entrance (else GSAP overlap lint).
- Selectors inside a sub-composition use the scene ids (`#l6-cam .glowstripe`), never `#l6 …` (the host id is not in the template).
- Long questions (level 7 ran 5 lines) still fit with the 220 px slot; keep options ≤ 30 characters.
- The hook scene must not fade in (frame 0 is the thumbnail).
- Whisper misspells Malay names ("Serawak", "pentakberan", "Tuan ku"): only times are taken from it, all on-screen
  text comes from our script.
- Very short notes (< 0.7 s) happen when the VO is fast; padding the countdown does not fix those, a short VO pause does.

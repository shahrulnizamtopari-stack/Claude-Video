# Kajian rujukan: gaya "LABEL MERAH"

Source: two TikToks from the same profile, sent by the user on 23 Dec 2026 (576×1024, 30 fps).
**A** = "PH main politik label" (film 0–122.8 s) · **B** = "BN tarik sokongan" (film 0–174.5 s). The rest is TikTok's end card.
Status: became the `label-merah-style` skill (reference project `label-merah-demo/`). Sizes below are scaled to 1080 wide from the visible picture (≈ 510 px wide,
sitting inside a black margin of about 6 % on each side).

Confidence: ✅ measured from frames/audio · 👁 judged by eye · ⚠️ estimate, tune by ear/eye.

## 1. What makes it work

1. ✅ Near-black screen; only white and one red are bright. The eye always lands on the words.
2. ✅ No subtitles. Text is the 1–4 key words of the line, and it lands as the word is spoken.
3. ✅ Something new appears about every 1.3 s in A (94 motion events) and every 2.7 s in B (65). B feels slower for this reason.
4. ✅ Scenes average ≈ 4 s in A (≈ 30 scenes), ≈ 5.5 s in B (≈ 32).
5. 👁 Every argument becomes an object: tipping scales, label slapped on a document, stamp, cracked shield, bullet, torn contract.
6. ✅ B tags each scene with who is speaking: FAKTA / DAKWAAN / KENYATAAN / MENURUT / KOMENTAR, plus a source line.

## 2. Look

| Thing | Value |
|---|---|
| Red ✅ | `#EF331F` (A), `#EA362A` (B) |
| White ✅ | `#F0F2EF`; flat scene background `#0F1111` |
| Headline 👁 | **Anton**, upper case, tight leading. Hook about 170–180 px, normal 90–130 px |
| Small label 👁 | A: **DM Sans** bold caps, tracking ≈ 0.18em, short red bar on the left. B: **Barlow Condensed** |
| Red box 👁 | Behind the punch phrase, radius ≈ 4 px, thin padding |
| White pill 👁 | Black caps text, for neutral facts ("9 DIS · HASIL RISIKAN PDRM") |
| Background 👁 | Themed photo/AI still, desaturated, darkened to roughly 15–25 %, bottom fades to black, often blurred. Slow push ⚠️ 1–2 %/s |
| Persistent (A) ✅ | Thin red progress line at the very top, topic label top left, logo top right |
| Persistent (B) ✅ | Claim tag top left with source under it, logo top right |

Two looks, one system: **A = fast, argumentative**, flat black scenes and icons. **B = heavier, documentary**,
navy/red cinematic plates, cut-out people, real documents.

## 3. Motion (30 fps) ✅

- **Headline in:** 5–6 frames, fade + rise ≈ 25 px, ease-out. No bounce.
- **Red box in:** text and box are wiped together left → right, ≈ 6–8 frames, right after the white line.
- **Slam** (A 52.0): scale ≈ 1.28 → 1.0 with fade over 4 frames; second line 14 frames later.
- **Stamp** (A 103.2, B 71.95): outlined box, tilted 6–8°, scale ≈ 1.2–1.3 → 1.0 in 3–4 frames, half transparent on its first frame.
- **Push transition** (A): both scenes move together with motion blur, ≈ 6 frames, most of the travel in the first 3.
  Vertical (2.80, 64.47) and horizontal (10.37, 42.87). Top bar and logo do not move. Hard cuts are mixed in (12.2, 40.1, 52.0).
- **Dip transition** (B): hard cut to a near-black new plate that brightens over ≈ 5–6 frames; then tag wipe → headline → card/person.
- **News card:** fade + rise 6–8 frames, then a red underline draws under the key words. Two or three cards stack with an offset.
- **Document (B 38–40):** page in → red frame on the paragraph → two red lines → enlarged paragraph → yellow highlighter sweep
  ≈ 10 frames → red underline draws.
- **Count-up:** 0 → 49 in ≈ 9 frames, ease-out, seat dots fill in step with the number.
- **Scales:** tilt ≈ 9 frames, ease-out, on the spoken word.
- **Map:** flat grey shape + dashed red border → zoom ≈ 1 s → pulsing dot → pill → white arc.
- **Cover trick (B):** frames 0–1 are the finished title composition (gives the thumbnail), then the scene resets and builds.

## 4. Scene types

Hook title · person cut-out + name box · 3-step icon chain (white, white, red) · vertical timeline with years + numbered list ·
news-card stack · scales · document with slapped label · "X = Y" equation, later struck through · split-flag / logo ≠ logo ·
map arrest · clock question · checklist (red ✗ / green ✓) · parliament arc with counters · org chart · two portraits + connector ·
rubber stamp · cracked emblem · closing object (bullet) + one-line motto.

Story shape: claim hook (0–3 s) → "bukan X, tapi Y" → timeline of facts → "tapi kenapa…?" → strongest reveal around the middle →
flip the other side's logic → who is the real victim → two-line verdict. Pace ✅ ≈ 147 words/min, ≈ 45 short breaths in A.

## 5. Sound

Voice separated from the rest with demucs, then measured by band. Separation leaves traces, so levels are approximate.

- **Music ✅:** the *same track* in both films (constant 0.089 s offset at three points). Dark drone: sub ≈ 55 Hz (A1), quiet
  mid notes A / A♯ / D / F, no clear drum beat. Thins out for ≈ 2 s at ≈ 20, 60 and 100 s; repeats after ≈ 117 s.
  Bed + SFX sits ≈ 6–7 dB under the voice.
- **Whoosh ✅ (A, almost every scene change):** broadband noise, rises 110–190 ms, falls ≈ 60–120 ms, **peaks 60–100 ms before the cut**.
  Mono-ish. Peak ≈ −25 to −27 dBFS: felt more than heard.
- **Impact / thump ✅ (A slams and stamps; B 10 times: 0.81, 2.39, 19.33, 53.84, 71.94, 96.33, 110.96, 122.27, 167.90, 170.52):**
  click with energy up to 10 kHz for ≈ 80–100 ms + low body falling ≈ 80 → 47 Hz, low tail ≈ 300 ms, attack ≈ 20 ms.
  Peak −12 to −17 dBFS in B, ≈ −20 in A. Used **only** on title, chapter number, stamp and verdict.
- **Opening boom ✅ (A 0.06 s):** the loudest effect in the film (−6 dBFS), low body 255 → 110 Hz, tail over 1 s.
- **Riser ✅ (A 53.1–53.7 and 116.2–116.8):** noise + a tone gliding ≈ 1 → 2 kHz, into "yang paling penting" and the verdict.
- **Small ticks 👁:** very faint on a few pops. Most pills, icons and list rows have **no** sound.
- B has almost no whoosh. Its cuts are quiet and only the big words hit.

Synthesis recipe (for `make_sfx.py`):
- whoosh = band-passed noise 400 Hz–10 kHz, 150 ms ease-in, 90 ms out, placed so the peak is 80 ms before the cut
- impact = sine 80 → 47 Hz over 130 ms, 300 ms decay + 90 ms noise click (high-passed 400 Hz)
- boom = sine 180 → 50 Hz, 1.2 s decay + long filtered noise tail
- riser = 600 ms noise swell + sine 1 → 2 kHz, cut dead on the hit

## 6. Do better than the original

- 👁 The ILUSTRASI tag sits under the logo and cannot be read. Give it its own spot.
- 👁 Source lines are too small and too grey. Red text on photos is hard to read (the "Kerajaan Perpaduan" lines in B).
- 👁 B holds some screens 6–8 s with nothing new (5–11 s, 39–46 s). Aim for a change every ≤ 2 s.
- ✅ Mix is quiet. Use the house level, −13 LUFS.
- ✅ The black margin around the picture wastes space. Fill the frame, keep TikTok safe zones.
- 👁 "MENURUT SKRIP" went out as a tag: a production note leaked on screen.

## 7. Rules for our version

- Do not copy the mascot logo, handle or their music. Make our own music and SFX.
- Real people: real, credited photos only. No AI poses or invented expressions.
- Keep the FAKTA / DAKWAAN / KENYATAAN tags. A claim in the voiceover must never carry the FAKTA tag.

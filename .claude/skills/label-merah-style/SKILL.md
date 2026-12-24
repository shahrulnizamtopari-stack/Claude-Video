---
name: label-merah-style
description: House style "LABEL MERAH" for vertical argument / current-affairs explainers in pure motion graphics - near-black screen, huge white Anton words with the punch phrase in one bright red box, no subtitles (only the 1-4 key words, landing as they are spoken), dark blurred photo plates, every argument turned into an object (tipping scales, label slapped on a paper, highlighted document, rubber stamp, struck-out equation, year timeline, icon chain, news-card stack, seat arc with counters), FAKTA / DAKWAAN / KENYATAAN tags with a source line, fast blurred push transitions with a whoosh that peaks just before the cut, bass thumps only on big words, dark drone music. Use whenever the user says "Label Merah", "style label merah", "macam video popotikus / PH main politik label / BN tarik sokongan tu", or asks for a hard-hitting debate, rebuttal, "siapa salah" or fact-check explainer in that look. Reference project: label-merah-demo/. Holds the look in numbers, the component library, sound, process and pitfalls.
---

# LABEL MERAH

**Reference project: `label-merah-demo/`**, a 33 s reel with an invented story ("Ayam kena tuduh lagi") that shows the
components. The look comes from two TikToks the user sent (Dec 2026); measurements are in
`research/rujukan-label-merah/STUDY.md`. The user chose to **merge both**: the speed of the first (push transitions, icons,
scales, something new every ≈ 1.3 s) with the evidence of the second (claim tags, source lines, highlighted documents).

**Not this style:** a caption line, glass cards and blue = `merah-biru-style`; a globe = `globe-merah`; typed monospace = `readout-style`.

First real film with a voiceover: `selangor-video/` (map of a state, ballot box, news cards, empty chair, PH/PN scales).

## 1. Look (1080×1920)

| Token | Value |
|---|---|
| Red | `#EF331F`: one red element group per screen, plus the progress line |
| White / black | `#F0F2EF` / `#0F1111` |
| Headline | **Anton** caps. Hook 170–190 px, normal 100–150, lists 58–92 |
| Labels | **DM Sans** 700 caps, 28 px, 0.17em, short red bar on the left |
| Tags, list text | **Barlow Condensed** 600/700 |
| Other colours | highlighter `#FFD84A` on paper only, green `#2FBF71` for ✓ only, one party/side colour when the data needs it |
| Plate | real photo through `tools/make_plate.py`: desaturated, dark, faded bottom, usually blurred 5–11 px; slow push to 1.06 |

Persistent: red progress line at the very top, topic label (y 232, left), brand slot (y 220, right). Scene label or tag at
y 330, main content y 390–1330, nothing important below y ≈ 1400 (TikTok buttons). Left edge x 76.

**No subtitles.** The screen says 1–4 words of what the voice says. White line first, red box second, on its word.

## 2. Components (`label-merah-demo/tools/lm.py`)

All times are local seconds. `sc = film.scene(id, start, enter)`, enter = `push-up`, `push-left`, `cut`, `dip`.

| Call | Use |
|---|---|
| `plate(img)` / `flat(glow=)` | photo plate / flat black (glow = red, for the verdict) |
| `kicker`, `head`, `box`, `pill` | small label, white headline, red box (wipes in; `mode="slam"` hits), small pill `w` `r` `d` |
| `tag(kind, source)` | FAKTA, DAKWAAN …, KENYATAAN …, MENURUT …, KOMENTAR …. **FAKTA refuses to build without a source** |
| `cutout(png, …, name, sub)` | person or object cut-out with a red name box |
| `chain([(icon, text, t)])` | 3 steps, last one red |
| `timeline([(year, pill, t)])` + `numlist` | vertical red line with years, numbered reasons under it |
| `cards([...])` | news cards; `img=` for a real screenshot, `under=`/`line=` for the red underline |
| `scales(left, right, t, tilt_t)` | tips on the spoken word (`deg` < 0 = left side heavier) |
| `document(lines, hl, t, label=)` | paper with a yellow sweep per line; `label=` slaps a tilted red label on it |
| `equation(a, b, t, strike=)` | "X = Y", struck out |
| `arc(parts, total, t)` | seat/dot arc, counters fill the dots (≤ ~222 dots) |
| `checklist`, `stamp`, `versus`, `crack`, `motto` | ✗/✓ rows, tilted stamp, two portraits, cracks from a point, closing line |

Maps: take the SVG region from `siasatan-video/tools/make_map.py`; draw flat grey `#2A2E2E` with a dashed red border, zoom ≈ 1 s,
pulsing red dot, name in a red box.

## 3. Motion

Headline rise 28 px in 6 frames, no bounce. Box wipe left → right 7 frames. Slam 1.28 → 1 in 4 frames, stamp 1.3 → 1.
Push: both scenes travel together with motion blur, 7 frames, power3.out; the top bar stays still. Dip: new plate brightens in 6 frames.
- Fast argument → `push-up` / `push-left`. Verdict, joke or hard turn → `cut`. Evidence with a FAKTA tag → `dip` (no whoosh).
- Something new every ≤ 2 s; `build.py` prints any gap longer than that. Scenes ≈ 3–4 s.

## 4. Sound (all ours, synthesised)

Components log their own sound, so there is nothing to time by hand: `build.py` → `assets/cues.json` → `make_sfx.py`.

- **whoosh** on push/cut, peak ≈ 80 ms **before** the cut. **impact** on slams, scales and `box(hit=True)`. **stamp** on stamps and labels.
  **boom** on frame 0. Faint **tick / paper / marker / count** under small things.
- **riser**: `film.riser(t)` ends exactly on the hit. Maximum 2 a film: the biggest reveal and the verdict.
- Keep slams + stamps to about 1 per 12–15 s. They feel heavy because they are rare.
- **Music:** `make_music.py 12.9 28` = dark A-minor drone; the numbers are "breaths" where the bed thins out for ≈ 2 s: put
  them under a key question. Never use the reference video's track.
- `tools/mix.sh in.mp4 out.mp4 <sec> [sfx] [music]`: targets −13 LUFS with a VO; without one ≈ −17 (the hits limit it). Re-mix without re-rendering.

## 5. Story shape (60–120 s, ≈ 147 words a minute)

Claim as hook (0–3 s) → "bukan X, tapi Y" → facts on a timeline → "tapi kenapa…?" → biggest reveal near the middle → use their
logic back on them, then "kami tak kata begini, kami tunjuk" → who really loses → two-line verdict + motto.

## 6. Process

1. Research → `research/<topic>.md` with ✅/⚠️/❌ and sources. `SCRIPT.md`: beat table (words on screen, object, tag, source) + paragraph to record.
2. `cp -r label-merah-demo <topic>-video`; change `package.json`, delete the demo images, rewrite `tools/build.py`.
3. **Storyboard, then stop:** build with guessed times, `npx hyperframes@0.9.6 snapshot --at …`, one contact sheet.
4. VO in `assets/voiceover.mp3` → `npx hyperframes@0.9.6 transcribe assets/voiceover.mp3 --model small --language ms --json` →
   `assets/transcript.json`. `Film(…, transcript="assets/transcript.json", vo_len=…)`, scene starts from
   `film.word("resit")`, beats from `s.at(film.word("santan"))`. A word that is not in the transcript stops the build.
5. `python3 tools/build.py`, then `make_sfx.py` and `make_music.py`, `check --json`, snapshots. **540×960 preview, then stop.**
6. Final: `render --quality delivery --output renders/raw.mp4` (run it as a background task; with `nohup … &` it cancels itself), then `mix.sh`. Cover = a snapshot of the finished hook, `TIKTOK.txt`.
   One layer is enough (no captions).

## 6b. Raise the bar (review of `selangor-video/`, agreed with the user for every next film)

- **Plates must be the place the voice names.** The Selangor film said "Putrajaya" over a Kuala Lumpur skyline (KLCC visible). Check the
  place in every photo; no right photo → draw the skyline or use a neutral texture.
- **First 3 seconds = the story's main object**, big, from frame 0, not one word on a plate.
- **The hero object is real 3D** (Three.js; the chair in `selangor-video/cover/` is a start) with a slow camera move, not a flat icon.
- **No layout stays longer than ~4 s.** Split long explanations into two scenes that show the cause and then the release.
- **No text-only scenes.** "Tapi tunggu dulu" and "Persoalannya" get an object too (torn ballot, ticking clock).
- **A repeated object must grow** (second ballot box: papers piling up; second map: closer, with the winner's colour).

**Best answer so far: the 3D power board** (`mahathir-anwar-video/`). Real photos become sticker-edged board-game pieces on a red and black
chessboard; one tufted red chair stands for power. Pieces step, get knocked over, are jailed, join, fall through the board and take the chair.
- `tools/standee.py cut.png out.png [crop] [grey]` makes a piece (`remove-background` first; mask off leftover chair or hair shadow by hand).
- `three/scene.html` draws every shot from one `draw(t)`, t = voiceover seconds, so hits land on the word. Keep y 330-760 empty for the headline.
- Test with `node tools/shoot3d.cjs --still out.jpg t1,t2,…`, then bake clips, 3-4 processes at once (about 0.8 s a frame each). `shot()` in
  `tools/build.py` puts a clip behind a normal scene; leave 0.3 s extra for the push.
- Past = greyscale pieces, present = colour. Pieces keep the photo's own face; they are clearly cardboard, never a fake photo.
- Use 3D for about 60% of the film and real evidence (news capture, protest photo, date) for the rest.
- **3D office set** (`shuhaily-video/three/scene.html`): desk with lamp, name plate that tips over, work pass, charge folders, letter, border gate,
  dominoes, locked cabinet, scales, empty chair, all ready to reuse for any "loses the post" story. End on a light going out, no big hit.
- Running court case: only what was said in court or on record, tags DAKWAAN / MENURUT PEGUAM / KENYATAAN, "KES MASIH BERJALAN" in the top bar,
  scales that end level, no re-enactment, no names of the complainants, and never a pose that looks like a booking photo.
- **Downloaded music** (user prefers a real track over the synth drone): copy `shuhaily-video/tools/fit_music.py`. Find the track's hits and pulse grid,
  lay each hit on a cut or landing, splice on the grid, stretch at most 6 %, use the bare tail for the quote and the ending. Then `tools/mix.sh`, no re-render.
  Target in the speech band: music 12 to 15 dB under the voice, about 20 under a key quote. Track files stay in `assets/music-src/` (gitignored).
- Always check the sound of the last 3 s: the mix must not go silent when the voiceover ends (`mix.sh` pads the voice for this).
- **3D cabinet set** (`surat-video/three/scene.html`): letters piling in an in-tray, 12 chairs on tiers that turn away, four named standees,
  hourglass, block and wedge, 126-seat hemicycle with a coloured block, question cubes, surprise box. Reuse for reshuffles, votes and party splits.
- **Two-colour light: red = party, gold = royal decree** (`titah-video/three/scene.html`, `mood(k)`): same cabinet set plus palace statement on an easel, name list,
  turning gears, rubber stamp on an offer sheet, two direction signs, empty rostrum with microphones. Never use the King's photo as a prop: palace photo, document and real headlines only.
- **Hook on frame 0:** call `s.js.clear()` right after the first `box`/`head` so the text is fully visible in the very first frame (Facebook shows it as the still).
- **Unproven claims about a politician's family** (`mara-video/`): the relative is a plain grey pawn, no name, face or exam result, in the film, caption or cover. Tag the claim
  DAKWAAN with "belum disahkan", tag the narrator's opinion KOMENTAR, and do not quote a rule or grade that no official document confirms.
- **Red = claims and suits, blue = facts and answers** (`mara-video/three/scene.html`): writ, phones with blank comment lines, folder, chairman's plinth, stamp, money, balance that weighs two words.
- **Long 3D clips:** split one shot into 2-3 time ranges, render them side by side, join with ffmpeg concat; count the frames of every clip before the final render.
- **Two people of one party who disagree** (`johari-video/`): each on a platform with his position on the front, a glowing jagged crack opens between them on "berbeza" and returns under the last
  question. A party's reading of the law is tagged KENYATAAN, never FAKTA. Also in that scene file: closing curtain, law book that opens, block that jumps from KERAJAAN to PEMBANGKANG, round table, falling calendar pages.
- **Voiceovers made with TTS** may read "…" aloud as "titik": transcribe, then silence the word (`volume=0` between its two gaps) so the timing stays. Write scripts for TTS without "…".
- **`tools/shoot3d.cjs` stops at once** when the scene has a script error (it used to wait 60 s). Keep signs and props at least 5 % away from the frame edge.
- **Props that enter must not cross the text band (y 290-700):** slide them in from the side or throw them from the front. Snapshots of settled beats miss this; look at a full-film contact sheet too.
- `tools/standee.py … "erase:x,y x,y …"` removes flags or other people left in a cut-out (coordinates in output pixels). Never touch the face.
- `wa("word")` in `shuhaily-video/tools/build.py` finds a word inside the current scene, so repeated words need no count.
- Look at the frame edges: a piece parked off-screen showed as a white line when the camera drifted.

**Cover:** real photos of the people in the story (the user asked for this), in framed cards with a red name bar, one short claim in white + red
box, one 3D object. Keep the photos as separate cards, unedited faces, credit line at the bottom. Everything that matters between y 240 and
1680 (3:4 profile grid); check it at 270 px wide. Template: `selangor-video/cover/cover-tokoh.html` + `shot.cjs`.

## 7. Rules

- DAKWAAN is a claim, FAKTA is proven. Never put FAKTA on something only one side says. The other side's reply gets a scene too.
- Real people: real, credited photos (Commons or from the user), greyscale if they are "the past". No AI poses, invented expressions
  or invented quotes. Real news = the real screenshot with its outlet and date, never a made-up card.
- No insults as facts about a person ("bodoh", "pengkhianat"); stamps judge the argument ("TAK LOGIK", "TIADA BUKTI").
- Never copy the source account's mascot, name or handle.

## 8. Pitfalls already hit

- `film.word("negeri")` returns the **first** time a word is said. For a repeated word pass `n`; a beat before the scene start now stops the build.
- Real headlines: capture the article at 430 px wide, 3× scale, then stack logo + headline + photo (drop the ad gaps only). Keep outlet and date on screen.
- Red on a mid-grey plate is unreadable (2.1:1). Paper or office plates need `--level` ≈ .16–.27, night scenes ≈ .4.
- Keep one headline line ≤ ~928 px: about 14 characters at 150 px, 18 at 112 px.
- `cards(line=(x, y, w))` is measured inside the card: check that it ends with the word.
- A tag with a source needs 125 px: put the headline at y ≥ 456 under it.
- The last beat should land within 2 s of the end, or the film dies on a still.
- Photo services can refuse this machine (Pexels 401, Commons and Openverse 429 in Dec 2026). Ask the user for photos early.

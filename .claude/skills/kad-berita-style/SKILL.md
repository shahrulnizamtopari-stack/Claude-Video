---
name: kad-berita-style
description: House style "KAD BERITA" for vertical 2D/3D news-card explainers on current affairs and politics - full-bleed real photos fading into near-black ink, a red tag above a two-line giant condensed headline (white line + yellow line) that changes with every shot, animoro studio header with date and progress bar, red-and-white diagonal slash wipes, one 3D prop per beat (tear-off calendar, clock, the real statement letter with highlighter, stamps, seat chart, torn letter, A/B cards), word-by-word captions, photo credit line, "KOMEN A ATAU B" ending, Malay voiceover-synced. Use whenever the user says "kad berita", "style kad berita", "style animoro", "macam video MKT UMNO", "macam video dua tarikh bertembung", or sends a voiceover plus a media statement / news screenshots and wants a news-card video. Not a globe (globe-merah), not text-only (merah-biru-style, readout-style). Reference projects are mkt-umno-video/, bilik-mkt-video/ (with real 3D rooms; "macam video bilik MKT") and rumah-pm-video/ (real footage + globe dive into a real 3D city; "macam video rumah PM", "macam video Netanyahu"). Holds the look in numbers, the props, the process, reusable code and pitfalls.
---

# KAD BERITA

Reference film: `mkt-umno-video/` ("MKT UMNO: Dua Tarikh Bertembung", 31 Dis 2026), 1080×1920, 30 fps, 56 s, 18 shots.
The look comes from a reference video the user sent (animoro studio news cards) with the request "make it better"; what was
added is the 3D props that act out the sentence, the real letter, word-timed captions and the sound.
Stills: `docs/styles/kad-berita-mkt-*.jpg`. Plain HTML/CSS 3D + a paused GSAP timeline + a small canvas; own renderer, no HyperFrames.

Second film: `bilik-mkt-video/` ("Apa Jadi Dalam Bilik?", same day), 55 s, 19 shots. Seven of its shots are **real 3D sets** (§2b).
Use it as the copy source when the story happens inside a place nobody could film; use `mkt-umno-video/` when it is about dates and documents.

Third film: `rumah-pm-video/` ("PM Baharu Israel Duduk Hotel", same day), 63 s, 16 shots: **real footage + map animation** in this look (§2c).
Copy it for world news that happens at a real address.

## 1. Look (numbers)

| Token | Value | Use |
|---|---|---|
| ink | `#030a12` | Background; every photo fades into it |
| red | `#ff4530` | Tag, progress bar, wipe, stamps, calendar head, side 1 / option A |
| yellow | `#ffc533` | Headline line 2, hot caption words, highlighter, side 2 / option B |
| white | `#f1f5f8` | Headline line 1, spoken words |

Only these four plus the photos. Photos are darkened (`brightness(.42)`) when a prop stands in front, left bright when the
person IS the subject. A red glow comes in from the lower left edge of every photo.

Type: **Barlow Condensed 700** for headlines and numbers, **Montserrat 500 to 800** for everything else (fonts in `assets/fonts`).

| y (px) | What |
|---|---|
| 92 | Brand left (`animoro` 58 px, `STUDIO` yellow, spaced), date right 25 px |
| 221 | Progress bar, x 75 to 1005, fills over the whole film |
| 260–920 | The picture and its ONE prop (`.hero`) |
| 932 | Red tag, 28 px capitals, `TOPIK / PERINCIAN` |
| ~1010, ~1170 | Headline, two lines, 172 px, auto-shrinks to 930 px wide. Line 1 white, line 2 yellow |
| 1376 | Thin rule |
| ~1500 | Caption, one centred line, 52 px, ≤ 5 words |
| 1606 | `Foto / …` credit, 20 px |
| 1650–1920 | Empty (app buttons) |

Headline = 2 to 4 words that carry the sentence alone, muted. No full stop; a question mark only for a real question.

## 2. Props (all in `mkt-umno-video/assets/film.js`, one block per shot)

One prop per shot, and it must **act out the verb** on the spoken word. Reuse before inventing:

| Prop | Code | For |
|---|---|---|
| Calendar page | `cal(parent,x,y,"DISEMBER","31",scale)` | A date; slams in on the number |
| Tear-off calendar | shot 2 | "Wait until": pages flip past, last one punches |
| Clock with red arc | shot 1 | Length of a meeting |
| Real letter | `paper(parent,page,width,x,y,marks)` | Statement: flies in, tilts, highlighter sweeps the exact line (`marks` = `[x,y,w,h,"r"?]` in half-size scan pixels) |
| Stamp | `.stamp` + `slam(el,t,rot)` | DITANGGUH, DIGUGURKAN, TERBATAL |
| Seat chart + counter | shot 5 | A count (191 divisions = 191 dots) |
| Two portrait cards | shot 7 | People; go grey when stamped |
| Countdown ring, timeline | shots 11, 12 | Deadline; from date to date |
| Letter torn in two | shot 14 | Cancelled |
| Head-on collision, split photo | shot 15 | Two sides clash (the climax, biggest shake and burst) |
| A/B cards | shots 16+17 | The question; the spoken side glows, the other dims, both return for the pill |

| News quote card | `news(h,date,title,body)` in `bilik-mkt-video` | A report's own words, plain type, highlighter on the phrase; never a fake screenshot of the site |
| Rumour phone | `phone()` | Hearsay, generic bubbles marked *ilustrasi; goes grey when stamped |
| Warning sign and tapes | shot 8 | "Tapi hati-hati" |

Helpers: `from`, `pop`, `slam`, `shake(t,strength)`, `burst(t,x,y,n,size)`, `cut()` for a cut-out person.

## 2b. 3D sets (`bilik-mkt-video/assets/room.js`)

A shot with `room:"name"` in `story.js` gets a canvas in place of the photo; `film.js` calls `ROOM.draw(name,t,canvas)` with film time.
Ready sets: `luar` (closed doors, clock), `buka` (doors open, microphones, padlock), `kerusi` (empty chairs with nameplates), `hibrid`
(wall screen of online tiles), `keluar` (figures walk out with "?"), `soal` (push to the door), `tegang` (table splits), `suara` (hall, cards raised).
- Look at a set alone: `node tools/room.cjs out kerusi:15 kerusi:17`. Times inside a set are film times: change them with the story.
- Scene centre is shifted to y ≈ 590 so the headline never covers it. Bloom is a cheap blurred copy; keep light on wood low or the table burns out.
- Figures have no face features and stand for nobody. The credit line says `Ilustrasi 3D, bukan bilik atau orang sebenar`.
- An unconfirmed claim keeps a BELUM DISAHKAN mark on screen for its whole shot, and names no one.
- Chromium needs the WebGL arguments that are in `tools/{stills,final,verify}.cjs`; about 0.3 s per frame, so the plate takes 5 to 8 min.

## 2c. Map and real footage (`rumah-pm-video`)

**Map** (`assets/map.js`, shot key `map:"name"`): globe (Blue Marble) → three Sentinel-2 patches → a 3D quarter extruded from real OpenStreetMap
footprints. Scenes: `terjun` (dive), `apartmen`, `rumah` (dashed distance line), `iran` (country fill + arc), `undur` (years run back), `hotel` (facade).
- New place: Overpass export (`out geom`: buildings, highways, parks; ~1.3 × 1.7 km) → `geo/city.json` `{B:[[id,height,pts]],R:[[kind,name,pts]],G:[pts]}` in metres from an origin;
  EOX tiles layer `s2cloudless_3857` (2016, CC BY 4.0; the 2020 layer is non-commercial). **Tone-match each patch to its parent** (low frequencies from the
  parent, detail from the patch) or the edges show as bright squares.
- Look alone: `node tools/map.cjs out rumah:35`; `RAW=1` gives a plate without labels (used as the dim background `bandar.jpg`).
- `pin()` fades itself out near the header (top < 215) and the headline (point > 900). After any camera punch check that the label is still there.
- A distance reads best **left to right**: swing the camera until both points sit at the same height. Two or three zoom punches (`out(t,word,.4)`) per map shot.
- An address nobody reported is marked "Lokasi anggaran"; for a private home light up the street, never a building.

**Footage** (shot key `vid:[clip,frames,first,zoom from,zoom to,mode]`): `assets/clip/<name>.mp4`, split into jpegs by `tools/clips.sh`, drawn by film time.
- Crop 1080×830 from 1080p source at 1:1, above burnt-in subtitles; it fills y 120 to 950 with soft edges. A narrower crop, scaled up, is soft and cuts faces.
- 25 fps source plays frame for frame at 30 (1.2×). Drop frames after a cut inside the clip. The last frame holds.
- Old footage always carries a year label (`yr(i,t)` = ARKIB 2019), and people get a name plate the first time.
- Wikimedia: one honest descriptive User-Agent, one file at a time, wait out Retry-After, stop when refused. ffmpeg `-ss … -i <url> -c copy` takes 10 s out of a long film.

More 3D sets (`zahid-umno-video/assets/room.js`, 44 s): `sebulat` (everyone raises a yellow card), `skrin` (source name on the wall screen), `retak` (table splits),
`pengaruh` (spotlight shrinks on the chair), `undi` (glass ballot box filling), `tali` (three-strand rope with two name tags, strands snap on chosen words; the last one holds).
Set times come from `STORY.K`, so a new voiceover only needs new K values. New sets far from the room need weak spots (15 to 17), 100+ burns out.
A cut-out portrait 770 px wide at top 230 keeps the chin above the tag; add a side mask so the photo edge does not show.

Third 3D kit (`hadi-tegur-video/assets/room.js`, 55 s, no meeting room, fast to load): `umpan` (chair on a fishing hook), `tulis` (pen writing), `makkah` + `fajar`
(old desert town, chest and crown, sunrise), `sama` (= becomes ≠), `rak` (one book pulled out), `mic`, `neraca` (brass scales), `garis` (block crosses a line).
**Religious history: never draw a person, face or silhouette**; tell it with objects and landscape and say so in the credit line. Reflections come from `scene.environment`:
set `scene.environmentIntensity` per set (material `envMapIntensity` does nothing for it), otherwise matt walls turn red.
Two people in the hook = split screen with a yellow slanted line, the second one lit up on his name. Name plates go under the chin (portrait width about 730 to 870).
Wikimedia refusing downloads (429): the web-fetch agent saves the image files; check the person is the right one, names repeat across countries.

Fourth 3D kit (`kabinet-6jan-video/assets/room.js`, 58 s), motif = the minister's empty chair: `palang` (barrier lifts, chairs roll through a door), `surat` (official
stamp), `meja` (Cabinet table with name plates), `senarai` (3D checklist, dashed "?" rows for names still open), `hari` (calendars 6 to 9), `bolt` (chair bolted down), `jam`
(hourglass). Lower-third text sits on the ink fade, so lift a set with `setViewOffset` and give its signs extra emissive. Four people in the hook = four slanted strips
that light up on each name (`strips()` in `film.js`). **A partial list ("setakat ini") must say so on screen**: never imply that a person who is not named has refused.
Cut-outs with flags or crests left behind: polygons in `tools/potong_tokoh.py`.

Fifth 3D kit (`pbb-video/assets/room.js`, 63 s), for world politics, motif = one empty blue chair: `kerusi` (name plate falls off the desk), `lima` (five flag
chairs, table splits, VETO signs), `undi` (rounds counter + glass box), `halang` (flag barriers drop on a candidate), `sementara` (hanging sign), `bulan` (two
calendars fill), `masa` (year wheels roll back), `a99` (Charter opens, highlight, stamp), `glob`. Flags are drawn in `assets/flags.js`. Lessons: a glow sprite
that cuts through a surface leaves a hard line (set `depthTest=false`); stacked transparent text planes need `depthWrite=false` or they bite each other; put the
portrait's drop shadow on a wrapper, not on the masked element. Secret ballots stay "DILAPORKAN"; no UN emblem.

Sixth 3D kit (`anwar-zahid-video/assets/room.js`, 44 s), motif = a minister is a chair: `mik` (lectern full of press microphones, speech bubble, camera
flashes), `tamat` (month calendar crossed off day by day), `meja` (Cabinet table, lamps on seat by seat), `berat` (kitchen scale weighs "4 PERKATAAN", floor
cracks), `kata` (letters drop into a word), `malam` (domes on a lake, fireworks), `pintu` (one take: chairs inside, pull back, one chair left in the rain, door
shuts), `imbang` (beam scales that tip for A, then B). `CONT` in `story.js` lists cuts where the headline changes but the camera keeps moving.
Don't tint a mosque photo red behind politicians on a cover; use the government building instead.

## 2d. Cover (animoro)

The user's cover look: big cut-out face over a red-graded scene, white torn-paper edge at ~55 %, red tag, two Anton lines (cream, then yellow, each stretched to
944 px wide and 208 px tall), ANIMORO STUDIO in wide letters, near-black below. Copy `rumah-pm-video/cover/`: edit the `V` rows in `cover.html`
(tag, h1, h2, sub, people), then `node cover.cjs a b`. Make two versions, one face and two faces, and let the user pick.
- Cut out: `npm i @imgly/background-removal-node` in the scratchpad, run `potong.mjs in out.png`, then `tokoh.py cut.png out.png <scale> LR` (contrast, red rim, grain; never alter the face).
  A 480 px portrait holds up at ×2.25. A frame from the footage was softer and brought bystanders along.
- Keep tag and headline between y 1130 and 1660 so the 3:4 profile grid does not cut them. A claim the person denies gets a question mark.

## 3. Motion and sound

- 2.5 to 4.7 s per shot, cut on the first word of a phrase. Every hit lands on its word: times go in `K`.
- **Slash wipe** (0.41 s, red + white diagonal, new shot revealed behind it) only when the story turns: about 8 of 17 cuts.
  Other cuts: a short zoom with blur and brightness (0.32 s). Never the same cut everywhere.
- Text in: tag unrolls left to right, headline lines rise from a mask, rule draws. Frame 0 is already complete (thumbnail).
- Photos always drift (scale 1.06 to 1.2). Dust floats over all of it.
- `tools/make_audio.py` synthesises music (108 BPM, C minor pulse) and effects from `S`, `WIPES`, `K`. The effect lines near
  the end and `lvl()` hold a few times typed for the MKT film: **rewrite them per story**. `tools/mix.sh` ducks the music and
  lands at about −14.7 LUFS. The voiceover is never cut or sped up.

## 4. Process

1. **Facts first.** Read every line of the statement the user sent, then check each claim in the voiceover against it and the
   news. Write ✅ / no source found in `SCRIPT.md`. Tell the user about unsourced claims and date-bound lines ("hari ini"),
   offer a fix, and respect their answer. Quote the letter's own words in highlights; do not swap in a similar word.
2. **Copy the project**: `mkt-umno-video/` → `<topik>-video/` without `renders/`, `boards/frame-*`, `assets/photos/*`,
   `assets/*.wav`. Add `<topik>-video/renders/` and `<topik>-video/assets/mix.wav` to `.gitignore`.
3. **Voice** → `assets/voiceover.wav`, `python3 tools/transcribe.py assets/voiceover.wav` (~1 min; prints word indexes).
   Correct spelling in `words.js` without changing the number of entries.
4. **`assets/story.js`**: `DUR` (voice + ~1 s), `S` shot starts, `WIPES` (must be values from `S`), `K` key times, `SHOTS`
   (tag, headline, credit), `CAPS` `[first,last]` word indexes, `HOT` yellow words.
5. **`assets/film.js`**: the `BG` list (one photo row per shot), then the block per shot. Also change: `i+1!=17` near the wipes
   (the shot that continues the previous one, so its picture gets no cut effect), the date, `data-duration` and title in
   `index.html`, the frame times in BOTH `tools/board.sh` and `boards/storyboard.html` (plus its title and shot notes), the output name in
   `tools/finish.sh`. Renderer, mix and checker read `DUR` from `story.js`.
6. **Photos**: real people = real, licensed photos (Wikimedia Commons, Unsplash) with credit on screen, in `CREDITS.md` and
   in `TIKTOK.txt`. Never AI faces of real people. Look in earlier `*-video/assets/photos` first. Cut-outs: `tools/clean_cut.py`.
7. **Storyboard**: `tools/board.sh` → `boards/storyboard.jpg`, send, **stop**. Then a 540×960 preview, **stop**, unless the user
   says "proceed final".
8. **Audio**: `python3 tools/make_audio.py && tools/mix.sh`.
9. **Preflight**: `FULL=1 node tools/stills.cjs <out> t1 t2 …`, 3 per shot at 100 %, and a tiny full film
   (`node tools/final.cjs tiny.mp4 all 3 30 0.2`, ~1 min) scanned frame by frame around every cut.
10. **Final** (~2 min): `node tools/final.cjs renders/plate.mp4 plate 3` and `… renders/caps.mov caps 1` together, then
    **`node tools/verify.cjs renders/plate.mp4 plate 0.2`**, then `tools/finish.sh`. Look at a contact sheet of the MP4 before
    sending. A caption fix needs only the caps layer and `finish.sh`.
11. Send the MP4 and `TIKTOK.txt` (caption, sources, photo credits). The MP4 is not in git: say so.

Set `NODE_PATH=$(npm root -g)` if `require("playwright")` fails.

## 5. Pitfalls already hit

- **Stale tiles.** After a clip-path wipe Chromium kept old tiles: the dark gradient went missing in big blocks for whole
  shots. It shows only at full size AND in sequence, so stills and the tiny scan both look fine. `final.cjs` now
  forces a full repaint per frame; keep it, and always run `verify.cjs`. A few hundred differing px on a pulsing pill or a cut
  is normal; tens of thousands is a fault.
- `verify.cjs` ignores alpha: flatten `caps.mov` onto black with ffmpeg `overlay` before checking it, or every grey word counts as different.
- One late photo need not hold up the render: `final.cjs out plate 1 30 1 <from s> <to s>` renders one range; join ranges with ffmpeg concat `-c copy`.
- Check what is printed on clothes and walls behind a person (party names, logos): crop it out, or blur the background text and say so in `CREDITS.md`.
- **End state on the first frame.** `fromTo` with `immediateRender:false` shows an element finished until its tween starts. The
  wrapper at the top of `film.js` sets the start state; do not bypass it with raw `tl.to` on a hidden element.
- **Hide with opacity, not visibility** inside a shot: seeking back restores `visible` and the element shows through every shot.
- Bursts are cut at shot boundaries (`fx()`); a ring from the last shot over a new photo looks like a bug.
- A card that waits below the frame (`y:760`) shows faintly through the headline gradient: also set `opacity:0` until it starts.
- Fix a few seconds without a new full plate: `final.cjs fix.mp4 plate 2 30 1 <from> <to>`, then `overlay=eof_action=pass` it on the plate with `setpts=PTS-STARTPTS+<from>/TB`.
- Props must stay above y ~920 or they cover the headline; stamps must not cover a face; pills must fit 1080 px.
- Photos need `transform-origin:50% 100%`, or a zoom opens a hard ink edge above the headline.
- Cut-out people keep a coloured fringe from the old background: run `clean_cut.py`.
- Wikimedia answers 429 quickly: one request at a time with waits, standard thumbnail widths only (e.g. 1280 px).

---
name: merah-biru-3d-style
description: House style "MERAH BIRU 3D" for vertical Malay current-affairs explainers that mix three layers in one blue/red/black/white film - a real 3D simulation (Three.js toy-like train, station, people, buildings, table model), a blue-graded satellite map with pins, routes and a km counter, and Merah Biru cards, pills, big numbers and one-line captions synced to the voiceover, ending on an A or B choice for comments. Use whenever the user says "merah biru 3D", "style ECRL 3D", "macam video stesen ECRL tu", "simulasi 3D", "merah biru + map", or asks for an explainer about a place, project, route, building, accident or infrastructure issue that needs to be shown happening. For the flat version with cards only use merah-biru-style; for a map-only film use map-animation; for one object sliced open use bongkar-style. Reference project - ecrl-stesen-video/ ("Bukan di KT?!"). Holds the look, scene recipes, process, reusable code and the pitfalls already solved.
---

# MERAH BIRU 3D

Reference film: `ecrl-stesen-video/` ("Bukan di KT?!", why ECRL's Kuala Terengganu station is in Marang, 25 Dis 2026),
1080×1920, 56 s, 12 scenes. It grew out of `mufti-video/` ("12 Lawan 1": Merah Biru cards + satellite map + portrait
circles). Not to be confused with `ecrl-video/` ("RM50 Bilion, Pintu Tak Buka"), the flat 2D ECRL film in `merah-biru-style`: if the
user only says "macam video ECRL", ask which one. The user approved the result and asked for it to be saved as a style. Stills: `docs/styles/merah-biru-3d-ecrl-*.jpg`.

Colours, type, glass cards, pills and portrait circles come from **`merah-biru-style` §1–§3**: read that first. This file only
holds what is different.

## 1. What makes it this style

1. **Show it happening.** The 3D layer acts out the claim: the train arrives, the door opens, the sign flips from KUALA
   TERENGGANU to MARANG. Not a decorative model on a turntable. Each 3D shot has one action that lands on one spoken word.
2. **Three layers, one palette.** 3D for events, map for "where", cards for numbers and quotes. All blue, red, black, white.
   Red is only for the twist, the loss or the claim, and for one small prop per person (suitcase).
3. **Alternate.** Never two map scenes or two card-only scenes in a row. ECRL order: 3D hook → map → 3D → map → 3D table
   model → 3D + quote card → map → 3D → 3D → 3D → A/B dioramas.
4. **One idea per scene**, 1–8 s, with a camera that never stops moving.
5. **End on A or B**: two framed 3D dioramas of the same thing, then `A ATAU B? KOMEN ↓`. Both sides must sound reasonable.

| Layer | z-order | File |
|---|---|---|
| Blue/red blobs, grid | bottom | `tools/build.py` (`INDEX`) |
| Satellite map `#gl`, pins and lines (SVG) | | `assets/globe.js`, `assets/world.js` |
| 3D simulation `#sim` | | `assets/sim.js` (world), `assets/shots.js` (timeline) |
| Dark shade top and bottom (keeps text readable) | | `#shade` |
| Scene cards | | `tools/build.py` (`S[...]`) → `compositions/*.html` |
| Top bar and status pill, then captions | top | `INDEX`, `compositions/captions.html` |

## 2. Layout (1080×1920)

| y (px) | What |
|---|---|
| 236 | Top bar: red dot + `ECRL · ISU SEMASA`; right: blue-to-red pill holding the film's question (`KT ATAU MARANG?`) all film long |
| 318 | Kicker label |
| 370–620 | Heading (96–150 px), giant year/number (190–280 px) or pill (42 px) |
| 640–1240 | **Keep clear for the 3D or map action** |
| 1372 | Note or source line, 28 px, `#d5daee` |
| 1448 | Caption, one line, Inter 800 58 px. Spoken words turn white; key words blue or red |
| 1560+ | Empty (app buttons) |

Persistent pill = the question or status, not a countdown (unless there is a real deadline).

## 3. The 3D world

**Look:** clean toy/architectural model. Smooth lofted shapes, matte white and blue, soft shadows, navy fog, emissive windows,
a few point-like lights. People are simple rounded figures with a face, legs that walk, and one bag. Nothing photoreal, and
no real logos copied (livery is our own).

**API** (`createSim` in `assets/sim.js`): `show({hero, crowd, town, plan, homes, palms, train})` picks what is visible;
`view(keys, t)` moves the camera through `[t, px,py,pz, lx,ly,lz, fov, "l"?]`; `light(x,y,z,r)` points sun and shadow at the
action; `full(yShift)` / `draw()` render full frame; `pair(rects, each)` renders two dioramas; `walk(person, phase, amp)`;
`train.userData.door(0..1)`; `flip.rotation.x` turns the sign; `stops[]` is the table model.
Everything is a pure function of time. No random per frame, no state carried between frames.

**New topic = new props, same world.** Keep `loft`, `merge`, `canvasTex`, `person`, houses, palms, town, table model. Replace the
train and station with the topic's object (bridge, dam, plane, court, hospital).

| Shot recipe | ECRL example | Reuse for |
|---|---|---|
| Arrival + reveal | Train stops, passenger steps out, sign flips on the word "Marang" | Any "you think X, it is Y" hook |
| Travelling | Train on the viaduct, camera alongside, year or RM figure above | Timeline, cost |
| Table model | Eight stations pop up with numbers; two turn red and fall | Counts, cuts, votes, before/after |
| Plan blocks | Translucent buildings rise around the station | Promises, forecasts (say "ilustrasi") |
| Crowd waiting | People with bags on an empty kerb | Public complaints (say "dakwaan") |
| A/B dioramas | Same station in a city and in a kampung | Ending |

### Politics worlds (`kerusi128-video/`, "128 Kerusi: Bubar atau Kekal?", Dec 2026)

Second film in this style. Its `assets/sim.js` replaces the train world with five small scenes, each its own `T.Scene`; start a politics
topic by copying this project instead: `hall` (Dewan Rakyat, 222 seats; `paint(lit, rest, pulse)` lights any number of seats, white
blade = 112 simple majority), `cab` (Cabinet table, name plates light up, one seat turns red and empties), `desk` (letters land and get
stamped), `press` (lectern, reporters, flashes), `vote` (ballot box, ballots, queue). Portrait circles and an Istana photo card sit on top.
Never show the Agong as a figure. A red spotlight on blue objects goes pink: recolour the object instead. Put the A/B dimmer under the
card text, or the check reports `text_occluded` as an error.

## 4. The map

- `tools/fetch_tiles.py`: edit the two `crop(name, zoom, lon0, lon1, lat0, lat1, width)` lines: one wide patch (zoom 11) and one
  close patch (zoom 13) around the place. Then list both under `patches` in `assets/world.js` (`feather` hides the edge).
  EOX Sentinel-2 cloudless 2016, **CC BY 4.0: the credit line must be in `TIKTOK.txt`** (`assets/tex/CREDITS.md`).
- `K` = camera keys `[t, lat, lon, dist, tilt, yShift]`, `ZP` = zoom punches, `LINES` = routes, `PINS` = labels.
  Lines and pins are SVG/HTML projected from lat/lon, so they stay crisp.
- Favourite move: the pin sits on the expected place, then **runs** to the real one while the km counter counts.
- Routes without an official source are labelled `Lakaran sahaja, bukan jajaran tepat`. (OpenStreetMap/Overpass was not
  reachable from this machine.)

## 5. Process

1. Research and script. Keep a fact file in `research/`, with what is confirmed, what is claimed and what could not be checked.
   Hook in 5 s: "you" + an everyday action + the twist. Wording for claims: *didakwa*, *dilaporkan*. Do not blame one side.
2. **Stop for approval** of script/storyboard, then a 540×960 preview (CLAUDE.md). Skip them only when the user says so for
   that video ("proceed terus final").
3. `.claude/skills/merah-biru-3d-style/scripts/new_project.sh <topic>-video` copies the code without ECRL's voiceover and texts.
4. Voiceover → `assets/voiceover.mp3`, keep its speed.
   `npx hyperframes@0.9.6 transcribe assets/voiceover.mp3 --model small --language ms --json`.
5. `tools/build.py`: `VO_LEN, TOTAL`, `CUT` (scene starts from the transcript), scenes `S[...]`, `FIX` (misheard words), `LINES`
   (caption lines split by `|`, must match the words in order), `KEY_RED`/`KEY_BLUE`, `RED_BEATS`/`BLUE_BEATS`. Remove the
   ECRL-only patch `W_[-4]["text"] = …`. Then `assets/shots.js` (`SIM` windows + shots) and `assets/world.js` (map).
   Write the beats again in `tools/make_sfx.py`: one sound per visible action.
6. Look, cheap to expensive:
   `node boards/simtest.cjs <out> 0.5 t1 t2 …` (3D alone, under 1 s a still) → `boards/snap.sh <out> 1.2,3.4 5.6,7.8` (whole frame, about
   20 s for 17 stills) → `tools/check_fast.sh <workDir>` (full layout check in about 1 min). Look at stills **between** the
   beats too: door half open, sign mid-flip, scene cuts.
7. `tools/render_final.sh <name> <workDir>` **in the background** (about 15 min for 56 s). It renders a clean plate and a transparent
   caption layer, then composites. Caption change only: `SKIP_PLATE=1`.
8. Check the final: 1080×1920, right length, about −14 LUFS, `blackdetect` and `freezedetect` empty, a one-frame-per-second strip.
9. `boards/cover.html` + `node boards/cover.cjs` → `cover.jpg` (3D still from `simtest.cjs` at scale 1 saved as
   `boards/img/cover-bg.jpg`, 2–4 giant words). `TIKTOK.txt`: caption, sources, map credit, hashtags, pinned comment.

## 6. Pitfalls already hit

- `hyperframes check` on the real project renders the 3D for 448 samples and does not finish in minutes. Use `tools/check_fast.sh`:
  it works on copies with the WebGL layers at 12% size, so the text layout tested is identical.
- `text_occluded` (info) on the A/B cards is the deliberate dim of the unspoken side; `canvas_overflow` (info) on the ticket is its exit.
- Extra HTML films must live in `layers/`, not the project root, or lint reports `multiple_root_compositions`.
- `render -c compositions/captions.html` still starts the 3D page and fails. Render a copy whose `index.html` is `layers/captions.html`.
- Lofted bodies that come out as black slabs = inside-out faces: flip the index winding in `loft()`.
- Fully saturated blue on big surfaces looks like plastic: keep bodies near-white, blue as the band.
- A headline over the map can cover the pin: move the map with `yShift`, not the text. Pin labels near the right edge get cut:
  shift the camera longitude.
- 3D things below y ≈ 1400 end up under the caption; lift the camera target.
- Frame 0 is the thumbnail: the train and the ticket are already on screen at t = 0.
- No free photo of the person? Use a quote card with a mic icon, and tell the user. Never use an AI-made face.

## 7. Facts and honesty

Say on screen when something is not exact: `Ilustrasi 3D, bukan pelan rasmi`, `Lakaran sahaja`, `Dakwaan penumpang`, `Petikan ucapan · source, date`.
Quote only what was really said. Tell the user which numbers were only seen in search summaries.

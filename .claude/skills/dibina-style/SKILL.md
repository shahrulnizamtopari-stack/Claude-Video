---
name: dibina-style
description: House style "MACAM MANA DIBINA" for vertical 3D films that show how a real building, bridge or landmark was built - one continuous camera take over a realistic hazy 3D rebuild of the real site, a huge white "MACAM MANA … DIBINA?" title that breaks into slices while time rewinds, then the structure rises piece by piece in date order with a year counter, big count-up numbers with sources, cranes, boats and workers, and a "today" end card. Made in plain code (Three.js, no Blender, no HyperFrames). Use whenever the user says "style dibina", "macam mana dibina", "macam video jambatan angkat", "macam video KLCC tu", "macam video Kenyir", "macam video kereta api Bukit Besi", "macam video bumbung stadium", "macam video terowong", "macam video Bukit Bendera", "macam video Putrajaya", "macam video monorel", "macam video Kuala Kubu", "macam video landasan", "macam video kapal perang", "macam video Jungle Railway", "macam video banjir Ampang Pecah", or asks for a construction / history film of a building, tower, mosque, dam, stadium or bridge. Reference projects - jambatan-video/ (Jambatan Angkat Kuala Terengganu, city) kenyir-video/ (Empangan Kenyir, landscape) bukitbesi-video/ (Bukit Besi railway: people, train, close-ups) stadium-video/ (stadium roof collapse, investigation, night match) terowong-video/ (underground) and bukitbendera-video/ (hill railway on real map data, table model that explains how it works) and putrajaya-video/ (planned city, lake, traffic, what-if) and monorel-video/ (abandoned bridge, ageing, reopening) and kualakubu-video/ (simulated flood, broken dam, lost town, four ages of one street) and landasan-video/ (trains, relief map) and kapal-video/ (sea, warships, underwater wreck). Holds the look in numbers, the story template, the process, the reusable code and the pitfalls already solved.
---

# MACAM MANA DIBINA

Reference film: `jambatan-video/` (Jambatan Angkat Kuala Terengganu, 1080×1920, 85 s, the user's own voiceover in loghat
Terengganu, subtitles in standard Malay). The user wanted to beat an influencer's KLCC film made the same way.
Storyboard: `jambatan-video/boards/storyboard.jpg`. Script and sources: `jambatan-video/SCRIPT.md`.

## 1. Look

| Thing | Value |
|---|---|
| Camera | One take, no cuts. Keys `[t, x,y,z, lookX,lookY,lookZ, fov]` with limited tangents. Mix: eye level on the water, orbit, drone wide. |
| Light | One warm sun from the camera side + sky light, 4096 shadow map, soft contact shadow (AO). |
| Air | Height haze replaces fog: far hills nearly fade away. This gives the scale. |
| Finish | ACES, teal shadows and slightly warm highlights, faded blacks, light bloom, vignette, grain, **colour fringe that grows to the corners** and slight softness at the edge. |
| Ground | Real plan: coast, roads and landmarks traced by hand from a map. Buildings appear in the year they were really built. |
| Text | Inter only, white, thin red/cyan fringe + dark soft shadow. No boxes. A soft dark gradient sits behind the text only while it shows. |

Text layout (1080×1920): title block at y 560, lines 104 / 180 / 238 / 150 px, weight 800. Number card left 84, top 270: number 138–172 px,
label 54, detail 37, source 28. Year at y 1262 (76 px) + one small status line ("Tingkat 6 dari 15"). Subtitle centred at y 1424, 46 px.
End card at y 1170. Nothing below y 1600 (TikTok buttons).

## 2. Story template (≈75–90 s)

1. **Hook, 0–3 s:** the finished thing doing its most striking act (leaves up, ship passing). One surprising line.
2. **Title, 3–6.5 s:** "MACAM MANA / … / DIBINA?" slams in as slices. Voice asks the question, then **1.2 s of silence**.
3. **Rewind, 6.5–10 s:** the title slices fly off, years count down, the structure un-builds itself, the camera pulls up.
4. **Before:** the empty place and how people lived with it (the boat).
5. **Build:** start date and cost → base → towers → crown → the hardest part. One number card per step.
6. **Trouble:** promise against reality (target Mac 2017, 29 months late).
7. **Open:** the date, traffic, full length, the thing at work.
8. **Then / now + last line** with local pride, end card with the year and an honest note about what is estimated.

Script in the user's dialect if asked; subtitles always standard Malay. Never claim "pertama / terbesar" without checking.

## 3. Process

1. **Facts** with at least two sources each; list conflicts in SCRIPT.md. Mark estimates.
2. **Photos from the user** (all sides, from above, close-ups). Use them for shape, pattern and colour only. Never commit or show them.
3. **Script** (one paragraph for recording) → user records the voice.
4. Transcribe, put line times in `assets/timing.js`. Only add pauses, never stretch the voice.
5. Model, site, camera, text layer. **Storyboard = real frames with text** (24 in one sheet).
6. **Small moving preview for yourself** (360×640 at 6 fps, `tools/render.mjs`), tiled into sheets. It finds what stills cannot:
   lamps through the lens, empty pans, things that pop.
   **Hard stop before the 1080p render (user's rule, "jangan repeat mistake ni"):** run `tools/preflight.sh outdir` (in `terowong-video/tools/`, with
   `ground.mjs`, `scan.py`, `frames.sh`, `tile.sh`; copy all of them to a new film). It checks camera height all along every outdoor shot, makes three 1080p stills
   per shot with crops at 100 %, and scans all 30 frames a second of a tiny version. Open `whole.jpg`, every `crop_*.jpg` and each time under `odd`, fix, run again.
   Start the long render only when nothing is left. On the titiwangsa film this was skipped and the whole render had to be done twice.
7. Final: clean plate + text layer + mix, joined by `tools/final.sh`. The first film went straight from storyboard to final because the
   user said so. Otherwise follow the approval stops in CLAUDE.md.

## 4. Code (copy `jambatan-video/`, then change)

| File | What | For a new subject |
|---|---|---|
| `assets/util.js` | maths, `Quads` (boxes with UVs in metres), `bar`, `lattice`, `join`, canvas textures | keep |
| `assets/mats.js` | procedural tile, concrete, net, roof, road, facades, glass | add the subject's own pattern |
| `assets/bridge.js` | the subject. Every part has a setter: `setTower(t,h,skin,crown)`, `setDeck(side,s)`, `setLeaf(deg,stage)` | **rewrite** |
| `assets/land.js` | coast, painted ground, trees, houses, hills, dated landmarks `grow(y0,y1,…)` | **retrace** |
| `assets/site.js` | cranes, barges, boats, ship, workers, walkers, cars | reuse |
| `assets/world.js` | renderer, sky, water, haze, reflections, AO, bloom, grade | keep |
| `assets/film.js` | `CAM`, `year(t)`, build tracks. `draw(t)` is a pure function of time | rewrite the tables |
| `overlay.html` | title, number cards `ST`, year, subtitles. `setT(t)` | change the tables |
| `tools/make_audio.py` | music, effects and mix from code only (no samples) | move the event times |

**Build clock:** parts read `b`, not `t`. Forward, `b = t`. In the rewind `b` runs from the end back to the start, so the whole build
plays backwards for free.

```
node tools/shot.mjs out.jpg "film.draw(38.5)" -- 1080 1920        # one still
for k in 0 1 2 3; do node tools/render.mjs renders/plate 1080 1920 30 $k 4 & done; wait
node tools/overlay.mjs renders/text 0 2550                        # transparent PNGs
python3 tools/make_audio.py && bash tools/final.sh
```
Speed on 4 CPU cores without a GPU: about 4–5 s per 1080p frame per worker, so an 85 s film takes roughly an hour. Render from a **frozen copy**
of the project, because workers reload the page now and then and would pick up half-done edits. The render can be stopped and restarted.
After a text change only the text layer is made again.

## 5. Sound

Voice about −19 dB RMS, music about 5–9 dB under it and ducked, final −14 LUFS, peak under −1 dB. Music follows the chapters: open hook, thin
"before", drums from the first tower, half-second dip just before the big moment, then the hit. A bronze kettle sound nods to
gamelan; choose a colour that fits the place. Effects sit on real events: title hit, reversed swell in the rewind, pile strikes on the
beat, motor hum while the leaves move, ship horn, ticks under counting numbers.

## 6. Pitfalls already solved

- **Look towards the city, not the open sea.** The first camera side showed only water.
- **Dark lines in flat water** come from the AO pass. Skip AO close to the water level.
- Workers on a moving raft need `updateMatrixWorld(true)` first, or they float beside it.
- Large flat roofs look unfinished: add panel lines, plant rooms and a parapet.
- Low-poly trees: round the normals and use a leaf-speckle texture with many small crowns.
- White text on bright sky or haze is unreadable without the soft dark gradient.
- `x % n` for walkers makes the whole crowd jump at once. Use plain time.
- Camera paths over a road: keep them above the lamp arms (deck + 10 m).
- When the camera pans between two objects, pull back so both stay in frame.
- Moving instanced meshes need `frustumCulled = false`.
- JPEG frames are full range: convert explicitly to bt709 limited range or the colours shift.
- Sliced title: once the slices are home, show **one** unsliced copy, or the shadow of each slice draws a hairline across the letters.
- After the final plate, scan for one-frame flashes (mean difference between neighbouring frames against the local median). It found a cloud
  flicker on the exact frame where the rewind ends (`t > end` against `t >= end`). Re-render only the bad frames: delete them and run
  `render.mjs` again.
- Offsets used only in the rewind (water time) must be zero at both ends.
- Grain makes files big (about 160 MB). `renders/*-upload.mp4` capped at 9 Mbit/s is the one to post.

## 7. Landscape films: dams, lakes, hills, forest (copy `kenyir-video/`)

`kenyir-video/` (Empangan Kenyir, 79.5 s) is the second film. Use it, not `jambatan-video/`, when the **land itself** is the subject.
Storyboard: `kenyir-video/boards/storyboard.jpg`. Sources and forbidden claims: `kenyir-video/SCRIPT.md`.

| File | What |
|---|---|
| `tools/terrain.py` | public-domain elevation tiles (Terrarium / SRTM) → `assets/geo/*.bin`. Finds the lake, rebuilds the drowned valley under it, cuts pads and pits |
| `assets/terrain.js` | near / mid / far ground, `G.y(x,z)`, 2 m patches for close-ups, leaf-litter floor, cleared works area |
| `assets/forest.js` | hundreds of thousands of trees in 3 detail levels, dead trunks in the water, undergrowth. `hero` = trunks placed by hand near the lens |
| `assets/world.js` | reflections at **any** lake level, underwater light and bubbles, rain, lightning, haze |
| `assets/dam.js` | dam that rises layer by layer (`dl`), see-through ghost of the finished dam, spillway, power station |
| `assets/actors.js` | elephants, soldiers, workers, trucks, rafts, boats |

Lessons:

- **Real elevation data is the credibility.** Hills, river and islands come out right by themselves. Compare the lake area with the official figure.
- The lake level is one number over time. Trees die, water rises and islands appear from that number alone.
- Hook that works: **dive through the surface** in the first 2 s, title over the drowned forest, then burst out as time rewinds.
- Underwater needs things **2–4 m from the lens**; trunks 25 m away look flat. Bubbles must be tiny and cloudy. Big outlined ones look like clip art.
- Trees: many leaf cards on clumps. Smooth balls look like broccoli. Ferns and leaves get normals pointing up or they turn black.
- Show the plan as a see-through white ghost. A wire net was read as a bridge.
- Bare ground close to the lens needs drawn leaves and stones; stretched noise looks like cloth.
- Keep the lens path clear: list the trees near the path and skip them, then check height above ground for the whole film.
- Animals: one smooth skin (surface nets) moved in the shader. Ears need a curved, thin edge and must lie against the neck.
- Follow a moving subject by aiming at its own position function, not at hand-typed keys.
- Trees must change **one at a time** (random threshold per tree) when they grow, drown or are felled. A shared threshold pops the whole hill.
- A fast camera skips past sparse path samples and flies through a crown: sample the path every 0.01 s and clear 17 m around it.
- Keep the planar reflection on until the lens is really under water, or the lake turns white for a few frames.
- `(1 - exp(-k)) / k` overflows from high altitude and the haze vanishes in one frame. Use the difference of two exponentials.
- Compare sizes with a true-scale outline from data (Singapore over the lake), never from memory.

## 8. Railways, people and close-ups (copy `bukitbesi-video/`)

`bukitbesi-video/` (kereta api Bukit Besi, Dungun, 72.6 s) is the third film and has the **most realistic close-up code**. Start from it when
people, a train, a track or bare ground come near the lens. Storyboard: `bukitbesi-video/boards/storyboard.jpg`. Sources: `bukitbesi-video/SCRIPT.md`.

| File | What |
|---|---|
| `assets/people.js` | `person(kind, pose, lod)`: one smooth body with face, cloth folds, hats, tudung, songkok. Kinds (miner, work, pak, mak, boss …) × poses (stand, hold, dig 0–5, push, pole, walk 0–11, seat, lean). Made on first use and instanced; `X.who()` in `film.js` places them, `X.tool()` puts a tool in both hands |
| `assets/rail.js` | steam engine, coaches, ore wagons, diesel, 762 mm track, portal, tunnel, jetty, ship, viaduct, electric train, smoke, glows |
| `assets/gl.js` | `STONE` (crushed-stone pattern), `wear()` (dirt runs, scratches, small bumps on any vertex-coloured surface), tunnel darkness |
| `assets/terrain.js` | pebbles, ore ground with gullies, clearings with ragged edges, `G.rail(s)` smooth curve |
| `assets/forest.js` | real grass blades and ferns within 34 m, four tree detail levels |

Lessons:

- **Check stills at 1080×1920 before rendering.** Small stills hid every fault that made it look like a game.
- Never leave a flat colour: `wear()` on metal, wood and cloth, `STONE` on ballast. It is the cheapest jump in realism.
- Shader noise must wrap its cell numbers (`mod(p, 1021.0)`) before hashing. At 13 km from the origin plain hashes turn into stripes.
- Shadow bias is a fraction of the whole light depth. Work it out from the texel size, or people's shadows float a metre from their feet.
- Ground height for props must read the **same triangles** that are drawn, not a smooth formula.
- Ballast pattern runs in track coordinates (distance along, distance across), or it smears on the slope.
- Rails: 2.5 m panels on a Catmull-Rom curve. Straight 10 m panels show kinks in every bend.
- Clearings, mines and towns need a ragged outline from the air. Clean ellipses give the map away.
- Trees exist only near the railway and along the listed flight path (`FLY` in `forest.js`). Add points there when a camera move goes elsewhere.
- Render time follows triangles, not pixels. `tools/render.mjs` at 270×480, 10 fps, four workers is a good motion check; read it as tiled sheets.
- Grass and ferns grow at ground height, so they poke into a tunnel under the hill. Exclude them with `noturf` / `bare` in tunnel coordinates.
- After the full plate, look at every fast moment **frame by frame** (tunnel exits, lift-offs). Sheets every 0.2 s missed three-frame faults.
- Repair frames: render the seconds into `renders/fix`, check, then copy over the plate.
- Far trees are plain blobs without trunks. On a ridge against the sky they look like floating rocks: raise `r1` for that shot (see t 11.4–13.7).

## 9. Collapses, failures and stadiums (copy `stadium-video/`)

`stadium-video/` (bumbung Stadium Sultan Mizan, Gong Badak, 90.7 s) is the fourth film: "MACAM MANA … RUNTUH?" instead of "… DIBINA?".
Start from it when something breaks, falls or gets investigated. Storyboard: `stadium-video/boards/storyboard.jpg`.
Facts, sources, exclusions and estimates: `stadium-video/SCRIPT.md`.

| File | What |
|---|---|
| `tools/sim.mjs` → `assets/geo/fall*.bin` | the fall is worked out once (steel nodes, ground, seats) and saved, so `film.draw(t)` can play it forwards or **backwards** at any time |
| `assets/stadium.js` | bowl, seats with colour pattern, columns, two roofs of tubes and sheets, pitch, `lawn()` grass near the lens |
| `assets/film.js` | dust, loose sheets, red "stress" view of the steel, floodlight clusters, star-shaped player shadows, crowd |
| `tools/pins.mjs` → `pins.json` | screen positions for labels that point at things. **Run again after any camera change in those seconds** |
| `tools/make_audio.py` | `collapse()` crash builder; prints where the voice is least clear and any speech without a subtitle |

Lessons:

- **Failures involve real people.** Use only sourced facts, name no company or person, say what the official inquiry said and stop there.
  Anything not confirmed is left out, or marked "ilustrasi" on screen.
- The camera must still be looking when the thing lands. Hold until the hit, then leave about 0.3 s later.
- Loose debris starts from where the roof is at that moment, not from where it was, or it hangs in the air.
- Doll faces ruin a match scene. Follow the players from behind with a shallow focus.
- Light and dark stripes on flat walls usually mean faces built inside out. Test with a green (front) / red (back) material before changing shadow bias.
- Fly in **and out** of a building through its opening, never through the roof skin or the stands. Tile every whip move at step 1: three exits here
  went through concrete for 2–4 frames and no preview at 10 fps showed it.
- A time-lapse sun must ease back to the scene's own sun, or the light flicks on one frame. Compare neighbouring frames of the plate for sudden jumps.
- Hide small labels while a year counter rolls, or it shows a false year for an event.
- Voice over a crash: keep the low rumble, pull the metal down (−15 dB) only while the voice speaks. Then transcribe the finished mix with
  whisper to prove the words can be understood.
- Compare the voice with the subtitle list automatically. One whole sentence was missing here and nobody saw it on the storyboard.

## 10. Underground: tunnels, mines, machines (copy `terowong-video/`)

`terowong-video/` (Pahang–Selangor raw water tunnel under the Titiwangsa range, 106.9 s) is the fifth film: "MACAM MANA GUNUNG NI DITEBUK?".
Unlike the others it is a list of **shots** joined by rock wipes and white flashes, because no camera can fly through 44.6 km of rock in one take.
Facts, sources, exclusions and estimates: `terowong-video/SCRIPT.md`.

| File | What |
|---|---|
| `assets/inside.js` | lighting for underground: 6 local lamps (`lamp(i, pos, colour, dir, angle in RADIANS)`), a row of tube lamps, wet and dirt amounts, light glow in dusty air |
| `assets/tunnel.js`, `tbm.js` | bored rock, launch cavern, gear in 8 m bays; the boring machine with 205 m of back-up train |
| `assets/fx.js` | `jet` and `haze` (water, mist), `shards` (wall broken into real 3D pieces that land), `floorWater` (flood front), `bearing` |
| `assets/terrain.js` | real height data; `U.cut` opens the mountain, `U.drv` moves the glowing tunnel line |
| `assets/outdoor.js`, `tools/geodata.py` | KL and Langat 2 from OpenStreetMap footprints. Credit OpenStreetMap on the end card |
| `assets/dapur.js` | kitchen tap that starts and ends the film (it loops) |
| `tools/frames.sh`, `tile.sh` | stills at any film time on 4 browsers, tiled into one sheet |

Lessons:

- **Underground is dark.** The first pass was milky: too much lamp glow and exposure. Each shot now has its own `[glow, exposure]` pair in `g`.
- Look at a cut mountain **along** the range, not flat on, with dark rock, so the glowing line stands out.
- A tunnel mesh has a seam at the bottom. Hide it under a floor slab, rails, or a strip of wet silt.
- Give workers their backs or keep them far away. A face near the lens looks like a doll.
- A wall that bursts must leave a hole behind, or the pieces seem to come from nowhere.
- When the year of a scene is not known, show the span ("2009–2014"), not a rolling year.

**Faults found only by looking at finished 1080p frames (check these first next time):**
- Faint vertical stripes in the right half of smooth surfaces: the half-size contact-shadow pass sampled depth exactly on the edge between two pixels. Fixed in `terowong-video/assets/world.js` (`u0`, pixel centre). Older films still have the old line; copy the new one when starting from them.
- White slivers on far hills: gaps between height grids of different detail. Fixed with skirts (separate mesh, no shadow) in `terrain.js`.
- Camera below the ground for one frame during a fast dive: measure camera height above ground over the whole shot, not only at the ends.
- Only one waiting job may run `tools/final.sh`. Two at once write the same files and both videos come out broken. Always check the frame count of the finished MP4.
- Opening a mountain: let the near half sink away with the rock wall already behind it. Cutting it out in one go leaves a white hole at the edge.

## 11. Hills, ropeways and "how does it work" (copy `bukitbendera-video/`)

`bukitbendera-video/` (Penang Hill funicular, 87.5 s) is the sixth film: "MACAM MANA KERETA API NI PANJAT BUKIT?". Facts, sources and what was
left out: its `SCRIPT.md`. It is the best start for anything that climbs, for a real hill, and for a story that needs a working model.

- **Real place from open data.** `tools/terrain.py` turns elevation tiles and OpenStreetMap lines into three nested height grids (3 m, 40 m, 400 m),
  the exact track line, cuttings, viaduct gaps, tunnel, town mask and house footprints. The open map outlines only part of a town: low ground close to
  a mapped road is counted as town too, or the city looks like empty fields. Credit both sources on the end card.
- **Everything on the line is placed by metres along it:** `RP(s, l, h)` = s metres up the line, l metres to the right, h metres above the rails. Cameras,
  people, platforms and coaches all use it, so a change of the line moves everything.
- **Check the line for kinks before filming on it.** Print the sharpest bend per 5 m (under 1.6° is fine) and the spacing of the points. A straight tunnel
  joined to a curve needs a long smooth blend, then points spread evenly again.
- **Trees never stand in the camera's way:** `shot()` clears a 9.5 m corridor along each camera path by itself. Extra openings: `trees.clear`.
- **Camera paths with very different distances** (close, then 1.7 km away) overshoot with splines, even below ground. Move the distance on a log scale
  round a slowly moving look point instead (`far` in `assets/film.js`).
- **The table model** (`assets/model.js`): a cut-out strip of hill on a dark studio stage, the real vehicles on it, one glowing rope, wheel and motor at the
  top. Labels NAIK / TURUN / MOTOR follow the cars: `film.marks(t)` gives the world points, `tools/labels.mjs` writes `assets/labels.json`; run it again
  after every camera or timing change.
- **Carried chair, pony, porters:** poses `cl*/cr*` (pole on a shoulder), `sit`, `ride`, `horse(k)` in `assets/people.js`. The poles tilt with the slope, the
  seat hangs level under them as its own object.
- **Do not date what has no date.** While the principle is explained the corner reads "Cara kerja", during the building "1920–1923", and old scenes "Dulu".
- **Voice with long gaps:** `tools/trim_voice.py` shortens silences only; `GAPS` in `assets/timing.js` keeps the old-to-new time table, so all timings can
  still be written in seconds of the original recording with `w()`.

**Render speed with thick forest:** most of the frame time went into tree shadows, not the picture. `forest.js` now leaves out trees whose shadow cannot
reach the view and lets trees more than 45 m from the camera path cast with a lighter crown (`keep`, fixed per shot so shadows never change shape mid-shot).
A full preflight scan plus the 2,625-frame 1080p render each take more than an hour: give background jobs a two-hour limit; both resume where they stopped.
Lay the small frames out as one strip and read it against the voiceover: that is how the "gerabak baru" shot without a coach was caught before the long render.

## 12. A whole city, traffic and "what if" (copy `putrajaya-video/`)

`putrajaya-video/` (80.8 s) is the seventh film: "MACAM MANA PUTRAJAYA DIBINA?". Facts, sources and what was left out: its `SCRIPT.md`. Best start for
a city, a lake, roads full of cars, or a story that asks what would have happened otherwise.

- **Page name so nobody can reuse the film (user's choice, use it in new films too):** a small dark pill "Tahu Dok?" under the big opening title, then a faint
  "Tahu Dok?" (36 px, half see-through) on every shot, jumping between five places about every 8 s so it cannot be cropped or covered once. Hidden during the
  title and the end card. It lives in `overlay.html` (`#wm`). Text only: there is no logo file.
- **Two rewinds:** the opening one, and a second at the "what if": the finished city sinks back to plantation, then KL's traffic grows. Same tools (`undo`).
- **Say clearly what is imagined.** The corner label reads "Andaian" (with "kalau Putrajaya tak pernah dibina") through the what-if shots, and no number is given for what would have happened.
- **Places by metres:** `BV(s, l, h)` along the boulevard, `AV(a, b, h)` on the red avenue, `klW` in KL. Check that a car's sideways offset is on a lane.
- **Trees must keep off mapped roads and buildings:** the `OCC` grid in `film.js` does it for every shot. Without it trees grow on the carriageway.
- **Lines drawn on the ground** (plan of the lake and roads) share corners (`corner` in `film.js`); separate pieces leave dark notches.
- **Soil seen from 30 m up:** strong surface bumps turn into dark round spots, not relief. Keep them weak on bare earth. To find such a fault, draw the
  frame once with a flat colour: if the spots stay, the colour is not the cause.
- **Black cars** need their reflections turned down (`cars.js`), or they look grey against a bright sky.
- **Do not edit files while a full scan runs,** and do not draw stills beside it: it mixes versions and slows both. Fix everything, copy the project to a
  frozen folder, scan that copy, then render the final from the same copy.

## 13. Something built, abandoned, then used again (copy `monorel-video/`)

`monorel-video/` (74.6 s) is the eighth film: "KENAPA JAMBATAN NI TERBIAR?". Facts, sources and what was left out: its `SCRIPT.md`. Best start for a
suspension bridge, an unfinished project, or any "why is this empty" story. The title may be a question other than "macam mana ... dibina".

- **The thing that never came is a ghost:** the monorail is a see-through train of light (`X.ghost.put(s, opacity, dissolve, t, z)`) that passes in the hook and
  breaks up at the end. It is labelled "Monorel (ilustrasi)", so nobody takes it for something that happened.
- **One bridge, many ages:** all of `bridge.js` is driven by a few numbers (`gT` tower, `gC` cables, `gD` deck, `gR` walkway, `gW` paint, `old` ageing, `bN` + `lc`
  night light), so any shot can show any year without another model.
- **Twenty years in six seconds:** camera stands still, trees and city grow, concrete stains, the year counter runs; then three hard cuts closer (+1, +10, +20).
- **Corner label without a false date:** the bridge's completion year has no firm source, so building shots say "Sebelum 2004", never a year.
- **Coloured flood light** goes flat and neon fast. Keep it low, let it fade with height and differ between the faces of a leg.
- **People:** faces are crude close up. Let them walk or ride away from the camera.
- **Clear the view:** `open(c, to, k, far)` removes trees in the wedge between camera and subject.
- **Same numbers twice are a hint:** when a sound change does not move the "voice least clear" list, the fault is elsewhere (here the music, not the effects).

## 14. Floods, dams that break, a town that is no longer there (copy `kualakubu-video/`)

`kualakubu-video/` (93 s) is the ninth film: "KENAPA PEKAN NI HILANG?". Facts, sources, what the sources disagree on and what was left out: its `SCRIPT.md`.
Best start for water disasters, old Malay or mining towns, and "this place used to be ..." stories.

- **Water is simulated, not faked:** `tools/flood.py` runs a shallow-water simulation on the real ground (dam + town); the shader replays the frames
  (`assets/geo/dam.bin.gz`, `town.bin.gz`). River, pond and flood are one mesh in `water.js`. Water that falls (over the crest, jets through rotten wood) is
  `buildFalls`: thin sheets, light brown, never pure white. Big white droplets look like confetti; keep them small and few.
- **Water level for underwater tint:** set `wl` well below the camera in dam and pit shots, or the picture turns teal.
- **One street, four ages:** thatch 1883, zinc 1885, shophouses 1913, today. All from the same kit (`arch.js`, `town.js`): boxes with a surface id per vertex.
- **Height people can feel:** a red and white post with 1 ft bands, not only a number.
- **Real shop lots:** OpenStreetMap maps old shophouses lot by lot (about 6 × 25 m). `rowsOf` in `modern.js` joins lots side by side into rows. Filtering out
  "small buildings" removes the whole town centre and leaves empty fields.
- **Trees and houses:** the `tame` mask keeps today's houses and streets free of forest. When time rewinds, check each tree group's weight at both ends of the move
  (a group that starts at 0 instead of 1 makes the forest vanish in one frame; the scan does not flag it, so look at a strip of every third frame).
- **Buildings that are not there yet** must leave the shadow pass too (push their vertices far below), or their shadows lie on an empty field.
- **Walls on uneven ground** go 3-4 m below floor level, or they float when seen from the low side.
- **Legend is labelled as legend:** the white crocodile shot is cold and misty and says "Lagenda, bukan fakta sejarah". Unsure causes keep "dikatakan".
- **Plan on paper** (`desk.js`): old town crossed out, dashed arrow, new town ringed. Good for any "they moved it" story.
- **Puddles** only on flat ground close to the river; on a slope they look like patches of paint.

## 15. A story that jumps between places and a map (copy `landasan-video/`)

`landasan-video/` (95 s) is the tenth film: "SIAPA AMBIK LANDASAN NI?" (the East Coast railway line that the Japanese lifted). Facts, sources and what was left out: its
`SCRIPT.md`. Best start for trains, railways, limestone hills, war-time stories and anything told partly on a map.

- **Several places, one page per place:** `gm` Gua Musang, `ku` Guillemard Bridge, `tb` cliff viaduct in Siam, `sea` beach, `map` the relief map. `still.html?site=gm`. The list
  `CUT` in `assets/timing.js` says which place each shot uses; `render.mjs`, `frames.sh` and `ground.mjs` sort the frames by place, so a page loads only a few times.
- **Relief map** (`tools/map.py`, `assets/map.js`): real heights and the real railway line; line lengths checked against the official kilometres. `R.ec.u.on` draws the line from one
  kilometre to another, `gap` colours a stretch red, `lift` raises it off the map. Text labels come from `film.marks` through `tools/labels.mjs`.
- **Trains** (`assets/stock.js`, `X.steam / car / dsl / wag / flt`): placed by metres along the track, wheels and rods turn with the distance, smoke with `X.plume`.
- **Rails can be there or not:** `X.track(a, b, { bed, slp, rail })` takes three tests by metres, so laying, lifting and the hook (rails torn off in a wave) are one line each.
- **Stones:** within 26 m of the lens real loose stones (`stonesGeo`) lie on the ballast. A painted pattern alone looks like crazy paving at 1080p.
- **Clear view without bald ground:** `sight(c, sp, len)` removes only trees that stand between the lens and the train at any moment of the shot. Every opening is worked out for
  the whole camera path at once (`c.path`), so no tree pops while the camera moves.
- **War and forced labour:** small figures, far away or from behind, no cruelty shown, one sourced number marked "Anggaran". Every rebuilt scene says "ilustrasi".
- **Fine rock pattern close to the lens:** bend the noise only a little (0.3); more gives swirls like wood grain, none gives square dots.
- **Look at 1080p crops before anything else:** paving instead of ballast, men facing away from their tools and passengers hidden behind the door were invisible in small stills.

## 16. Open sea, ships and the sea bed (copy `kapal-video/`)

`kapal-video/` (86.5 s) is the eleventh film: "MANA PERGI KAPAL PERANG NI?" (HMS Prince of Wales and HMS Repulse, sunk off Kuantan in 1941, metal taken later).
Facts, sources and what was left out: its `SCRIPT.md`. Best start for ships, sea battles, aircraft, wrecks, divers and anything under water.

- **Sea** (`assets/ocean.js`): waves, wake, foam rings, oil and real reflections, drawn from any height. Foam edges must soften with distance or they shimmer.
- **Ships** (`hull.js`, `ships.js`): one hull function from length, width and draught; `sail(ship, x, z, dir, t, { roll, pitch, y })` floats, heels or capsizes it. `X.desAt` places escorts.
- **The same model is the ship and the wreck:** `wk` adds growth and silt, `gone` (0-1) takes the metal away. Plates go by a saved map plus a height limit, so what is left always
  stands on something. A noise threshold alone leaves pieces floating in the water.
- **Under water** (`deep.js`, `world.js`): colour comes from distance, daylight and torches. Caustics must fade out slowly, a fixed limit draws a hard line on the sand. Divers small
  and far; one close diver only from the side, in dark gear.
- **Hook:** the intact wreck loses its plates, only the hollow in the sand stays, then the title. The rewind runs the same camera back up through the surface to the ship afloat.
- **Surface turning away from the sun gets square blocks** (shadow map at a grazing angle): move the sun for that shot and give the shot `shB: 4`.
- **Rust on round things:** blend three projections (`tp`), never switch between them, or a seam runs down the side.
- **Spray, smoke, silt:** `props.js` `puffs` with the noisy sprite. Smooth round sprites look like cotton wool. Smoke leans with the wind.
- **Never switch a wreck state inside a shot** (`t > a ? .47 : .4`): the scan does not flag it. Look at a strip of every frame round each event.
- **War grave:** no bodies, no faces, nobody accused. "Disyaki" and "kata penyelam" stay in the voice and the text. Rebuilt scenes say "ilustrasi".

---
name: dron-3d
description: House style "DRON 3D" for vertical 3D "kenapa benda ni jadi macam ni" explainers about big structures and places - a detailed, film-lit architectural miniature (late-afternoon sun, lens blur, tiled roofs, old shophouses, real grass and trees, reflective river) filmed as ONE smooth drone take with no cuts, with ground cutaways that show the soil; things grow, sink, lean, snap and are rebuilt in front of the camera; the guilty part flashes RED on its word, the fix flashes ORANGE, a red arrow points at the key detail; Malay voiceover-synced with small, soft captions (warm white on a see-through dark pill, spoken word in sand). Use whenever the user says "dron 3D", "style dron", "macam video Beckett", "macam video jambatan / menara condong tu", or asks why a bridge, dam, tower, tunnel, canal, port, island or road was built that way, failed or was fixed. For one small object opened up use bongkar-style; for how an appliance works use explainer-style; for borders and countries use map-animation or map-shorts-malay. Has its own small engine (not HyperFrames), a checker and a demo.
---

# DRON 3D

One finely made miniature world, one drone that never cuts, one "kenapa". The picture explains itself: movement, two
meaningful colours, captions, and at most two or three short callouts. No charts.

The user rejected the first version (plain boxes, neon grass, empty field) as "tak professional". **Detail, natural colour and
film light are the style.** If a still looks like a cheap game, it is not finished.

The look was inspired by the "3D explainer Shorts" genre the user showed us (a skill by the YouTube creator BECKETT AI).
Engine, code and text here are our own. That zip had no licence, and **this repo is public**, so never copy files from it here.

- `engine/`: `look.js` (light, sky, surfaces, lens and film finish), `land.js` (ground, water, plants), `kit.js` (building parts, town, ground cut),
  `city.js` (traffic, highway, elevated rail, terrace houses, towers), `effects.js`, `dron.js` (camera, callouts, film), `captions.js`, `sound.mjs`, `render.mjs`, `captions.py`. Stories import everything from `'dron'`.
  three.js r170 is MIT, Inter is OFL.
- `demo/`: "Menara Condong Teluk Intan", 25.5 s, most features in about 200 lines. **Copy its structure.** No voice recorded; the word times are spread evenly.
- `references/idea-bank.md`: topics that suit the look, with what to verify.

## 1. Does the topic fit?

It needs a **physical cause that can be shown with simple shapes** and a **visible answer**. Good: structures, water, soil, wind,
ships, roads. Poor: people, politics, money, anything that needs text. If it doesn't fit, say so and name the better house style.

## 2. Process (approval stops from CLAUDE.md apply)

1. **Facts first.** Check every date, number and cause on the web, at least two sources. If the cause is disputed, word it safely
   or pick another topic. Tell the user what is exaggerated on screen (a lean, a wave), and give the sources in chat.
2. **Script** in casual Malay, about 2.3 words per second (25 s = 55-60 words, 40 s = 90, 60 s = 135). Five beats:
   hook (the strange thing, already happening) → biasa → masalah → jadi teruk → jawapan. Short sentences: each full stop is a pause the
   picture can land on. Every sentence must have something to show. End on the payoff, not "follow".
3. **Storyboard**: a table of time, line, what is seen, camera, flash. Then **wait for approval**.
4. The user records the voice (ElevenLabs MP3). Never stretch it.
5. **Build** (section 3), look at stills, fix, then send the **540×960 preview** and **wait for approval**.
6. **Final** 1080×1920. Send `renders/final.mp4`; keep `clean.mp4` and `captions.mov` for CapCut.

## 3. Build

A film is a folder at the repo root: `<topik>-video/` with `story.js`, `script.txt`, `captions.json`, `assets/voiceover.mp3`. Add
`<topik>-video/renders/` to `.gitignore`.

```bash
E=.claude/skills/dron-3d/engine; V=<topik>-video
npx hyperframes transcribe $V/assets/voiceover.mp3 --model small --language ms --json   # then save it as $V/assets/transcript.raw.json
python3 $E/captions.py $V                # captions.json + the time of every phrase   (no voice yet: add --length 25)
node $E/render.mjs $V check              # framing, camera, captions, length
node $E/render.mjs $V stills 0,3,6.5     # look at renders/sheet.jpg
node $E/render.mjs $V preview            # 540x960
node $E/render.mjs $V final              # clean plate + captions layer + final.mp4
node $E/render.mjs $V captions           # only the captions changed: no 3D re-render
```

**Second voice for a finished film (dialect, other speaker), no 3D render, about 2 minutes:** write `suara-<name>.json` (which piece of the recording goes where, see
`engine/suara.py`), run `python3 $E/suara.py $V <name> <recording>`, then `node $E/render.mjs $V voice <name>` → `renders/final-<name>.mp4`. Only pauses move; picture and
effects keep the first voice's times, captions keep their text. It needs the same sentence order and about the same length. Example: `mrt-video/suara-teganu.json`.
Voice too long for one part (long sentences early on)? Add `stretch`: that part of the picture runs a little slower and only it is rendered again (14 s took 9 minutes). Example: `kabel-video/suara-teganu.json`.

`script.txt` is the script as spoken. `[lapan belas lapan puluh lima=1885]` is spoken one way and shown another.

`story.js`, in this order (see the demo):

1. **Beats.** `const say = await voice()`, then `say('condong', 2)` is the second time that word is spoken. Tie every flash, fall and
   build to a word, so a new recording moves everything by itself. Set the duration to voice length + 0.3-0.5 s.
2. **World.** `world({ ground: grounds.sungai({ centre, half }) })`, or `darat`, `pantai`, `pulau`; `mood: 'senja'` for sunset;
   `water: 'sungai' | 'laut' | 'tasik' | false`. y is up, water is y = 0, land is about y = 3, 1 unit is about 1 metre. Keep the story within 60 units of the origin.
3. **Objects.** The main subject gets most of the work: look at photos of the real thing first, then build it with `Parts`
   (`p.add(geometry, material, move(x, y, z, turn))`, `p.at(matrix, fn)`, `p.build()`), which merges hundreds of small pieces cheaply.
   Geometry: `boxG tubeG prismG archG archFrameG`, `archWindow`, `curvedRoof`. Quick shapes: `block`, `tube`, `rods` (trusses, scaffold, cables).
   Materials: `paint(hex, { skin })` with skin `plaster kayu genting batu turap aspal logam`. Never leave a big surface as plain colour.
   Give anything that flashes its own `paint()`.
   Surroundings: `kedai(n)` (shophouse row), `rumah`, `jalan`, `car`, `boat`, `lampu`, `orang` (scale!), `trees('rimbun' | 'payung' | 'kelapa' | 'renek', n)`,
   `grass`, `forest`. Keep trees out of the sightline between the camera and the subject.
   **Opening a building (`menara-video/`):** give every outer paint the same `extra` shader that discards a front wedge above a moving height, hollow the
   shell, and add a lining, floors and brick cut faces inside. Hide the inside group while closed. The same file has a flood sheet, rain and a plumb line.
   **City and roads (`city.js`, reference `jem-video/`):** `fleet()` draws thousands of cars (`begin(); add({ x, y, z, turn, id, brake, size }); end()`),
   `motosikal`, `bas`, `lori`, `lampuJalan`, `gerbang`, `pagarJalan`, `jejambatTren`, `tren` (88 m, 4 cars), `stesen`, `teres(n)`, `bangunan`. Drive every car from
   one shared distance D(t), so gaps never close by accident. Call `followShadows()` when the world is bigger than about 100 m.
   **Junctions (`engine/trafik.js`, reference `bulatan-video/`):** a small real traffic simulation (drive on the left, give way, traffic lights, queues). `lalu.js` in the
   film holds the list of cars and the light schedule; send the same list to both junctions for a fair comparison. Numbers on screen come from `sim.passed()` and `sim.queue()`.
   Test it in node before drawing: no two bodies closer than 0, then try a few seeds and pick the clearest one. Mark the numbers "Simulasi" on screen.
   **Ground cut:** `const cut = groundCut({ half, z0, z1, depth, layers })`, then `cut.set(open, { sag, sagAt, hit })`. Set `z0` just inside the front of the
   foundation so its stone shows in the section. Ground, paving and road need `cut: true` in their paint. Use it whenever the cause is underground.
   **Long section along a route (`flush-video/`):** one cut the length of the film (`z0: 0`), the drone flies sideways along it. `carve` (GLSL) removes soil where
   tanks and pipes are; `pit.holes.value[i].set(x0, x1, z0, z1)` opens the land above a tank; `cut.set(1, { front })` slides the wall forward to close the land again
   for a bird's-eye shot. In its `story.js`: `pipe()` + `flowMat()` = half pipe with water, a surge and a blockage; `body()` = lit tank water; bubbles, bacteria,
   screw pump, settling tank, river outfall. Tanks deeper than the river need `water.material.uniforms.dryX`. Keep boxes narrow and add height on top of the box:
   a wide box leaves half the frame as plain soil.
   **Score board:** `board(t, point, [dx, dy], name, value, unit, t0, t1, { zoom, hot })`, exported by the engine.
   **Open sea like an aquarium (`kabel-video/`):** `sea.on.value = 1`, a `pit` box over everything in front of z = 0, and `sea.time.value = t`. Every surface below y = 0 then
   fades into the water and gets moving light. In its `story.js`: the soil section that follows the sea bed, the "glass" with light rays, `rope()` (bendable cable, wire),
   a cable with peeled layers and light pulses, cable ship, cargo ship, trawler and net, anchor and chain, shark, fish, and a globe with routes and a coil.
   Put the sea bed on layer 1 so it stays out of the water reflection.
   **"Not this":** `cross(t, point, r, t0, t1)` draws a red cross over a 3D point.
   **As real as possible (`terowong-video/`, "maximum realism"):** photographed materials instead of painted ones, from `engine/foto.js`: `foto(tex, {size, second, bump})` for rock, soil,
   gravel and concrete, `hutan(...)` for a forest of photographed trees (24 angles), `daratan(...)` + `fotoHeights(...)` for ground with real terrain heights (then `world({ terrain: false })`), and a
   photographed sky: pass a mood object with `sky: { map, sunAt, gain }`. `mist` (amount, top, fall, clear) adds drifting cloud. Use CC0 pictures only and list them in the film's `SUMBER.md`.
   Changed only one moment after the final? `final --patch 10-16` renders those seconds again and rebuilds the film.
   A shot may set `min` (closest distance, default 8) for a close-up, and `film3d({ light: (t) => sunAt(x, y, z, power) })` moves the sun as years pass. Two traps: fog hides wide shots, so let it
   move back with the camera (`air(d)` in `gunung.js`); and an open `pit` changes the floor under the camera, so run `check`, which reports a camera that jumps.
   **Tunnels, caves and machines underground (`mrt-video/`):** its own section wall (soil over limestone) with `CAVES` that open one by one, hold water, and fill up (`fillU`: level, tone, hot);
   a road that falls into a hollow (`voidTop` / `voidLow`, slabs, grains); half tubes with `trough()`; a tunnel boring machine that opens up by discarding z > 0 (`cutX`), puts in wall
   pieces and pushes itself forward; a shophouse opened like a doll's house; two roads compared from above. Label an invented accident "Contoh" and rewind it with `blink`.
4. **Camera.** `drone([{ t, see, turn, tilt, fill, lens }])`. Say *what must be seen* (`box3(x0,x1,y0,y1,z0,z1)`); the distance is worked out so
   nothing is cut off and the subject sits above the caption. A shot every 2-3 s, `turn` changing 15-40° each time.
5. **update(t)** sets every object from t alone: `size(obj, grow(t, at))`, `shrink`, `ramp`, `shake`, `flash(mat, t, [[at, colour]])`, `bend(mesh, fn)` (needs a
   finely divided mesh), `foam`, `burst().set(t)`, `dust().set(t)`, `streaks().set(t, amount, path)`.
6. **overlay(t)**: `blink` (rewind, impact), `label(t, point, 'Tanah lembut', from, to, [dx, dy])` for the two or three parts that need a name, and one
   `arrow` at the end. Then `film3d({...})` with the sounds, as the last call.

Sounds: `angin air derit ketuk enjin rel bara loceng` take `from, to`; `gemuruh retak hentak percik desir ting pop` take `at`; all take `gain`.
Mix: voice at -14 LUFS, effects about 16 dB under it.

   **Real trees, a city and a building site (`pokok-video/`):**
   - `pokok.js`: `rangka({ seed, tall, bole, spread, ... })` makes a tall forest tree (skeleton + leaf cards), `daun(tex, lists)` draws all leaves from one photographed sprig sheet with sway and
     shade, `kulit(tex, kulitU())` is bark that can flash or show a saw line. Give every tree group its own `kulitU()`, or they all flash. Leaves on the ground need `ikutTanah: true`, or they float over an open cut.
     Turning a crown orange makes it look dead: keep a saved tree green.
   - `dunia.js`: a pit inside a cut hill: `gali(depth, slump)` digs and collapses one side, `buka(zc)` slides the front of the land away (900 = closed; close it before a wide shot).
     The city is one instanced mesh with windows from its own size and an age per block (`bandarU.umur`), so it can shrink back to 1900 and grow again.
   - `tapak.js`: excavator, piling rig, mixer trucks, concrete pump, rows of piles, wet concrete, work lamps for a night shift (`light()` lowers sun, sky `gain` and `scene.environmentIntensity`).
   - `fov` on a shot: 46-58 with a negative `tilt` = standing at the foot of something huge and looking up. Between a close shot and a 400 m one, add a shot halfway, or the subject dips behind the caption.

   **Floods, lakes, rushing water and rain (`empangan-video/`):**
   - `laut({ level, clip, share })`: water at any height. Two sheets share one set of waves (`share`), each with its own `level(y)` per frame; `clip` is GLSL that may `discard` from `p`
     (world x, z). Every sheet's mirror draws the scene again, so turn off the one not in view with `mirror(0)`.
   - `empang.js`: `airMat()` + `jalur()` = rushing water as a grid moved in JS every frame, with streaked foam (`AIR_GLSL` `buih`): `limpahan` (spillway), `lapisan` (thin sheet over a bank),
     `arus` (torrent with a moving front). Brown underneath with broken white streaks; mostly white looks like cloth.
     `empangY(x, z, S)` is the bank's height with gullies and a breach, so mesh, kerbs, lamps and water all follow one function.
   - `dunia.js`: rain that wraps round the camera (`hujanU`), rain curtains, low cloud, streams that run downhill by themselves, paddy fields, drawdown band of a lake.
   - Stopping the world on "kejap": run waves, rain and foam on `masa(t)`, not on `t`.
   - Undoing an imagined accident: `blink` and jump the levels at the same moment, with a "Kalau ..." tag while it is on screen. Never name a real dam while showing it fail.

   **History, ships, trains and explosions (`tambak-video/`):**
   - `keadaan(t)` in `story.js` is the whole state of the causeway (front, lock, bomb gap, repair, width). `tinggi(x, z, S)` turns it into one height function, and the mound, loose rocks
     and cut face all follow it, so building, blowing up and repairing need no extra models.
   - Time jumps: `blink`, a big year tag, and one variable per era (`kotaU.umur` grows the city, `modenU.siap` sweeps today's road out along z). Label anything imagined ("Gambaran: ...").
   - `letupan(t0, at, size, seed)`: fireball, smoke lit from the upper left, spray, stones and a point light that glitters on the sea. Keep the white `blink` under 0.3 or it hides the blast.
     `asap(...)`: lasting smoke; it needs 50+ puffs at 0.6 opacity to be seen. Show blasts on structures only, never people.
   - `kapal.js`: `wap`, `tongkang`, `tongkangBatu`, `feri`, `keretapi(n)`, `barisan(n)`. Wakes come from `lautU.jejak`, filled by `apung()`.
   - For a channel or lock, film from about 60 degrees to the side (`turn: 60`): head-on, the traffic in front hides the ships.

   **Undersea works (`dasarlaut-video/`):**
   - Image storyboard first: build the real world, give `story.js` one board per second (t = 1..12), render `stills`, lay them out as numbered panels with the script line. The final film reuses all of it.
   - `buka(cut, S, {timbus})` in `dunia.js`: cut the sea across (`{ z }`), along (`{ x, mid }`) or not at all (`null`). Sweep `z` from 0 to `TUTUP` and the cut closes past the camera without a jump.
     `KTK` = rectangles left out of the water face, for hollow things that stand in it. `timbus` may be `[left, right]`, so fill rises one side at a time.
   - `selam(t, at)` in `story.js`: the drone dives through dark water with bubbles; it hides a jump between two far places or two cuts. Use it sparingly.
   - `tutup(o, wall, see, air)` in `ketul.js`: walls that roll shut, a front wall that turns to glass, and tanks that fill.
   - From kilometres up: raise `camera.near`, `hazeU.hazeRange` and `hazeU.hazeTop` with height and lower the sea about 1 unit, otherwise the shoreline flickers.

   **Side section, fast and close (`dasarlaut2-video/`)** ("belahan sisi", "macam terowong versi 2"). **The user's favourite DRON 3D look: start new videos from it unless the topic cannot be sliced or they ask for another.**
   - The subject runs along x; the whole world is sliced at `z = zc` and filmed from +z. `buka(zc, S, roof)` in `dunia.js` sets the pit box, `sea.cut` and rebuilds the cut face
     (layered soil, gravel, sand, rock) round the camera each frame. `zc = TUTUP` closes it; sweep it in about 0.3 s during a whip. Materials there have `cut: true` by default.
   - `sea.on`: everything under y = 0 behind the cut fades into teal. `sea.dry` / `sea.dryZ` = up to 5 boxes `[x0, x1, y0, y1]` of air (inside tunnels, a dry dock); without them interiors turn teal.
   - A box cut open shows its hollow back: add flat caps on the cut plane (roof and floor slabs, tank water, rubber profile), just behind z = 0.
   - Look: `gaya.mode = 'tebal'` (bold white captions, 2 to 4 words), `drone(..., { frame: [.01, .99] })` with `R(x, y, w)` boxes that fill the frame,
     `film3d({ shutter: .55 })` for motion blur. Whips of 0.4 to 0.7 s replace cuts; `check` lists them as "the camera jumps", which is fine only for those.
     Hold 0.3 s or more after each whip. Blur makes rendering about three times slower.
   - `watak.js`: workers (`pekerja`), red car, diving robot, pump room, boring machine, `zarah()` for jets, bubbles, stones, fish.
   - `daratan()` grids ignore the start of the second and later segments: put a tiny segment at every wall edge.
   **Inside buildings, with real furniture and people (`kondo-video/`).** Same side-section camera, for houses, flats, hotels, hospitals. What it adds, all reusable:
   - `model.js`: `muat(dir, name)` loads scanned furniture (`assets/perabot/`, Poly Haven) and clothed people (`assets/orang/`, MakeHuman CC0, some with two poses). `BILIK_PARS` / `BILIK_N` / `dalamS()` is a cheap room light (ceiling lamp, daylight from the open side, dark corners) that works on `foto()` materials too: pass it as `extraNormal`. It assumes floors 3.2 m apart and the back wall at z = -5; change those numbers for another building.
   - `kondo.js`: `reka(name, fn)` makes a home-made model, `letak(name, x, y, z, ry, scale, colour)` puts any model down, `susun()` every frame draws only what the camera can see and what is bigger than about 2 pixels. 40 furnished floors render as fast as an older film because of it. `paip()` draws a pipe cut in half with the water running inside (`naik`, `turun`, `panas`, `sejuk`, `keruh`), `tangki()` a panel tank with a cut water face.
   - New people or furniture: `alat/orang.py`, `alat/gltf.cjs`, `alat/tex.py` (set `KERJA` to the folder with the downloads).
   - Lessons: a face close-up needs `min: 0.4` in the shot; lay captions on the chest (`gaya.mid = 1470`), not on the face; spray looks like water only as thin streaks turned along their own path, never as balls; red water must be dark in the shader or it turns pink; nothing may pop into view (mud grows, people switch on while outside the frame).

   **Smoke, fire, lifts and stairs (`api-video/`).** The kondo tower with a lift shaft, a fire escape stair and fire doors. Reusable:
   - `asap.js`: `asap(zones)` every frame, after the camera moved. A zone is a box filled with thin sheets that read one repeating 3D noise, so people sink into the smoke by themselves. Kinds: `bilik` (from a source, along the ceiling, then sinks; `c: [source x, source y, reach, lower edge]`), `lajur` (rises in a shaft; `c: [foot, 0, top, 0]`), `lantai` (wells up from a floor), `api` (flames; `c: [x, foot, half width, height]`). `kepul(n)` makes puffs that face the camera, for gaps and under doors: keep them soft and many, hard ones look like mould.
   - `bangunan.js`: `letakKabin(y, lamp)`, `bukaLif(floor, 0..1)`, `bukaKabin`, `bukaDaun(floor, degrees)`, `turunTangga(floor, floors walked)`, `taruh(name, on, x, y, z, turn, pose)` for the eight new people (coughing, walking down, pushing a door, kneeling, phoning at a window; made by `kondo-video/alat/orang.py`). `bilikU.api` is the light of the fire, `bilikU.kabin` the lamp of the cabin.
   - `assets/perabot`, `assets/orang1` and `assets/tex` are links into `kondo-video/`, so nothing is stored twice.
   - Sounds `bara` (fire) and `loceng` (alarm bell), both with `from, to`.
   - Lessons: never show victims, let the smoke close over the scene; two copies of one person share a geometry, so convert its poses only once (`g.userData.siap`); a colour that must read as red needs the whole object recoloured at once, a half mix of blue and red turns purple. Blurred whips through smoke make this look slow to render: allow more time than for kondo.

   **Night, suspense and a detective story (`guli-video/`).** The same kind of flat at 3 a.m.: dark rooms, lit windows, one lamp that follows the story. Reusable:
   - `dunia.js`: `siang(0..1)` turns the whole world from night to day and back; `bangunan(..., { malam: true })` lights the city windows (`malamU`). `bilikU.L[...]` dims or lights each room by itself (`LAMPU` names them).
   - `suluh(x, y, z, aim..., colour, power, angle, beam, [beam x, top, z, radius, height])` in `story.js`: one shadow lamp moved from scene to scene, with an optional visible cone. Put the lamp in front of a face and the cone above it: a lamp straight overhead draws a moustache under the nose.
   - `lantun(start, length, height, n)` gives bounces that get shorter and lower; the same list drives a marble, a jumping pipe (`lompat(floor, h)`), the rings in the concrete (`bilikU.pukul`, `bilikU.gel`) and the sound (`tuk(list)`), so eye and ear always agree.
   - `rumah.js`: `U.belah` slides the false ceiling open, `U.kejut` is the red pressure shock running along the pipe, `bukaDaun`, `baringkan(name, floor, on, pose)` for people in bed, `rambut` (long hair over a face), a guard's cap.
   - `person(..., muka=[{}, {}])` in `alat/orang.py` gives each pose its own face (eyes shut, eyes wide, cheeky).
   - Sounds: `guli` (glass marble), `tok` (knuckles), `dentum` (pipe on its hook), beds `jengkerik` (crickets) and `seram` (uneasy hum).
   **Something that falls or races, seen from beside it (`kabel-lif-video/`).** A lift whose ropes snap, in the same cut-open tower. Reusable:
   - **Camera rides with the thing:** `drone(shots, { ride: (t) => ({ x: 0, y: yk(t), z: 0, turn: 0 }) })`; shots marked `on: true` are relative to it, the others stay in the world. Without `ride`, the camera
     interpolates in world space and loses anything fast. One function `yk(t)` holds the height for the whole film; the floors behind give the speed, `shutter: .55` the blur.
   - Hold the rider until about 0.55 s before a whip to a far place, or the frame shows a second of empty shaft.
   - `menara.js`: six ropes that snap one by one, safety wedges that bite the rail with sparks (`percik`), speed governor whose arms fly out, drum brake (red = failed, orange = the answer), counterweight, landing doors, concrete dust.
   - People: `gayut` (calm to braced), `lompat` (crouch to jump), `baring` (lying, shoes on), `himpit` (arms over the head), `leka` (walks while looking at a phone), made by `kondo-video/alat/orang.py`. Blink the lamp for 0.1 s when the pose changes model.
   - The same noun comes back often ("lif", "kabel", "brek")? `say(word, n)` counts whole words over the whole script, and `dua-dua` is one word: count again after every change to the captions.
   - Sounds: `tang` (a steel rope snaps), `gesek` (bed, steel jaws on a rail).
   - Story shape worth repeating: eerie hook, three suspects each crossed out with a joke, the cut that shows the real cause, an honest "not proven 100%", and a twist that points at the viewer.

   **Open sea and long bends (`jambatan-video/`):**
   - `laut.js`: `const sea3 = laut({ height, wind, toward, deep, shoal, pars, foam, uniforms })`, then `sea3.set(t, camera)` in `update()`. Waves from a wind spectrum, reflections
     of sky and objects, sun glitter. `foam` is GLSL: raise `fo` (white water) or `calm` (smooth wake) from `p` (world x, z). Use `world({ water: false })`, `camera.far = 24000` and
     `sky: { map, horizon: true }`, which gives haze in the colour of the photographed horizon (`hazeU.hazeRange`, `hazeU.hazeTop`; set `scene.fog = null`).
   - A sea cut open like an aquarium: `buka(zc)` and `kaca(sea3)` in `dasar.js` (the waterline follows the real waves).
   - `warp: { uniforms, pars, code }` on `paint` / `foto` moves vertices `p` and turns normals by `turn`: a 5 km bridge modelled straight and bent live, or rubber that shears.
     Give such meshes a matching `customDepthMaterial`, and compute the same curve in JS for traffic (`jalan(x, z)`).
   - `drone(shots, { ride })`: shots with `on: true` are filmed relative to a moving thing (`ride(t)` gives `{ x, y, z, turn }`), so the drone can follow a car and leave it again without a cut.

## 4. The look

- **Never cut, never fade.** Change the world in front of the camera. After the hook, a `blink` can rewind time.
- **Red = punca masalah, orange = jawapan.** One flash per idea, on its word. No other colour coding.
- Natural, slightly faded paint colours (`COLOR`), warm low sun from the left, blue shade. Nothing neon except the two flashes.
- Long lens (30°), low tilt (6-15°), soft background. High tilts make it look like a map and empty the frame.
- Fill the frame: street, people, lamps, trees, river behind the subject. An empty field is the quickest way to look amateur.
- No logos, no signs, no text in the world.
- Things are built piece by piece from the ground or from one end, with the small overshoot in `grow`.
- Leave 0.5-1 s of calm after something breaks.
- First frame is already the strange thing. Make the last shot equal the first and return objects to that state, so it loops.
- Small life in the background (cars, a boat, palms), never on the subject's side of the frame.

## 5. Before sending

- `check` passes, and you have **looked** at stills for every beat. `check` knows framing and camera, not whether it looks right.
- On each still: does the picture say the sentence without the caption? Nothing floating, nothing half sunk by accident.
- Watch a 1-frame-per-second strip of the preview for pops between beats.
- Thin parts poking through a roof or wall show up as dark specks: check one still at full size (`stills 5 --size 1080`).
- Trees or people floating over an open ground cut: `groundCut` hides groups by itself, but plants must be kept out of it.
- Slow render: count triangles before blaming the effects. Plants are the usual cause.
- A hidden object needs `size(obj, 0)` or `visible = false`, both before it is built and after it is gone.
- Roads and other strips longer than about 100 m: cut them into 25 m pieces (`strip` in `jem-video/story.js`), or hairlines show over the cars.
- `say('jadi')` finds the FIRST time a word is spoken, also inside another sentence. Give the number for repeated words; `check` catches most slips.
- Look at one hook still at 1080 and zoom in before the final: brake lights, faces and shadows only show their faults there.
- Captions: 46 px, warm white on a see-through dark pill, spoken word in soft sand (`engine/captions.js`). The user asked for smaller and less contrast than the house white pill with the blue box; do not go back to it here.

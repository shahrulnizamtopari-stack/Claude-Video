---
name: dron-3d
description: House style "DRON 3D" for vertical 3D "kenapa benda ni jadi macam ni" explainers about big structures and places - bright daylight toy-like world (grass, blue reflective river or sea, small houses, trees, cars, boats) filmed as ONE smooth drone take with no cuts; things grow, sink, lean, snap and are rebuilt in front of the camera; the guilty part flashes RED on its word, the fix flashes ORANGE, a red arrow points at the key detail; Malay voiceover-synced with the white-pill captions. Use whenever the user says "dron 3D", "style dron", "macam video Beckett", "macam video jambatan / menara condong tu", or asks why a bridge, dam, tower, tunnel, canal, port, island or road was built that way, failed or was fixed. For one small object opened up use bongkar-style; for how an appliance works use explainer-style; for borders and countries use map-animation or map-shorts-malay. Has its own small engine (not HyperFrames), a checker and a demo.
---

# DRON 3D

One bright little world, one drone that never cuts, one "kenapa". The picture explains itself: no labels, no charts,
only movement, two meaningful colours and captions.

The look was inspired by the "3D explainer Shorts" genre the user showed us (a skill by the YouTube creator BECKETT AI).
Engine, code and text here are our own. That zip had no licence, and **this repo is public**, so never copy files from it here.

- `engine/`: `dron.js` (world, kit, camera), `captions.js`, `sound.mjs`, `render.mjs`, `captions.py`. three.js r170 is MIT, Inter is OFL.
- `demo/`: "Menara Condong Teluk Intan", 25.5 s, all features in about 150 lines. **Copy its structure.** No voice recorded; the word times are spread evenly.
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

`script.txt` is the script as spoken. `[lapan belas lapan puluh lima=1885]` is spoken one way and shown another.

`story.js`, in this order (see the demo):

1. **Beats.** `const say = await voice()`, then `say('condong', 2)` is the second time that word is spoken. Tie every flash, fall and
   build to a word, so a new recording moves everything by itself. Set the duration to voice length + 0.3-0.5 s.
2. **World.** `world({ ground: grounds.sungai({ centre, half }) })`, or `darat`, `pantai`, `pulau`; `mood: 'senja'` for sunset;
   `water: false` when dry. y is up, water is y = 0, land is about y = 3, 1 unit is about 1 metre. Keep the story within 60 units of the origin.
3. **Objects.** `block`, `tube` (both stand on their base), `group`, `put(obj, x, y, z)`, `rods` (trusses, scaffold, cables), `house`, `tree`,
   `car`, `boat`, `scatter`. Give anything that flashes its own `paint()`.
4. **Camera.** `drone([{ t, see, turn, tilt, fill }])`. Say *what must be seen* (`box3(x0,x1,y0,y1,z0,z1)`); the distance is worked out so
   nothing is cut off and the subject sits above the caption. A shot every 2-3 s, `turn` changing 15-40° each time.
5. **update(t)** sets every object from t alone: `size(obj, grow(t, at))`, `shrink`, `ramp`, `shake`, `flash(mat, t, [[at, colour]])`, `bend(mesh, fn)` (needs a
   finely divided mesh), `foam`, `burst().set(t)`, `streaks().set(t, amount, path)`.
6. **overlay(t)**: `blink` (rewind, impact) and one `arrow` at the end. Then `film3d({...})` with the sounds, as the last call.

Sounds: `angin air derit ketuk` take `from, to`; `gemuruh retak hentak percik desir ting pop` take `at`; all take `gain`.
Mix: voice at -14 LUFS, effects about 16 dB under it.

## 4. The look

- **Never cut, never fade.** Change the world in front of the camera. After the hook, a `blink` can rewind time.
- **Red = punca masalah, orange = jawapan.** One flash per idea, on its word. No other colour coding.
- Clean, slightly toy-like shapes in white, brick red and wood; no logos, no signs, no text in the world.
- Things are built piece by piece from the ground or from one end, with the small overshoot in `grow`.
- Leave 0.5-1 s of calm after something breaks.
- First frame is already the strange thing. Make the last shot equal the first and return objects to that state, so it loops.
- Small life in the background (cars, a boat, palms), never on the subject's side of the frame.

## 5. Before sending

- `check` passes, and you have **looked** at stills for every beat. `check` knows framing and camera, not whether it looks right.
- On each still: does the picture say the sentence without the caption? Nothing floating, nothing half sunk by accident.
- Watch a 1-frame-per-second strip of the preview for pops between beats.
- Tilting a disc or slab sinks one side: raise it, or cut a hole in what is around it (the demo's paving is a ring).
- A hidden object needs `size(obj, 0)` or `visible = false`, both before it is built and after it is gone.

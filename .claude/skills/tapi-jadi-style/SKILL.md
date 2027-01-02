---
name: tapi-jadi-style
description: House style "TAPI… JADI" for vertical 3D survival / how-it-solves-it stories told to "kau" (Malay voiceover) - a chain of problem ("Tapi…") and fix ("Jadi kau…") where every fix causes the next problem, one place, one person seen from behind, hard cuts every 2-3 s between close action shots and ONE repeated sliced side view that shows air, water, smoke or heat moving as white dashes, 1-3 word captions with yellow danger words, no music, quiet ending in the rain. Use when the user says "style tapi jadi", "macam video gua tu", "macam video hammock / buaian tu", or wants a survival or "kenapa benda ni direka macam ni" story for the Tahu Dok page. Reference projects - rumah-tiang-video/, hutan-video/ ("macam video hutan") and perigi-video/ ("macam video perigi").
---

# TAPI… JADI

Status: studied from two reference clips (cave fire 67.8 s, hammock under a tarp 61.0 s), then used for a finished film:
`rumah-tiang-video/` ("Rumah Atas Tiang", 66.4 s, 24 shots). Second film: `hutan-video/` ("Satu Malam Dalam Hutan", 67.6 s, 24 shots). Third: `perigi-video/` ("Perigi Kampung", 69.4 s, 29 shots).
**New films start as a copy of the nearer one** (house / village: rumah-tiang; forest, fire, smoke: hutan). The numbers in §1-§4 are measured from the
clips. Copy the structure and the look, never their sentences, scenes or models.

## 1. Story (this is what makes it work)

| Part | Rule | Cave | Hammock |
|---|---|---|---|
| Hook, 0-5 s | "Kalau kau [buat X], kau ada [Y]." It looks solved. No title, no greeting. Action already moving in frame 1. | fire = home for the night | tarp = dry bed |
| Chain | "Tapi…" (new problem) → "Jadi kau…" (fix by hand) → result in a few words | 5 fixes | 3 fixes |
| Rule | **The fix itself, or the same force, causes the next problem.** Wall stops wind → wall traps smoke. | yes | closed tarp → breath → damp |
| Middle | One outside fact, or one false ending with a mystery | 23,000-year-old wall in Greece, at 21 s | "you sleep right through it… but your bag is damp. You probably breathed it out", 24-42 s |
| End | Everything works at once, short calm line. No "follow", no summary. | stones stay warm | dry enough to stay in |

- About 145-165 words in English for 60-65 s. Malay words are longer: aim for 125-145.
- Problem line 3-5 s, fix line 3-5 s, 0.3-0.6 s of silence between them. Each sentence has one physical cause you can draw.
- Always "kau", present tense, no numbers except the one fact. Hedge what is uncertain ("is reported", "probably").
- Test a script by deleting one fix: if the rest still makes sense, the chain is only a list. Rewrite it.

## 2. Shots

- 27 and 21 shots: one every 2.5-3 s, **hard cuts only**. Cut on the first word of the sentence, or up to 0.3 s before it.
- Three shot types in rotation:
  1. **Problem:** wide, or a close-up of the spot that fails (wet strap, doorway).
  2. **Hands:** person from behind or over the shoulder, doing the fix. Parts land one by one.
  3. **Proof:** the cave clip returns 9 times to the **same locked side cut** (sliced hill, same camera, same scale). Only the changed part differs,
     so the viewer compares without being told. White dashes show the flow; smoke, cold or heat fills the space.
- Camera: slow push, drift or orbit, never still, never fast. The last shot pulls back and up for 2-3 s after the voice ends.
- One place and one person for the whole film. Time of day changes with the story (day → night → morning).
- Show the result inside the thing too: wet patch spreading, droplets growing on the cloth, hand touching the bed.

## 3. Look

- Semi-realistic real-time 3D: scanned-looking rock, bark and soil, soft fog, rain in every shot, strong vignette.
- Two colours only: cold blue-grey outside, warm orange inside. The one bright object carries the film (fire; orange tarp + blue bag).
- Person: dark hair, striped shirt, jeans. Face almost never seen. Motion blur on the hands.
- Labels: 1-2 per film, small white capitals on a dark strip, thin white line to the part. One longer fact label on the fact shot.

## 4. Captions and sound (1080×1920 values, scaled ×3 from the 360×640 clips)

- Condensed heavy capitals (Anton), about 66 px high, off-white, black outline about 9 px, soft shadow. Centred at y ≈ 1450.
- 1-3 words at a time, 0.4-1 s each. New group grows from about 0.87 to 1 in 3 frames. No fade, no movement.
- **One yellow (#F5C330) word or phrase** per problem: the verb that hurts (TENGGELAM, REPUT, MENITIK), and the promise in the hook.
- **No music found.** Voice, then quiet rain / fire / wind about 25-30 dB under it. Programme -14 LUFS. 1-2.5 s of only ambience at the end.

## 5. Process and code plan

1. Facts with sources → script → user records voice. 2. Storyboard, **wait**. 3. 540×960 preview, **wait**. 4. Preflight, clean plate + caption layer.

- **Jointed person: done.** `rumah-tiang-video/assets/orang.glb` (17 bones), made from a front and a back picture by `tools/cutout.py` + `tools/make_person.py`;
  `orang.html` has `two()` (arm / leg reaches a target) and sample poses. Joint positions in `make_person.py` are read off the picture: re-read them for a new person.
  Good from behind and three-quarter back. Avoid a pure side view close up (colour seam) and close-ups of the fingers (they do not bend).
- Shots are a table `[t0, t1, camera, state]`; the house / cave is one model with a state number, so the side view always agrees with the close-ups.

## 6. The engine (`rumah-tiang-video/`, three.js, no HyperFrames)

| File | Holds |
|---|---|
| `assets/timing.js` | film length, cut times, label times. Set the cuts from the voiceover first. |
| `assets/film.js` | one function per shot: `(u, t) => state` (u 0-1, t seconds). Pure functions, so any frame renders alone. |
| `assets/world.js` | weather moods (rain, dusk, sun, night), ground with puddles, cut ground with soil face, water, plants, rain, post effects |
| `assets/house.js` | the house with `set({fy, posts, stone, rot, steep, cover, slat…})`, white flow dashes, heat puffs |
| `assets/aksi.js` | what the person (`orang-v2`) does in each shot: push a board, wade, lift, slide a stone, lay thatch, sit, fan, sleep. Copy poses from here. |
| `assets/man.js` | the first, old person (`orang.glb`); only used by `orang.html` now |
| `overlay.html` + `tools/overlay.mjs` | captions, labels, page name as a transparent layer |
| `tools/make_audio.py` | voice + synthesised rain, river, knocks, thunder, to -14 LUFS |
| `tools/tex_fix.py` | cleans the person's texture at the sides and paints the closed eyes |

- The side cut is a second, open copy of the house (front wall and front half of the ground left out), not a clip plane.
- Speed here (4 cores, no GPU): about 7 min for a 270×480 test of every frame.

**Pitfalls solved**
- Lightning shows up as "jump" in a frame scan; every other jump is a fault.
- Rain streaks near the camera become thick white bars: shrink streak width with distance and drop those closer than 0.9 m.
- In the side cut, stop the rain at the cut plane, or it falls over the soil face.
- The person faces away, so their right hand is at +x. Keep hands in front of the head out of the first frames.
- Night fill light is blue: put the lamp on the camera's side for a close-up of a face, or skin turns purple.
- Noise around a round post must not spiral (angle + height in one sine looks like a drill bit).
- Voice in dialect, captions in standard Malay.
- A lamp right behind the person makes white specks along their outline: put the light a little in front (`lampAt`), which also shows the face.
- Palms that hold something up: straight fingers (`fist` 0). Any curl sticks the fingers up in front of the beam.
- Repeated work (slats, thatch): give the hands a way back to the next piece, or they jump.
- Moving the camera of a shot with a label: run `tools/pins.mjs` again and redo those caption frames.
- Serve from the repo root: the film page loads `../orang-v2/`.

**Added by `hutan-video/`**
- `assets/world.js` forest with moods senja / gelap / malam / pagi; `assets/fx.js` flow dashes, smoke puffs, fire with embers; `assets/pondok.js` lean-to and parang;
  `tools/voice.py` adds a pause to the voice; `tools/papan.*` makes the picture storyboard.
- Smoke missing in some frames: puffs were turned to the previous frame's camera. The shot function runs twice per frame so they use the current one.
- No depth pre-pass to save time: it leaves white specks on leaf edges. Update shadow maps only when something moved (`still:1` shots).
- Hands near a fire: move the body back until the fingers clear the flames. Smoke in front of a face: keep it thin.
- Squatting with arms forward: keep the elbow between the knees (pole `[0.3, -1, 0]`), or the sleeve sinks into the thigh.
- Full render at 1080×1920 here: about 80 min with 4 workers (one shot per worker, resumes by skipping existing frames).

**Added by `perigi-video/`**
- `assets/perigi.js`: a real hole in the ground. The soil face is one plane at z = 0 whose shader discards the well shape and paints the layers, damp soil and
  the water table (`wt`); the same model serves the slice (`cut`) and the close-ups. `B.set({ d, ring, deep, lip, apr, grav, wt, wl, clr, gal, bite … })` is the whole state.
- Cut stones: back faces draw the cut surface (texture looked up where the view ray meets the cut plane, flat light); a custom depth material drops the near half from shadows.
- `A.dig` (hoe swing), `A.rope` (hand over hand), `B.over` (rope round the pulley), `pour` (thrown water), `burst` (flying dirt).
- **three.js shares one program between materials whose `onBeforeCompile` has the same source text.** Give each variant a `customProgramCacheKey`, or floor and wall swap shaders.
- Eye bones are scaled 1.24: from the side the small eyeballs showed the red socket. Hands only reach about 0.6 m: if a prop floats, move the person closer, not the hand target.
- `tools/scan.py framesdir` finds sudden jumps and dark frames; run it on a 108×192 render of every frame (about 5 minutes) before the final.

## 7. Next film: the person comes first (user's request after "Rumah Atas Tiang")

The user was happy with the film overall but wants a **more realistic person** in the next one. Do this before building any scene,
and show the person alone (still close-ups plus a short walking / working test) before the storyboard.

- Weak points of `orang.glb`: fused fingers, block-like feet, stretched colour at the sides of the arms and head, hair as a smooth cap,
  stiff cloth, poses that slide from one to the next with no shift of weight.
- Aim: separate bending fingers that grip what they hold, real feet, side views that hold up, hair with an uneven edge, cloth folds (normal map),
  skin with soft shine, breathing and weight shift, head turning before the hands move.
- Keep the same man and clothes unless the user says otherwise.

**Built: `orang-v2/`** (**approved by the user: use this person in the next films**, not `orang.glb`). TRELLIS / UniRig need an NVIDIA GPU and do not run here; not needed.
- `tools/bina.py` builds `assets/orang2.glb` in about 15 s: MakeHuman body (CC0: 85 joints, all fingers and toes) + face from the front picture +
  striped shirt and trousers (MakeHuman "male_casualsuit03", recoloured, sleeves and legs cut and given rolled cuffs) + 22 000 hair strands.
  `<venv>/bin/python bina.py front.jpg ../assets/orang2.glb` (venv: `bpy`, `scipy`, `opencv-python-headless`). Data: clone `makehumancommunity/makehuman`
  (`MH_DATA` = its `makehuman/data/`) and the system asset pack `files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip` (`MH_PACK` = unzipped folder with `clothes/ skins/ hair/ eyes/`).
  Use only MakeHuman's data (CC0), not its source code (AGPL).
- `tools/muka.py` fits the face: picture landmarks (rows and distances from the middle line) -> target weights in `muka.json`, then a small warp so eyelids,
  lips and nose land exactly on the picture. **The mesh must match the picture, never shift the texture**, or the painted eye lands on the eyelid.
  For another person: read the landmarks off a gridded crop and edit `L`, `LU`, `LD`, `LIPS`, `CX`, and the hairline table `TH` / `HY` in `bina.py`.
- `assets/orang2.js`: `put, stand, walk(distance), hand(side, point, fingers, palm, elbow, grip), fist, relax, hang, foot, back, head, gaze, blink, breathe, drop`.
  The walking foot is planted in the world (no sliding). Eyes rest at 0.12 closed; fully open looks like a stare. Keep blinks short.
- `assets/ujian.js`: the five test shots in the stilt-house world. Stills: `tools/klip.mjs out 720 1280 t1 t2`; frames: `--range 0 516 3 k`.
  `uji.html` + `tools/foto.mjs`: neutral studio stage for checking the model.
- Solved: eye shell (cornea) needs its own clear material; picture's side light is evened between both halves of the face; only project the picture on the front
  of the face (side edges carry a cool rim light); skin diffuse wraps past the shadow edge with red, diffuse only (wrapping specular gives fireflies);
  collar takes its weights from the cloth below it; body under the cloth is deleted or it pokes through.
- Sun direction `[-0.35, 0.75, 0.8]` keeps the yard clear of tree shade; dappled light on the face looks like stains.
- Still simple: cloth folds do not react to movement, no talking mouth, closed lids are dark in close-up.

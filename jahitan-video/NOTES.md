# Jahitan luka: preview 15 s (page baru, niche badan manusia)

Built from scratch, no code from the older projects. Three.js, every frame a pure function of `t`.

- `src/world.js`: tissue block, shader, needle, thread, healing, camera (`KEYS`), beat times (`T`), post chain.
- `src/main.js`: captions (`C`, word times), layer labels, day counter. Exposes `window.renderAt(t)` and listens to `hf-seek`.
- `tools/build.sh` (needs three 0.188 + esbuild in `$NODE_MODULES`), `tools/shoot.cjs` (stills / frame ranges),
  `tools/render.sh` (4 workers, about 3.5 s per 1080×1920 frame per worker), `tools/make_sfx.py` (sound bed, own synthesis).
- Colour meaning: blue = thread, gold = the body healing, coral = the problem.

## VO script (caption timing is a guess until the real voice is in)

Luka sedalam ni susah nak tutup sendiri. Sebab semua lapisan kulit dah terbelah. Jarum melengkung lalu bawah luka, bawa
benang. Bila ditarik, dua tepi tu bertemu. Tapi jahitan cuma tolong pegang. Yang sembuhkan, badan kau sendiri.

## To do before the full video

- Sources for each claim, then a check by a doctor or nurse. "Hari 1-14" is a rough guide; healing time varies by body site.
- Real voiceover, then set the word times in `C` and the beats in `T`.

## Story version with a character ("Pak Mat", 36 s): storyboard, waiting for approval

- `src/char.js` + `src/char_main.js` + `char.html`: Pak Mat and the night durian stall. The body is a distance field meshed
  per pose (about 4 s a pose), so moving him = interpolating the pose objects in `char_main.js`.
- `tools/shoot_char.cjs <outdir> <width> grin shock akhir`; board: `boards/story.html` -> `boards/storyboard-pak-mat.jpg`.
- To do: animate the poses, match cut from the arm wound to the macro shot, shape the glove, stitched-arm shot.

## Human version of the character (replaces the cartoon Pak Mat; the user found him too funny / not real)

- `blender/build.py` -> `mat.blend`: MakeHuman body through the MPFB 2.0.18 add-on in `bpy` 5.3.1 (Python 3.13), with rig and 52 face units.
  Core assets are CC0 (makehuman_system_assets, faceunits01 from files.makehumancommunity.org). They are NOT in the repo.
  Install the add-on with `addon_utils.enable('bl_ext.user_default.mpfb', default_set=True)` and unzip the packs into its user data folder.
- `blender/mat.py`: strand hair, brows, moustache, stubble (built from the deformed face, so they follow expressions), singlet cut from
  the body, lights, Cycles settings. `blender/stall.py`: stall, durians, knife, arm IK, finger grip, eye aim, arm wound, poses.
- `python stall.py grin shock` = quick looks (about 8 s each), `grin+face`, `grin+hand`, `shock+wound` = close-ups, `+final` = 720x1280.
- Lessons: aim eyes from the mesh's forward axis, not the eye bone; remove the clothes' delete-mask if the clothes are removed.

### Opening animation, 7 s (`blender/anim.py`)
- Render: `for k in 0 1 2 3; do python anim.py render $k 4 & done` (540x960, 24 fps, about 67 s per frame per core on 4 CPU cores), then
  `python sfx.py o.wav`, `node caps.cjs cap/`, `finish.sh workdir out.mp4`. Captions, sound and grade change without re-rendering frames.
- `anim.py look 1.6,4.0` = quick frames, `anim.py gap 1.55` = distance from blade to durian, in metres.
- To do: fast swings use 3 sub-frames, which shows as triple ghosts on a few frames; use 8 or more for the final.

### In-between look (`blender/lite.py`), asked for by the user: not too cartoon, not too real, faster
- Same person, scene and motion as `anim.py`; clean skin without scattering, 17k thicker hair strands, eyes x1.13, head x1.09, 5 samples, 2 bounces.
- `for k in 0 1 2 3; do python lite.py render $k 4 540 960 5 & done` -> `frl/`; measured 26 minutes for the 7 s (about 37 s per frame per core).
- Procedural texture octaves were most of the cost per sample; `cheap()` limits them.
- To do for the final: 4 sub-frames still show as layered ghosts on about 11 fast frames (35-37, 58-59, 95-96, 147-150); use 12 there.

## Full film, 37 s (`film/`, `full.html` + `src/full.js`, `blender/film.py`), 24 fps, 891 frames
- Frames 0-187 opening (Blender), 188-782 inside the skin (Three.js, `PAGE=full.html FPS=24 node tools/shoot.cjs wf 1080 --range 188 783`), 783-890 ending (Blender).
- Voice: `film/vo.wav` (AI voice supplied by the user). Word times came from a speech-to-text pass; they are in `film/caps.html`, and `MAP` in `src/full.js` ties the scene to them.
- `film/bed.py` sound, `film/mix.sh` ducking and loudness, `film/assemble.sh` clean plate + captions.
- Facebook/TikTok ask creators to label realistic AI audio.

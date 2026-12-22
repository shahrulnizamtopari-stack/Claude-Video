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

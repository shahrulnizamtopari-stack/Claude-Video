# Tapis R, v1 (KAU BINA, laut)

Plain Three.js, metres. Origin at the platform centre, sea level y = 0, seabed y = -64.

- `assets/timing.js`: voice second -> film second (gaps shortened to about 0.2 s, none added), cuts, subtitles in standard Malay.
- `assets/film.js`: 23 shots as functions of time.
- `assets/sea.js`: one wave function for the shader and for floating things, cut water (`sea.cut` = z plane), seabed, fish, light shafts, hull wakes, foam. `sea.lvl` lowers the water for the storm.
- `assets/gl.js`: water colour by real distance through water, for every surface (`WATER`). The sea surface itself uses `SEA_SURF`, otherwise the underwater light pattern shows on top as a net.
- `assets/models.js`: legs frame, topside, barge, tugs, heavy-lift ship, crane barge, piles and hammer, yard, cut-open leg. `crew.js`: workers.
- Build (run here, `export NODE_PATH=$(npm root -g)`): `python3 tools/make_audio.py`; three copies of `node tools/render.mjs renders/plate 1080 1920 30 K 3` (K = 0..2, resumable); `node tools/overlay.mjs renders/text 0 1437`; `bash tools/final.sh clean`.
- Single frames: `node tools/render.mjs out 1080 1920 "t:12.5,40" 0 1`; text layer: `node tools/overlay.mjs out "t:12.5,40"`; storyboard stills: `node tools/stills.cjs`.
- Sky, mud and rock textures: Poly Haven (CC0). Sources for the numbers and what is illustration: `../SCRIPT.md`.

## Lessons
- Turn the mirror reflection off when the camera goes under the surface (`refl`), or the boat appears upside down under itself.
- A pipe cut open towards the camera needs the sun behind it, or its empty floor turns white.
- Keep the water sounds low under the voice: broad noise hides speech more than steel hits do.

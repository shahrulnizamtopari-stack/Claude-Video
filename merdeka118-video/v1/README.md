# Merdeka 118, v1 (KAU BINA)

Plain Three.js, metres. Origin at the tower centre, x east, z south, ground y = 0.6.

- `assets/timing.js`: voice second -> film second (gaps shortened to about 0.2 s, none added), cuts, subtitles in standard Malay.
- `assets/film.js`: every shot as a function of time. `m118.js` (tower, spire, outriggers), `site.js` (round wall, piles, raft, pumps, stadiums, close-up stages), `city.js` / `ground.js` / `street.js` / `people.js`, `world.js` (light, sky, grade).
- Build (run here, `export NODE_PATH=$(npm root -g)`): `python3 tools/make_audio.py`; four copies of `node tools/render.mjs renders/plate 1080 1920 30 K 4` (K = 0..3, resumable); two or more `node tools/overlay.mjs renders/text FROM TO`, 0 to 1602; `bash tools/final.sh clean`.
- Single frames: `node tools/render.mjs out 1080 1920 "t:12.5,40" 0 1`; text layer: `node tools/overlay.mjs out "t:12.5,40"`.
- Map data: OpenStreetMap contributors (ODbL), credited on the end card. Sky and ground textures: Poly Haven (CC0). Sources for the numbers: `../SCRIPT.md`.

## Lessons
- A camera that passes repeated floors faster than one floor per frame strobes. `render.mjs` averages 12 sub-frames for shot 6a.
- Buildings that are hidden for an earlier year also need a custom depth material, or their shadows stay on the ground.
- `out` is a reserved word in GLSL, so never use it as a uniform name.
- Put a number card on the empty side of the tower (class `rt`), not over it.

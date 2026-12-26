# KLCC v2: realistic look (film)

Plain Three.js in the drawbridge film's look. Metres, origin midway between the towers, x along the bridge, z towards the park.

- `assets/tower.js` tower floor by floor (glazed or bare frame), `skybridge.js`, `site.js` (cranes, workers), `city.js` (city, mall, park, lake), `world.js` (light, sky, reflections, grade), `under.js` (cut ground, piles), `yard.js` (machines, crowd, dust, cables), `film.js` (the 19 shots as functions of progress).
- Time: `assets/timing.js` (voice second -> film second, added pauses, cuts, subtitles). `assets/film.js` is one pure function of time.
- Build (run in this folder, `export NODE_PATH=$(npm root -g)`): `python3 tools/make_audio.py`; four copies of `node tools/render.mjs renders/plate 1080 1920 30 K 4` (K = 0..3, resumable); `node tools/overlay.mjs renders/text 0 2358`; `bash tools/final.sh clean`.
- Single frames: `node tools/render.mjs out 1080 1920 "t:12.5,40" 0 1`; text layer: `node tools/overlay.mjs out "t:12.5,40"`.
- Map data: OpenStreetMap contributors (ODbL), must be credited on the end card. Built by `tools/geodata.py`.
- Sky and ground textures: Poly Haven (CC0), sky converted by `tools/sky.py`.
- Real from the map: tower positions, step-back heights and radii, neighbouring footprints, roads, lake. Estimated from photographs: wall section, bridge details, mall front. The building sequence, cranes and nets are illustrative.

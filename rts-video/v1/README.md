# RTS Link, v1 (KAU BINA, jambatan laut dan bandar sebenar)

Plain Three.js, metres. Origin = the border on the viaduct, sea level y = 0. x+ towards Singapore, z+ west towards the Causeway, seabed y = -13.

- `assets/timing.js`: voice second -> film second (gaps shortened to about 0.2 s, none added), cuts, subtitles in standard Malay.
- `assets/film.js`: 24 shots as functions of time. `makeState(D)` is shared with `overlay.html`, so labels sit on the 3D.
- `assets/bridge.js`: the viaduct on its real line (`lineInfo`: a place at distance s along the line), box girder, piers, steel arms, train.
- `assets/city.js`: both cities from map data. `tools/geodata.py <folder of OSM json tiles>` rebuilds `assets/geo/`.
- `assets/models.js`: drill rig, trestle, crane barges, launching gantry, cut-open segments with tendons, casting yard. `street.js`: traffic. `sea.js`: cut water.
- Build (`export NODE_PATH=$(npm root -g)`): `python3 tools/make_audio.py`; three copies of `node tools/render.mjs renders/plate 1080 1920 30 K 3` (K = 0..2, resumable); `node tools/overlay.mjs renders/text 0 1434`; `bash tools/final.sh clean`.
- Storyboard stills with text: `python3 ../tools/stills.py outdir 540 960 [shot:fraction ...]`.
- Map data © OpenStreetMap contributors (ODbL), credited on the last shot. Textures: Poly Haven (CC0). Sources and what is illustration: `../SCRIPT.md`.

## Lessons
- Real map data brings real obstacles: look at the place from above first, then pick the open side for the camera.
- Give workers fixed places and show only those on the finished part; places that depend on a growing length make people slide.
- Lamp posts near the camera path: check the first and last frame of a shot, not only the middle.

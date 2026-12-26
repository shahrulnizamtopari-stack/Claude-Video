# MRT bawah KL, v1 (KAU BINA)

Plain Three.js, metres. Origin near the Bukit Bintang junction, x along Jalan Bukit Bintang, z to the right, road level y = 0.6.

- `assets/timing.js`: voice second -> film second (gaps shortened to about 0.18 s, none added), cuts, subtitles in standard Malay.
- `assets/film.js`: every shot as a function of time. `city.js` (OpenStreetMap city), `ground.js` (cut rock, caves, slurry, sinkhole), `tbm.js`, `metro.js` (train, tunnel, stations), `street.js` (cars, people, gear), `land.js` (KLCC, stations, portal, foundations), `world.js` (light, sky, grade).
- Build (run here, `export NODE_PATH=$(npm root -g)`): `python3 tools/make_audio.py`; four copies of `node tools/render.mjs renders/plate 1080 1920 30 K 4` (K = 0..3, resumable); two or more `node tools/overlay.mjs renders/text FROM TO`, 0 to 1452; `bash tools/final.sh clean`.
- Single frames: `node tools/render.mjs out 1080 1920 "t:12.5,40" 0 1`; text layer: `node tools/overlay.mjs out "t:12.5,40"`.
- Map data: OpenStreetMap contributors (ODbL), credited on the end card. Sky and ground textures: Poly Haven (CC0). Sources for the numbers: `../SCRIPT.md`.

## Lessons
- Party walls in the map data sit exactly on each other and flicker when the camera moves: `city.js` pulls every wall in by a small amount that differs per building.
- One random stream per traffic lane. With a shared stream, every car changes when one car leaves the far end.
- Look for flicker before the full render: three frames in a row, middle frame minus the average of the other two.

# Stadium Nasional Bukit Jalil, v1 (KAU BINA, bumbung kabel tanpa tiang)

Plain Three.js, metres. Origin = centre of the pitch, ground y = 0. x+ = south, z+ = west (main gate). Roof lines k: 0 south, 9 west, 18 north (big screen), 27 east; 36 in all.

- `assets/timing.js`: voice second -> film second (gaps shortened, none added), cuts, subtitles in standard Malay.
- `assets/film.js`: 32 shots as functions of time. `makeState(...)` is shared with `overlay.html`, so labels sit on the 3D.
- `assets/stadium.js`: the stadium. Useful state: `roof: {ring, st, up, lo, tr, col, hang, arch, fab, cat}` (each 0..1, built round from `k0`), `limp` (cables lie on the seats), `pull` (outer edge drawn in), `lift` (wind), `cut` + `snap` (one cable breaks), `hl: "lo" | "up"`, `th` (thicker cables for wide shots); `posts`, `beam`, `crowd`, `pit` (five pitches). `S.sit(...)` seats real people near the camera, `seats` fills the middle distance, a shader fills the rest.
- `assets/site.js`: roads, buildings, parked cars, trees and the city skyline from map data. `tools/geodata.py <folder of OSM json tiles>` rebuilds `assets/geo/`.
- `assets/props.js`: bicycle (36 spokes), crawler cranes, cable drums, leaves.
- Build (`export NODE_PATH=$(npm root -g)`): `python3 tools/make_audio.py`; three copies of `node tools/render.mjs renders/plate 1080 1920 30 K 3` (K = 0..2, resumable); `node tools/overlay.mjs renders/text 0 1542`; `bash tools/final.sh clean`.
- Stills with text: `python3 ../tools/stills.py outdir 432 768 [shot:fraction ...]`.
- Map data © OpenStreetMap contributors (ODbL), credited on the last shot. Sources and what is illustration: `../SCRIPT.md`.

## Lessons
- Never draw the ground as one huge quad: its depth drifts and it flickers through the pitch and the tyres on single frames. `site.js` uses 60 m cells near the middle and cuts a hole under the pitch.
- Stills at one moment per shot hide problems. Render four small frames per shot (start to end) before the long render; that is how the flicker and a camera path through spectators were found.
- Count things on the map and on photographs before trusting a number on a web page (36 cable lines, not 38).
- Spectators: simple pin figures only work beyond about 30 m; nearer than that use the seated low-detail people (`f0`..`f5`).
- Long horizontal things (66 m beam) need a side camera 120 m away in a portrait frame.

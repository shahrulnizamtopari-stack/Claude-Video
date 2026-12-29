# Masjid Terapung Kuala Ibai, v1 (KAU BINA, bangunan atas air yang boleh dikeringkan)

Plain Three.js, metres. Origin = the middle of the mosque on its real footprint, full lake y = 0, drained lake y = -1.67. x+ = qibla (WNW), z+ = front jetty (NNE), the sea is about 600 m towards x-.

- `assets/timing.js`: voice second -> film second (gaps shortened to about 0.2 s, none added), cuts, subtitles in standard Malay.
- `assets/film.js`: 27 shots as functions of time. `makeState(...)` is shared with `overlay.html`, so labels sit on the 3D.
- `assets/mosque.js`: the mosque, deck, beams and piles. Useful state: `raw` (paint wipes to concrete), `beams` / `slabs` (built piece by piece), `y` (raise or sink), `roof: 0`.
- `assets/site.js`: lake, banks, trees, houses and coast from map data; cracked mud when `sea.dry` is on. `tools/geodata.py <folder of OSM json tiles>` rebuilds `assets/geo/`.
- `assets/sea.js`: water with a level (`sea.lv`), mirror and cut face. `assets/props.js`: pile rig, pumps and hoses, fish crates, donation box, barnacles, repair jackets and props, and the giant cut-open pile (`s.blk`: seep, rust, crack, fall).
- Build (`export NODE_PATH=$(npm root -g)`): `python3 tools/make_audio.py`; three copies of `node tools/render.mjs renders/plate 1080 1920 30 K 3` (K = 0..2, resumable); `node tools/overlay.mjs renders/text 0 1470`; `bash tools/final.sh clean`.
- Stills with text: `python3 ../tools/stills.py outdir 432 768 [shot:fraction ...]`.
- Map data © OpenStreetMap contributors (ODbL), credited on the last shot. Textures: Poly Haven (CC0). Sources and what is illustration: `../SCRIPT.md`.

## Lessons
- Trees from map data block the camera: keep a clear circle around every camera path (`site.js`, tree loop).
- Texture on box shapes: use xz for flat faces and x+z for walls, or the underside turns into stripes.
- Under a floor the sky light is far too blue: lower `env`, raise `hemi`, add one warm lamp.
- To show a level dropping, look down over the water with the machines low in the frame; at eye level the pumps hide it.
- No red X over a mosque; use a plain label.
- Look at faces at full size before the long render: the helmet shell used to cover the eyes (now cut at the brim in `people.js`; older projects still have the old one).
- Hoses and cables must sample the ground height along their whole length, or they dive into the bank.

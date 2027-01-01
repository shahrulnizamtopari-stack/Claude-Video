# Genting SkyWay, v1 (KAU BINA, kereta kabel yang kabelnya tak pernah berhenti)

Plain Three.js, metres. Origin = lower station (Gohtong Jaya), +x uphill along the cable, +z to its right, y = metres above the lower station.

- `assets/timing.js`: voice second -> film second (gaps shortened, none added), cuts, subtitles in standard Malay.
- `assets/film.js`: 32 shots as functions of time. `makeState(way)` is shared with `overlay.html`, so labels sit on the 3D.
- `assets/path.js`: the line as pure numbers (22 towers, rope height, one cabin's whole round trip as a function of time). Used by the 3D and by the text layer.
- `assets/ropeway.js`: cabins (colour and number per cabin), the grip ("tangan") with moving jaw and springs, towers, rope, station hall. State: `line: {tau, n, x0, x1, hi, run, cabs, towers, sta, mod}`, `cab: [{x, y, z, open, tilt, ex, ...}]`.
- `assets/mountain.js`: real terrain, three levels of forest detail (planted once per shot for all its camera positions), roads, buildings. `patch: [x, z, half]` = fine ground near the camera.
- `assets/cutaway.js`: hillside section (soil slides, four shafts down to granite). `assets/props.js`: helicopter with sling load, pilot rope, strands being joined.
- `assets/world.js`: sky, light, film look, and drifting mist: `mist: {y0, y1, d, size, cut, edge}`.
- `tools/geodata.py <folder>` rebuilds `assets/geo/` from elevation tiles and OpenStreetMap.
- Build (`export NODE_PATH=$(npm root -g)`): `python3 tools/make_audio.py`; three copies of `node tools/render.mjs renders/plate 1080 1920 30 K 3` (K = 0..2, resumable); `node tools/overlay.mjs renders/text 0 1638`; `bash tools/final.sh clean`.
- Map data © OpenStreetMap contributors (ODbL), credited on the last shot. Sources and what is illustration: `../SCRIPT.md`.

## Lessons
- Two cable cars go up to Genting. Photos with the Chin Swee pagoda and dark red cabins are Awana SkyWay (2016). This film is the 1997 line: red, yellow and white cabins. Check which line a reference photo shows before copying it.
- Elevation tiles had false peaks up to 100 m too high; compare with a known summit height and patch them.
- Forest is cached per shot id: when testing cameras by hand give each test its own `treeKey`, or the trees of the previous one stay.
- Towers must be at least 30 m tall here or they drown in the forest.

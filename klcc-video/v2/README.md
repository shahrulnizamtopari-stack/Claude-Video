# KLCC v2: realistic look (test stage)

Plain Three.js in the drawbridge film's look. Metres, origin midway between the towers, x along the bridge, z towards the park.

- `assets/tower.js` tower floor by floor (glazed or bare frame), `skybridge.js`, `site.js` (cranes, workers), `city.js` (city, mall, park, lake), `world.js` (light, sky, reflections, grade), `film.js` (test shots).
- Still: `NODE_PATH=$(npm root -g) node tools/shot.mjs out.jpg "world.render(window.SHOT.e)" -- 1080 1920` (`a` crane, `b` bridge, `e` day, `d` night).
- Map data: OpenStreetMap contributors (ODbL), must be credited on the end card. Built by `tools/geodata.py`.
- Sky and ground textures: Poly Haven (CC0), sky converted by `tools/sky.py`.
- Real from the map: tower positions, step-back heights and radii, neighbouring footprints, roads, lake. Estimated from photographs: wall section, bridge details, mall front. The building sequence, cranes and nets are illustrative.

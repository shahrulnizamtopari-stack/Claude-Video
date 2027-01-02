# Claude-Video

Vertical 3D explainer videos (Malay voiceover) made with HyperFrames + Three.js.

- **House style and process:** use the `explainer-style` skill (`.claude/skills/explainer-style/SKILL.md`) for any new
  video or edit. It covers the look, camera, captions, voiceover handling, sound, the approval stops and reusable code.
- **TikTok affiliate / UGC product edits** (talking-head + B-roll footage): use the `ugc-affiliate-style` skill
  (`.claude/skills/ugc-affiliate-style/SKILL.md`). Reference projects: `kitsui-fiber/` (v2 "clean" look) and
  `careleaf-beetroot/` (dark variant = **"UGC style 1"**, the current favourite; also "style gelap").
- **Loud UGC edits, "PUNCH" = "UGC style 2":** when the user says "UGC style 2", "style PUNCH" or "style power tu", use the
  `punch-style` skill (`.claude/skills/punch-style/SKILL.md`). Reference project: `careleaf-gummies/`.
  The approval stops below are for explainers; for these edits follow what the user asks (often: render straight to MP4).
- **Bongkar (teardown) videos:** use the `bongkar-style` skill (`.claude/skills/bongkar-style/SKILL.md`): dark studio, object sliced open
  in real 3D, captions synced to the user's voiceover. Reference project: `lighter-video/`.
- **Map animation (PETA) videos:** geopolitics / current affairs on a dark satellite 3D globe (flag fills, pins, news cards,
  zoom punches, small B-roll windows). When the user says "map animation", "style peta" or "macam video LCS", use the
  `map-animation` skill (`.claude/skills/map-animation/SKILL.md`). Reference project: `lcs-video/` ("Laut Yang Direbut").
- **PETA SEJARAH videos (relief map, Python):** history / old-border stories told on a tropical relief 3D map with three.js
  props (e.g. "Brunei pernah hilang 97%", "Perjanjian 1909"). When the user says "peta sejarah", "style peta sejarah" or
  "macam video Brunei tu", use the `map-shorts-malay` skill (`.claude/skills/map-shorts-malay/SKILL.md`); its code is in
  `scripts/`, finished example in `scripts/example_brunei/`. Plain "map animation" / "style peta" stays `map-animation`.
  If unclear, ask which one.
- **MERAH BIRU EXPLAINER** (dark screen, blue/red/black/white only, glass cards, counting numbers, persistent deadline pill,
  one-line captions, share ending): when the user says "merah biru", "style merah biru", "style PRU16" or "macam video SARA tu",
  use the `merah-biru-style` skill (`.claude/skills/merah-biru-style/SKILL.md`). Reference project: `sara-video/`.
- **MACAM MANA DIBINA (how a real building or bridge was built):** realistic hazy 3D rebuild of the real site, one camera take, huge
  "MACAM MANA … DIBINA?" title that breaks up as time rewinds, then the structure rises with a year counter and big numbers. When the
  user says "style dibina", "macam video jambatan angkat", "macam video KLCC tu" or "macam video Kenyir", use the `dibina-style` skill
  (`.claude/skills/dibina-style/SKILL.md`). Own engine, not HyperFrames. Reference projects: `jambatan-video/` (city, bridge) and
  `kenyir-video/` (landscape: real terrain, forest, lake, animals) and
  `bukitbesi-video/` (railway: people, train, tunnel, most realistic close-ups) and
  `stadium-video/` (a roof collapse: falling steel, investigation, night match; "macam video bumbung stadium") and
  `terowong-video/` (underground: boring machine, water bursts, cut mountain, KL and Langat 2; "macam video terowong").
- **KALAU KENA (survival series, Zack D. Films look):** bright day, realistic moving people and animals, hard cuts every 2-4 s, x-ray / micro shots,
  fact-based humour, big white outlined captions with yellow key words in plain Malay. When the user says "style kalau kena", "style zack d" or "macam video anjing tu",
  start from `anjing-video/` (own Three.js engine; process and commands in its `SCRIPT.md`). Episode 2, `karan-video/`, has the newer copy (watermark layer, `tools/plate.sh`). Episode 3, `babi-video/`: wild boar + piglets, climbable tree with per-pixel bark, shop, stretched cloth.
  Episode 6, `ular-video/`, is the newest: start new episodes from it (snakes that rear, strike and slither, crowds of snakes, bite marks, splinted leg, film set, clinic counter, clean x-ray, corrected hands).
  Episode 5, `tebuan-video/` (insect swarms, hornet / bee close-ups, nest cutaway, skin welts, full protective suit, night light).
  Episode 4, `sungai-video/` (river, clear / murky / flood water, car with interior and breakable glass, splashes, wet skin and clothes, fingertip aiming).
- **3D styles library (73 ready-made 3D looks):** use the `3d-styles` skill (`.claude/skills/3d-styles/SKILL.md`) when the user says
  "3d-styles", names a style from its catalogue, or wants a 3D look the house styles don't cover (size / money comparison, crime scene,
  crash replay, anatomy, space, factory cutaway). It has its own engine, not HyperFrames. Approval stops still apply.
- **Reference project:** `ricecooker-video/` (v3 studio look, "Periuk Nasi Boleh Ditipu"). New topics start as a copy of it.
  For beautiful physical subjects use the v4 cinematic look: `lebah-video/` (skill §0b).
  Older looks: `lift-video/` (v2), `plane-video/` (v1).
- **Style guide for the user (Malay):** `STYLES.md`, with a sample still per look in `docs/styles/`. Keep it current when a look changes.
- **Second style, "READOUT":** dark motion-graphic / kinetic-text news explainers. When the user says "style readout",
  "macam video suhu naik" or "macam video siber tu", use the `readout-style` skill (`.claude/skills/readout-style/SKILL.md`).
  Reference project: `siber-video/` ("Suhu Naik").
- **HyperFrames skills:** `.agents/skills/hyperframes*`. Read `/hyperframes` before writing compositions.
- **Approval stops:** always show a storyboard, then wait. Then show a 540×960 preview, then wait. Only after that, render the final 1080×1920.
- **Before any long 1080p render, look at finished-size frames first:** at least three stills per shot, viewed at 100 % (not shrunk), plus a scan of every
  frame of a tiny version. Fix everything, then render once. For "dibina" films run `terowong-video/tools/preflight.sh`. (User's rule: don't repeat the
  mistake of finding faults after the full render.)
- **Final render in two layers:** a clean plate (no captions) plus a transparent captions layer, composited with ffmpeg,
  so subtitles can change without re-rendering the 3D. Details in the `explainer-style` skill, §5 step 4.
- Talk to the user in casual Malay if they write in Malay.

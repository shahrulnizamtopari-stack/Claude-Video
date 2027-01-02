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
- **KAD BERITA** (news cards: full photo, red tag, giant white + yellow headline, slash wipes, 3D calendars / stamps / the real
  statement letter, "KOMEN A ATAU B"): when the user says "kad berita", "style kad berita", "style animoro" or "macam video MKT UMNO", use the
  `kad-berita-style` skill (`.claude/skills/kad-berita-style/SKILL.md`). Own renderer, not HyperFrames. Reference projects: `mkt-umno-video/` (dates, documents) and
  `bilik-mkt-video/` (real 3D meeting room; "macam video bilik MKT") and
  `rumah-pm-video/` (real footage + globe dive into a real 3D city; "macam video rumah PM").
- **MACAM MANA DIBINA (how a real building or bridge was built):** realistic hazy 3D rebuild of the real site, one camera take, huge
  "MACAM MANA … DIBINA?" title that breaks up as time rewinds, then the structure rises with a year counter and big numbers. When the
  user says "style dibina", "macam video jambatan angkat", "macam video KLCC tu" or "macam video Kenyir", use the `dibina-style` skill
  (`.claude/skills/dibina-style/SKILL.md`). Own engine, not HyperFrames. Reference projects: `jambatan-video/` (city, bridge) and
  `kenyir-video/` (landscape: real terrain, forest, lake, animals) and
  `bukitbesi-video/` (railway: people, train, tunnel, most realistic close-ups) and
  `stadium-video/` (a roof collapse: falling steel, investigation, night match; "macam video bumbung stadium") and
  `terowong-video/` (underground: boring machine, water bursts, cut mountain, KL and Langat 2; "macam video terowong") and
  `bukitbendera-video/` (hill railway on real map data, table model that explains it; "macam video Bukit Bendera") and
  `putrajaya-video/` (a whole planned city: lake, ministries, KL traffic jams, "what if"; "macam video Putrajaya") and
  `monorel-video/` (an abandoned project: suspension bridge, ghost train, twenty years of ageing, reopening; "macam video monorel") and
  `kualakubu-video/` (a lost town: simulated flood, dam break, one street in four ages, plan on paper; "macam video Kuala Kubu") and
  `landasan-video/` (a railway across several places: relief map with moving lines, steam trains, limestone cliffs, blown bridge, wartime scenes; "macam video landasan").
- **TAPI… JADI** (survival / "kenapa direka macam ni" story told to "kau": each fix causes the next problem, hard cuts, repeated sliced side
  view, no music): when the user says "style tapi jadi", "macam video gua tu" or "macam video buaian tu", use the `tapi-jadi-style` skill
  (`.claude/skills/tapi-jadi-style/SKILL.md`). Own engine, not HyperFrames. Reference projects: `rumah-tiang-video/` ("Rumah Atas Tiang"; "macam video rumah tiang") and
  `hutan-video/` ("Satu Malam Dalam Hutan": rainforest shelter, fire, smoke, night; "macam video hutan") and
  `perigi-video/` ("Perigi Kampung": digging a village well, real hole in layered soil, stone rings, water table; "macam video perigi").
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
  frame of a tiny version. Fix everything, then render once. For "dibina" films run `bukitbendera-video/tools/preflight.sh`. (User's rule: don't repeat the
  mistake of finding faults after the full render.)
- **Final render in two layers:** a clean plate (no captions) plus a transparent captions layer, composited with ffmpeg,
  so subtitles can change without re-rendering the 3D. Details in the `explainer-style` skill, §5 step 4.
- Talk to the user in casual Malay if they write in Malay.

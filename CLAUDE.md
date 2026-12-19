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
- **ANIMATION ENGINE (toon cartoon Shorts, Python + ModernGL):** when the user says "animation engine", "/animation-engine"
  or asks for an animated cartoon Short with bean characters, use the `animation-engine` skill
  (`.claude/skills/animation-engine/SKILL.md`). Engine is vendored in `animation-engine/` (NoCodeHack, Apache 2.0: keep
  `LICENSE` and `NOTICE`). In a fresh cloud session `.venv` is missing: run `bash animation-engine/install.sh` first.
  The container has no display: prefix every engine command with `xvfb-run -a` (CPU rendering via Mesa, drafts fine, 4K slow).
  The user supplies the VO manually (no ElevenLabs key): use the "existing recording" route in the skill.
  Workflow: 540p draft for review, then the final render at 1080p (about 2 h per minute of video on CPU; 720p also works).
- **Reference project:** `ricecooker-video/` (v3 studio look, "Periuk Nasi Boleh Ditipu"). New topics start as a copy of it.
  For beautiful physical subjects use the v4 cinematic look: `lebah-video/` (skill §0b).
  Older looks: `lift-video/` (v2), `plane-video/` (v1).
- **Style guide for the user (Malay):** `STYLES.md`, with a sample still per look in `docs/styles/`. Keep it current when a look changes.
- **Second style, "READOUT":** dark motion-graphic / kinetic-text news explainers. When the user says "style readout",
  "macam video suhu naik" or "macam video siber tu", use the `readout-style` skill (`.claude/skills/readout-style/SKILL.md`).
  Reference project: `siber-video/` ("Suhu Naik").
- **HyperFrames skills:** `.agents/skills/hyperframes*`. Read `/hyperframes` before writing compositions.
- **Approval stops:** always show a storyboard, then wait. Then show a 540×960 preview, then wait. Only after that, render the final 1080×1920.
- **Final render in two layers:** a clean plate (no captions) plus a transparent captions layer, composited with ffmpeg,
  so subtitles can change without re-rendering the 3D. Details in the `explainer-style` skill, §5 step 4.
- Talk to the user in casual Malay if they write in Malay.

# FAKTA NEGERI: series bible

Vertical (1080×1920) 3D videos, one interesting fact per Malaysian state, Malay voiceover, about 60 s each.
Look: v4 cinematic adapted for history (night navy `#070b14`, fire orange/red accent `#ff5a2a`, cream text `#f4efe6`).

## Fixed format (every episode)
- **Opener (0–7 s):** real satellite globe (Esri World Imagery, baked with MapLibre: `tools/bake_all.sh`), the camera dives
  from space into the episode's state; its border (Natural Earth, `tools/make_shapes.py`) draws on in glowing orange with a red fill.
  Badge "FAKTA NEGERI · #N" at the top. (The user rejected the first, code-built 3D relief map as "tak real".)
- **Middle:** the story scenes, built per episode. Locations are separate places in the world joined by short dips to black on a whoosh.
- **Outro (last ~6 s):** satellite plate of all Malaysia, states flicker one by one, CTA "Negeri mana kita bongkar lepas ni? ↓",
  then a zoom back out to space that ends on the opener's first frame (loop).
- **Captions: map-animation style** (the user asked for the "top 5 negara" look): bottom band y≈1490, Inter 700 48px, no pill,
  word by word (grey coming, white spoken, **red key words**), max ~26 characters a line, name pairs kept together.
- **Story scenes the camera can't map: Flow AI B-roll**, full screen, with a small "ILUSTRASI · AI" tag. Write the user 6 Veo prompts
  (9:16, 8 s, 1941 period look, no faces/gore/text), they generate and send them in order; pick the best 3-4 s of each with
  `data-media-start`. Real archive photos (Wikimedia Commons, public domain) go on top as small "GAMBAR SEBENAR" print cards, ~2 s.
  The user rejected code-built 3D battle scenes ("tak menarik").
- **Sound:** "gempak" war bed from `tools/make_sfx.py` (numpy only): epic D-minor ostinato + taiko, gunfire, bombs, planes,
  impacts on key words, bus compression; final mix ducks it under the voice (-14 LUFS).

## Episodes
| # | State | Folder | Topic |
|---|---|---|---|
| 1 | Kelantan | `ep01-kelantan/` | Japan landed at Kota Bharu (8 Dec 1941) before Pearl Harbor |
| 2 | Sarawak | `ep02-sarawak/` | Sarawak Chamber, largest cave chamber in the world by area (≈ 23 football pitches); Deer Cave bats; UNESCO 2000 |
| 3 | Kedah | `ep03-kedah/` | Sumpahan Mahsuri (legend, tagged LEGENDA) + 1821 Siam attack / 1986 tourism (tagged SEJARAH); A/B question ending |
| 4 | Terengganu | `ep04-terengganu/` | Ulek Mayang: sea-princess legend (LEGENDA), 7 dancers / coconut blossom (BUDAYA); no song recording used (copyright) |
| 5 | Perlis | `ep05-perlis/` | Only state with a Raja, not a Sultan; smallest state; Jamalullail line; 2 Agong (no AI faces of royalty) |
| 6 | Negeri Sembilan | `ep06-negerisembilan/` | Masjid Sri Sendayan, ±RM100 juta waqf of Tan Sri Abdul Rashid Hussain (not a non-Muslim donor); real CC BY-SA photos; calm sound bed |
| 7 | Sabah | `ep07-sabah/` | 2015 Kinabalu earthquake: nude-tourist belief (KEPERCAYAAN) vs fault (SAINS); first episode with the map FX kit (shockwave + shake, 3D state lift, red zone, counters); newspaper headline card instead of copyrighted press photos |
| 8 | Melaka | `ep08-melaka/` | Fall of Melaka 1511 and A Famosa (built with stones of demolished mosques/tombs; only Porta de Santiago left). Script with 2 re-hooks and a proud-or-sad comment question; voyage arrow on the globe, two shockwaves, red→orange era zone |

New episode: copy the newest episode folder, keep `geo.js`, the map code, opener/outro, overlay and tools; replace the
middle scenes, the state name in the opener, the `SEGMENTS` script and the labels/notes.

## Process that worked (ep 1)

1. User gives a script (or asks for ideas) → storyboard page (Artifact) → wait.
2. Bake the satellite shots (`BAKEDIR=<dir with puppeteer-core> tools/bake_all.sh`, ~40 min, run in background) and `tools/build_maps.py`.
3. Voiceover (Cartesia WAV, keep its speed) → `assets/voiceover.mp3` (loudnorm -14) → `npx hyperframes transcribe … --model small --language ms --json`
   → `assets/transcript.raw.json` → `tools/align_vo.py` → `tools/build_captions.py` (film = voice + 1 s tail).
4. `tools/retime_bakes.py <bake out dir>`: re-times every baked map shot to the voice (frame blend) and writes real clip times into index.html.
   Then check the key beats against `assets/words.json` (`cstart`) and move overlay beats onto the spoken word.
5. `tools/make_sfx.py`, preview 540×960 → wait → final.
6. **Final in two layers:** clean plate `render --variables '{"layer":1}' --quality delivery -w 1`; captions layer from
   **`captions-layer.html`** (`render -c captions-layer.html --format mov`, captions only). Do NOT render captions with `layer:2` of
   index.html: videos are still drawn and cover the titles/labels in the composite. Keep the 2 GB ProRes outside the project folder
   (the renderer bundles the folder and fails over 2 GB). Composite with ffmpeg overlay + the ducked mix; also give a WebM alpha layer.
7. Cover (`cover/cover.html`, a B-roll frame + big title) and `cover/caption.txt` (credits line: AI clips, public-domain photos, Esri).

Wikimedia rate-limits this server hard (429): if a photo will not download, ask the user to send it.

Notes from ep 2: Flow clips are 6.0 s; when the voice needs longer, `retime_bakes.py` starts the clip later and a still of its
last frame (or the plate before) covers the gap. Keep the outro ≥ 2 s of real time (the last sentence ends near the voice end).

Notes from ep 3: when the voice runs long, `retime_bakes.py` slows short Flow clips with frame blending (`<n>_rt.mp4`) instead of
leaving gaps. For legends, show a LEGENDA / SEJARAH chip so viewers can tell legend from record. An A/B question card before the
outro works as the comment hook.

Note from ep 5: the shared outro plate (ep02 bake, centre 109.4,4.4 zoom 5.75) leaves the peninsula off-screen on the left, so a
peninsula hero state is not visible there. For a "whole peninsula" map use ep01's `march.jpg` + `march-shapes.json`, and for a
future outro rebake use zoom ≈5.0 (ep01's original framing) so both the peninsula and Borneo fit.

Notes from ep 6 (rare mosques): real photos from Wikimedia Commons (CC BY-SA 4.0) go in "GAMBAR SEBENAR" frames with the author
credit on screen and in the caption. For a calm subject use a pad/chime/ping bed, not war drums. Globe labels: give each label a side
and an optional leader length (7th field in LABELS) so clustered cities (Fes, Istanbul, Kaherah, Baghdad) do not overlap.
`renders/` is git-ignored, so create it before the mix step (`mkdir -p renders`).

## Map FX kit (approved look, from ep 7)

`demo-map-fx/index.html` holds four reusable map effects in plain SVG, all driven by `renderAt(t)`:
3D state lift (stacked wall copies + blurred shadow + clipped satellite top + glowing edge), attack arrow
(quadratic path, dashoffset draw, head placed with `getPointAtLength`), shockwave + zoom punch (rings, core flash,
decaying shake via sin/cos of t, no random), ink spread (circle mask with soft radial edge over state fills) + counter.
Coordinates are the baked shot's projected shapes (`*-shapes.json`), so they line up with the satellite frame.
Time each effect to a spoken word (`words.json` cstart) and add a matching sound hit.

Notes from ep 7: Whisper can drop a phrase the voice skipped or swallowed; check gaps with `silencedetect` before trusting the alignment, and
remove unspoken words from `SEGMENTS`. Put beats at `warp(real word start)` (not `cstart`, which is phrase-level) for hits that must land
on a word (shockwave on "bergegar"/"gempa"). The shake is a CSS transform on every `.shk` element (plates + map SVG) so they move together.

Note from ep 8 (script craft): the user wants a re-hook around 20–25 s and another around 40 s, and an emotional comment question
with no wrong answer (e.g. "bangga atau sedih?"). A re-hook works well as a full black card with one big line and a beat of silence.

---
name: map-shorts-malay
description: Make a Malay 3D-map history/geopolitics Short (TikTok/FB/YouTube, 1080x1920) from one true story - facts, script, storyboard, animated relief map with 3D props, VO timing, subtitles, cover and caption. The user calls this look "PETA SEJARAH". Use when SNizam says "peta sejarah", "style peta sejarah", asks for a history map Short, or a story like Brunei 97% / Perjanjian 1909 ("macam video Brunei tu"). For current-affairs map videos ("map animation", plain "style peta", "macam video LCS") use map-animation instead.
---

# PETA SEJARAH (map-shorts-malay) - SNizam's 3D map history Shorts

Everything is code: Natural Earth vectors + numpy/OpenCV relief texture + a 3D camera (homography) + skia overlays + three.js props. No AI image/video generator, no downloaded map pictures. The working scripts are in `scripts/`; `scripts/example_brunei/` is the finished Brunei episode ("Brunei pernah hilang 97% tanah dia") to copy from.

Talk to SNizam in casual Bahasa Melayu. Plain text, no JSON/code blocks in replies.

## Workflow (do the steps in order; wait where it says wait)

### 0. Setup (once per session)
- Copy `scripts/` into a working folder (e.g. `map-shorts/`). `pip install --break-system-packages shapely pyproj skia-python playwright` (numpy, opencv, scipy, ffmpeg usually present). `cd three && npm init -y && npm install three@0.170.0`.
- Natural Earth: naciscdn.org is blocked in this workspace. Download from the official GitHub repo instead: `https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/<name>.geojson` for `ne_10m_land`, `ne_10m_admin_0_countries`, `ne_10m_lakes`, `ne_10m_admin_1_states_provinces`, `ne_10m_rivers_lake_centerlines`, `ne_10m_admin_0_boundary_lines_land` into `data/`.
- Headless WebGL works with Chrome + `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader`.
- Fonts used: Inter (Black/SemiBold/Medium), Crimson Text (serif, italic, bold italic), DejaVu Sans Mono Bold, Noto Color Emoji. `config.json` holds the Inter Black path.
- For a new region: edit `geo.py` (LON0/LAT0 projection centre, LONLAT_BOX, the story's historical shapes and hand-drawn rivers), then `rm cache/*` and rebuild.

### 1. Facts, script, doc (wait for approval)
- Web-search and verify every date, number, name, place. Write `facts.md` with sources. Flag estimates (e.g. "97% = Wright 1967 estimate, not official").
- Script ~50 s (about 130-140 words), Malay, short punchy sentences. Formula: hook with a shocking number tied to Malaysia -> who owned what -> the events -> big number -> twist -> what came after -> ending that answers the hook.
- Hook must be strong. A plain question hook ("Kenapa negara ni terbelah dua?") was too weak. The winner: a shocking number + "dan kebanyakan tanah tu, sekarang dalam Malaysia".
- Write years and numbers in words for the TTS ("lapan belas empat puluh satu").
- Deliver script + shot list + facts as a Claude Docs doc. VO text as plain text, grouped, no numbered lines (copy-paste into ElevenLabs/Cartesia).

### 2. Storyboard (when asked)
- `storyboard.py` renders one still per shot with the real engine + caption, in 3-wide contact sheets. Props must be the three.js models (2D skia icons looked "tak real").

### 3. Voice timing
- faster-whisper's model host (huggingface) is blocked. `align.py` aligns the KNOWN script to pauses in the audio (DP over sentence ends, phrases snapped to inner pauses, words by syllables). Put the story's script in `align.SCRIPT`.
- `tighten.py`: cut pauses longer than 0.22 s down to 0.16 s and speed up 1.06x -> `voice_tight.wav`, remap `words.json`. (62 s -> 56 s; retention is better.)
- Every event is keyed with `ws(word, n)` - count occurrences case-insensitively (e.g. the first "tahun" may be inside "lima ratus tahun").

### 4. Animation (`anim.py`, rewrite per story from the Brunei example)
- `T()` named key times; `shots()` camera keyframes per shot (lon, lat, width km, tilt, heading); `map_state()` colours/waves/glow/river glow; `ground()` names lying on the map; `overlays()` labels, year, timeline, stat card; `props()` three.js props; `era()` past/today grade; `sfx_events()`.
- `audio.py` -> `mix.wav`: voice, generated warm chords + plucked arpeggio, bass pulse under the hook and under the tense part, SFX only on events (boom on key words, pop on labels, ticks on count-up, coin, chime, thud). No whoosh.
- `video.py`: `contact`, `contact_full t1 t2 ...`, `preview` (first 10 s), `preview_full`, `final`.
- `subs.py preview|final`: builds `subs.ass` and burns it.

### 5. Preview -> notes -> final (wait at each)
- Contact sheet of 12 stills first and look at it yourself; fix wrong flags, places, overlaps.
- `preview.mp4` 10 s 360x640 with audio + subtitles. Wait for numbered notes. Then the full-length low-res preview. Wait.
- Final: 1080x1920, ONE file with subtitles burned in (not clean + subbed). Render clean at CRF 12, burn subs with x264 `-preset slow -tune film -crf 16`. Run in the background and poll; about 20 min for 57 s.
- Always look at frames of the final yourself before sending.

### 6. Cover + caption
- Cover 1080x1920 in SNizam's channel style (see `example_brunei/cover.py`): dark desaturated map with the story states lit (red / gold glow), red dot + tracked mono kicker at top ("SEJARAH BORNEO · 1841–1905"), huge Inter Black headline, red highlight box, big gold serif-italic number, row of pill tags (yellow filled with emoji, red filled question). Keep the text in the middle 3:4 area.
- Caption: 2-3 short Malay lines, an emoji or two, a question to pull comments, hashtags (#sejarah #malaysia #fyp ...). Note any estimated figure.

## Visual style (what SNizam approved)
- Map: tropical relief, hillshade from NW, turquoise -> navy sea, clouds with shadows, borders as fine white dashed vectors, rivers as crisp vectors (never baked into the texture: they blur and thicken when zoomed). Texture 0.45 km/px; fine detail noise for close shots; light unsharp mask.
- Colours: story country gold with a glowing outline (only it glows); the taker in red; British cream; never blue land beside blue sea.
- Camera never stops: hook dives from space in the first second; push-ins of 25-40% with slow rotation; punch-zoom + shake + boom on key words; long flights pull back mid-way.
- Era grade: the past is a light warm tone only. NO film grain (looked like "bintik-bintik"), no heavy sepia, light haze/fog, saturation 1.22, contrast 1.1 - otherwise colours look "cair".
- Typography (documentary, not cartoon): state names lying on the map in tracked caps with perspective; seas in serif italic; city labels = small pin + hairline + tracked caps, no boxes; year in serif with a thin gold rule; timeline thin, under the year at the top; stat card minimal (dark frosted, gold rule, serif number, tracked caption).
- Subtitles: Inter Medium ~3.1% of height, sentence case, soft blurred halo (no thick outline, no rotation, no pop), current word pale gold, fade-in per line, chunks split on the script's punctuation (no single word alone), numbers as digits (97%, 1841).
- Safe zone: subtitles at ~71% of height; nothing important in the bottom ~24% or the right-hand button column.
- 3D props (three.js, PBR, NW sun, contact shadows): consistent characters (Sultan: yellow baju, gold tengkolok, songket sampin; James Brooke: dark frock coat, top hat; Charles Brooke: khaki, pith helmet, beard; merchants in top hats), period-correct flags drawn on canvas (Brunei plain yellow pre-1906, Sarawak Raj, Union Jack, Malaysia 14 stripes), ship, treaty + pen, oil derrick with gush, coins. Figures lean ~72% of (90 - tilt) toward the camera so faces show. They drop in with a bounce and react on their words.

## Lessons (do not repeat)
- Overlays and prop sizes are in 360-wide pixels: at 720/1080 draw them on a 360-wide virtual canvas (`VCam` + canvas scale) or everything comes out half size.
- three.js leaked GPU memory every frame -> WebGL context lost -> black flags, missing props. Dispose geometries/materials each frame (done in props.html), check `glLost()`, reload the page every 150 frames.
- Texture build at 0.45 km/px OOMs (8 GB) unless colours are computed in row bands (done). Render with 2 workers max.
- Labels must not cover figures or each other; clamp them away from the right edge.
- Wide shots: keep the camera away from the texture edge or you see white fog/"end of the world".
- Ask SNizam before claiming things are fixed; show a contact sheet or preview.

## SNizam's standing preferences
- Low-res preview (audio + subtitles) first, wait for approval, then final.
- Final default 1080x1920, single file, subtitles burned in.
- Subtitles and graphics above the TikTok/FB bottom area.
- Prefers full regenerations; gives direct numbered notes.

# SKILL: "MERAH BIRU EXPLAINER" (vertical current-affairs motion-graphic video, Malay voiceover)

> For the assistant reading this: this file describes, in full, a house style for 1080×1920 explainer videos
> (TikTok / Reels / Shorts) about current issues in Malaysia, with a Malay voiceover. Follow it exactly when the user says
> "merah biru", "style merah biru", "macam video SARA / ECRL / Siasatan tu". Everything needed is here: the look
> in numbers, the layout, the scene parts, the map and 2D-character add-ons, captions, motion, sound, the script rules, the
> production process and working code. Reference videos built this way: "SARA Bulanan Hangus 31.12", "Bersatu Kosong",
> "Siasat Diri Sendiri?" (Israel inquiry, region map), "RM50 Bilion, Pintu Tak Buka" (ECRL door fault, route map + 2D character).

---

## 0. What the video is

- **Format:** 1080×1920, 30 fps, MP4 (H.264 + AAC), **45–55 s**, loudness about **−12 LUFS**.
- **Voice:** the user records the Malay VO (Cartesia "sonic", language ms, speed 1.1–1.2) from the script you write.
  Everything on screen is timed to the words of that recording.
- **Feel:** dark, clean, "news explainer" that is easy to read on a phone. **One idea per scene, one big thing on screen**
  (a number, a card, a map, a character), one caption line, a pill that sums it up.
- **Talk to the user in casual Malay** ("bos", "ok", "dah siap") when they write in Malay.

---

## 1. Look (exact numbers)

| Token | Value | Use |
|---|---|---|
| background | `radial-gradient(ellipse 120% 60% at 50% 0%, #0f1a3a 0, #070a14 50%, #030407 100%)` | Always. Black with a blue glow at the top |
| grid | 2 px lines `rgba(255,255,255,.03)` every 54 px | Static texture over the bg |
| blue | `#2f6bff` (pills, rings, bars, fills), `#5b8cff` (text accents, map routes) | Info, facts, "the system", the way out |
| red | `#e5484d` (pills, numbers, stamps), `#c93c45` (bg blob) | Danger, loss, failure, anger beats |
| white | `#eef0ff` / `#fff`; white pills use text `#0a0f1f` | Main text, neutral pills |
| dim | `#8a93ad` (labels), `#5b6582` (minor) | Kicker labels, notes |
| navy | `#1d2948`, `#141c33`, `#0a0f1e` | Map land, door frames, inner panels |
| glass card | bg `rgba(14,18,32,.82)`, 2 px border `rgba(255,255,255,.09)`, radius 32, shadow `0 24px 70px rgba(0,0,0,.45)` | Every card |
| vignette | `radial-gradient(ellipse 80% 62% at 50% 45%, transparent 55%, rgba(0,0,0,.6))` on top | Always |

**Hard rule: only blue, red, black and white.** No green, no yellow, no emoji in the picture (emoji are fine in the TikTok
caption text only). A "✓" is a blue circle with a white ring and a white tick. The only allowed extra colour is a muted
skin tone on a 2D character (`#e6cdb6`).

**Two soft blobs** (1100 px circles, radial gradients, not CSS blur) drift slowly behind everything:
blue `rgba(47,107,255,.38)` always visible; red `rgba(201,60,69,.42)` with opacity 0, faded up (0.2–0.85) on bad-news words
and back to 0 on neutral scenes.

**Type:** Inter only. Inter 900 for everything big (numbers 150–250 px, headings 60–110 px, pills 30–40 px), Inter 700 for
body and captions. **Nothing readable below 28 px.** Kicker labels: Inter 900 28 px, letter-spacing 9 px, `#8a93ad`, centred.

**Pills:** `display:inline-block; font:900 30px Inter; line-height:1; letter-spacing:2px; padding:20px 38px; border-radius:60px;`
blue pill `background:#2f6bff; box-shadow:0 0 48px rgba(47,107,255,.55)`, red pill `background:#e5484d; box-shadow:0 0 48px rgba(229,72,77,.5)`,
white pill `background:#fff; color:#0a0f1f; box-shadow:0 0 40px rgba(255,255,255,.36)`.

---

## 2. Layout (1080×1920, y positions)

| y (px) | What |
|---|---|
| 0–200 | Empty (phone status bar / app UI) |
| 236 | **Top bar** left: red dot + `TOPIK 2026 · ISU SEMASA` (Inter 900 28 px, spacing 5, `#8a93ad`). **Right: a persistent status pill** (`● BARU 2 HARI`, `● ME32 · 9.54 PG`, `● 15 TERLEPAS`, `● 19 HARI LAGI`) that swaps on key words (blue while neutral, red once things go wrong) |
| 318 | **Kicker label** of the scene (e.g. `STESEN KUALA TERENGGANU · 9.54 PG`) |
| 390–1250 | **The one graphic** of the scene (number, card, map, character, rows, ring) |
| 1452 | **Caption**: one centred line, Inter 700 50 px, max ~30 characters |
| 1560–1920 | Empty (TikTok buttons and description cover this) |

---

## 3. Scene vocabulary (pick one per scene)

1. **Big counting number**: `RM50 BILION`, `15`, `3+`, `9:54`. Counts up on its word (0.4–0.6 s, power2.out), punches
   scale 1 → 1.07 → 1, then a pill under it explains it (`KOS BINA ECRL`, `PENUMPANG TERBAWA`, `JAM HILANG`).
2. **Glass card with a quote**: big blue “ at top-left, the phrase in Inter 900 ~100 px, the damning word in blue or red,
   source label under it (`MALAYSIA RAIL LINK`).
3. **Ticket / document card** with a **red stamp** slammed on it (`TAK DAPAT TURUN`, `GAGAL`): 9 px red border, rotate −8°,
   from scale 2.2 → 1 in 0.22 s with `power4.in`, plus an impact sound.
4. **Rows / timeline**: glass rows sliding in from x −120, each with a pill on the right (`DITOLAK` red, `LULUS` blue).
5. **Time bar**: navy bar with a red fill growing left→right, labels at both ends (`9:54 PG PATUT TURUN` → `±1:20 PTG SAMPAI SEMULA`).
6. **Icon tiles**: two glass tiles side by side, each a blue ✓ circle + two-line label (`MAKAN TENGAH HARI PERCUMA`, `RUANG MENUNGGU VIP`).
7. **Ring with a "?"**: navy ring, a blue arc draws around it (leave a small gap), "?" 230 px pops in the middle, pill `MASIH DISIASAT`.
8. **Portrait circles** (politics): real photos, greyscale + contrast 1.08, ring colour = side (red = the one under fire).
9. **Map** (see §4): state map, region map, or a route map with a moving dot.
10. **2D character scene** (see §5): the emotional middle of the story.
11. **Ending**: either **A/B choice** (two glass cards, A blue, B red, then white pill `KAU PILIH A ATAU B? KOMEN ↓`) for a
    question VO, or a **share card** (fake family group chat + `SHARE KAT FAMILY ↓`) for "duit/bantuan" topics.

Frame 0 must already be a usable thumbnail (scene 1 has no fade-in; its main number is visible at t = 0).

---

## 4. Map add-on

### 4a. Making the map data (Python)

Equirectangular projection with x scaled by cos(latitude), output SVG paths into a 1000 px wide box.

```python
import json, math
G = json.load(open("my-states.json"))          # GeoJSON of Malaysian states (or world countries)
LON0, LON1, LAT0, LAT1 = 99.55, 104.75, 1.15, 6.85     # Peninsular Malaysia
C = math.cos(math.radians(4)); W = 1000; K = W / ((LON1 - LON0) * C); H = round((LAT1 - LAT0) * K)
P = lambda lon, lat: ((lon - LON0) * C * K, (LAT1 - lat) * K)
out = {"w": W, "h": H, "states": {}}
for f in G["features"]:
    n = f["properties"]["name"]
    if n in {"Sabah", "Sarawak", "Labuan"}: continue
    g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    d = []
    for poly in polys:
        for ring in poly:
            r = [P(x, y) for x, y in ring]
            area = abs(sum(r[i][0]*r[i-1][1] - r[i-1][0]*r[i][1] for i in range(len(r)))) / 2
            if area < 3: continue                         # drop specks
            d.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in r[::2]) + "Z")
    out["states"][n] = {"d": "".join(d)}
# a route (rail line, flight, ship): list of (id, NAME, lon, lat), straight segments
ST = [("gombak","GOMBAK",101.73,3.26), ("kotasas","KOTA SAS",103.30,3.85), ("kt","KUALA TERENGGANU",103.10,5.15), ("kb","KOTA BHARU",102.26,6.05)]
pts = [P(lo, la) for _, _, lo, la in ST]
out["stations"] = [{"id": i, "name": n, "x": round(x,1), "y": round(y,1)} for (i, n, _, _), (x, y) in zip(ST, pts)]
out["route"] = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
seg = [math.dist(pts[i], pts[i+1]) for i in range(len(pts)-1)]
out["route_len"] = round(sum(seg), 1)
out["route_at"] = [round(sum(seg[:i]), 1) for i in range(len(pts))]   # length along the line at each stop
json.dump(out, open("map.json", "w"))
```

For world regions use Natural Earth / world-atlas `countries-10m.json` the same way.

### 4b. Drawing it

- Land `#141c33` with `rgba(255,255,255,.14)` 2 px borders; neighbours `#0c1226`; the focus country `#16224a` with a glowing
  `#5b8cff` outline (`filter: drop-shadow(0 0 14px rgba(47,107,255,.6))`); the hot spot filled red.
- **Route:** a faint base line `rgba(91,140,255,.22)` plus a lit line `#5b8cff` with glow. Draw it with
  `stroke-dasharray: L L+10` and tween `stroke-dashoffset` from `L` to `L − lengthReached`.
- **Moving train / plane / ship dot:** red circle with a red glow and a white centre, moved along a hidden copy of the
  route path with `getPointAtLength()` inside a GSAP `onUpdate` (deterministic under seeking):

```js
{ const p = document.querySelector("#pm-path"), d = document.querySelector("#pm-train"), o = {v: 0};
  tl.fromTo(o, {v: 0}, {v: 619.3, duration: 3.2, ease: "power1.inOut",
    onUpdate: () => { const q = p.getPointAtLength(o.v); d.setAttribute("transform", `translate(${q.x},${q.y})`); }}, 0.7); }
```

- Station dots pop (scale 2 → 1) exactly when the line reaches them (`time = start + duration × route_at / total`).
- **Pulse rings** at the arrival point: three white circles scaling 0.4 → 3 with opacity 1 → 0, staggered 0.35 s.
- **Labels** are HTML divs outside the SVG (Inter 900 28–34 px, spacing 4, text-shadow), positioned from map coords:
  `screenX = mapX + (x − viewBox.x) / scale`. Put a label on the side where it does not leave the 1080 frame.
- **Zoom:** either a second SVG with a tighter `viewBox` in the next scene, or scale a wrapper div. If you scale a wrapper,
  keep labels outside the zoom: fade the full-map labels out and a second set (at zoomed positions) in. Start the zoom on a
  later word than the scene cut.
- A number can count over the map (clock `9:00 → 9:54`, year `2023 → 2014`).

---

## 5. 2D character add-on ("karakter")

When the story has a human moment ("bayangkan…"), show it as a flat 2D cartoon in the same palette:
blue shirt `#2f6bff`, navy trousers `#1d2948`, black hair/eyes `#0a0f1e`, white shoes and collar, red bag `#e5484d`, muted skin `#e6cdb6`.

**Example: the ECRL door scene (11 s).** A white train side fills y 470–1210 (body gradient `#f1f4fb → #c9d2e6`, dark roof
band, blue stripe at y 1150). Three doors: two plain ones at the edges and the hero door in the middle (x 350, w 380,
y 560–1160), each door = dark interior + two glass panels (12 px navy frame, light-blue glass gradient). The character
stands **inside** the hero door behind the glass (clip the character to the door opening). Indicator lights above each
door; a platform with a white dashed safety line below; the station sign `KUALA TERENGGANU` hidden behind the train.

Character SVG (origin = between the feet; place it with an outer `<g transform="translate(cx,cy)">` and animate the
inner `#wk-char`. **Never put a GSAP transform on a `<g>` that already has a `transform` attribute**, or it jumps):

```html
<g transform="translate(625,1138)"><g id="wk-char"><g id="wk-bob">
  <g id="wk-bag">
    <rect x="-178" y="-160" width="92" height="150" rx="16" fill="#e5484d"/>
    <rect x="-178" y="-160" width="92" height="150" rx="16" fill="none" stroke="#9e2a31" stroke-width="5"/>
    <circle cx="-160" cy="-4" r="9" fill="#0a0f1e"/><circle cx="-104" cy="-4" r="9" fill="#0a0f1e"/>
    <g id="wk-handle"><rect x="-146" y="-222" width="7" height="64" fill="#5b6582"/><rect x="-125" y="-222" width="7" height="64" fill="#5b6582"/>
      <rect x="-152" y="-230" width="40" height="13" rx="6" fill="#0a0f1e"/></g>
  </g>
  <rect x="-40" y="-178" width="32" height="168" rx="14" fill="#1d2948"/><rect x="8" y="-178" width="32" height="168" rx="14" fill="#1d2948"/>
  <ellipse cx="-26" cy="-8" rx="28" ry="11" fill="#eef0ff"/><ellipse cx="26" cy="-8" rx="28" ry="11" fill="#eef0ff"/>
  <rect x="-64" y="-340" width="128" height="180" rx="38" fill="#2f6bff"/>
  <path d="M-22 -338 L0 -300 L22 -338" fill="#eef0ff"/>
  <rect x="-14" y="-362" width="28" height="30" fill="#e6cdb6"/>
  <path d="M-62 -318 L-84 -268" stroke="#2f6bff" stroke-width="32" stroke-linecap="round"/>
  <path d="M-84 -268 L-128 -214" stroke="#e6cdb6" stroke-width="22" stroke-linecap="round"/>
  <circle cx="-131" cy="-210" r="15" fill="#e6cdb6"/>
  <g id="wk-head">
    <circle cx="0" cy="-410" r="54" fill="#e6cdb6"/>
    <circle cx="-54" cy="-406" r="10" fill="#e6cdb6"/><circle cx="54" cy="-406" r="10" fill="#e6cdb6"/>
    <path d="M-57 -412 C-62 -482 62 -482 57 -412 C46 -446 -10 -456 -57 -412 Z" fill="#0a0f1e"/>
    <g id="wk-eyes"><ellipse cx="-19" cy="-404" rx="6.5" ry="9" fill="#0a0f1e"/><ellipse cx="19" cy="-404" rx="6.5" ry="9" fill="#0a0f1e"/></g>
    <line id="wk-brl" x1="-30" y1="-424" x2="-10" y2="-427" stroke="#0a0f1e" stroke-width="5" stroke-linecap="round"/>
    <line id="wk-brr" x1="10" y1="-427" x2="30" y2="-424" stroke="#0a0f1e" stroke-width="5" stroke-linecap="round"/>
    <path id="wk-smile" d="M-16 -380 Q0 -366 16 -380" fill="none" stroke="#0a0f1e" stroke-width="5" stroke-linecap="round"/>
    <path id="wk-sad" d="M-16 -372 Q0 -386 16 -372" fill="none" stroke="#0a0f1e" stroke-width="5" stroke-linecap="round" opacity="0"/>
    <path id="wk-sweat" d="M44 -452 C36 -436 40 -428 46 -428 C52 -428 56 -436 44 -452 Z" fill="#8fb3ff" opacity="0"/>
  </g>
  <g id="wk-ra">
    <path d="M62 -318 L74 -262" stroke="#2f6bff" stroke-width="32" stroke-linecap="round"/>
    <path d="M74 -262 L78 -200" stroke="#e6cdb6" stroke-width="22" stroke-linecap="round"/>
    <circle cx="78" cy="-194" r="16" fill="#e6cdb6"/>
  </g>
</g></g></g>
```

**Acting, each beat on its word:**

| VO word | Animation |
|---|---|
| "Bayangkan" | character rises in (y +30 → 0, back.out); idle bob y 0 → −5 yoyo every 0.55 s; blink (eyes scaleY 1 → .1 → 1, 0.07 s) every 2–2.5 s |
| "beg" | suitcase handle pops up (y 40 → 0), bag hops |
| "berdiri depan pintu" | character steps forward (scale 1.06 from the feet); white speech bubble `DAH SAMPAI!`; door lights turn blue + station chime |
| "pintu nombor dua" | white pill `PINTU 2 · KOC 1` above the train |
| "tak terbuka" | door panels jitter ±12 px (0.08 s × 6) but stay shut; its light blinks red; red ✕ badge pops; smile → frown, brows tilt, sweat drop slides down; bubble `?!`; buzzer sound |
| "pintu lain elok je" | the other doors slide open (panels move out, interior glows blue), blue ✓ badges; head turns to look |
| (same) | right arm rotates up to the glass (`rotation:-128, transformOrigin:"33% 10%"`), knocks (−128 ↔ −112 × 6), red bubble `BUKA LA!!`, knock sounds |
| "Tren jalan semula" | other doors shut; train jolts (x ±12), then slides out left (x −1700, 1.15 s, power2.in) carrying the character; white speed lines; rumble |
| "15 penumpang" | the empty platform shows the station sign, big red `15` and pill `PENUMPANG TERBAWA` |

Speech bubbles: white rounded rect (radius 30, Inter 900 38–46 px, dark text) with a CSS triangle tail; an angry bubble is red with white text.

---

## 6. Captions (one line, word-by-word)

- One line centred at **y 1452**, Inter 700 50 px, line-height 1.2, letter-spacing −0.3 px, text-shadow `0 4px 24px rgba(0,0,0,.8)`.
- The whole group appears dim `rgba(255,255,255,.36)` (fade + y 14 → 0 in 0.14 s, 0.06 s before its first word); each word
  turns **white at its spoken time**, or **red / blue** if it is a key word (red = loss, failure, anger: `bilion`, `tak`,
  `terbuka`, `15`, `hilang`, `gagal`; blue = places, trains, facts: `ECRL`, `ME32`, `Kuala Terengganu`, `VIP`).
- Grouping algorithm, max **30 characters**:
  1. split into sentences at `. ? ! …` or at a pause > 0.35 s;
  2. sentences longer than 30 chars split at commas and pack clauses up to 30 chars;
  3. any piece still too long is split where the two halves are most balanced, with a penalty for breaking pairs that belong
     together (`Kuala|Terengganu`, `mohon|maaf`, `tak|terbuka`, `tengah|hari`) or ending a line on `di ke dan yang untuk pada`.
- A group stays until 0.6 s after its last word or until the next group starts.
- **Fix the transcript** before using it (Whisper hears Malay names badly). Seen so far: `Isnain→Isnin`, `Tengganu→Terengganu`,
  `bag→beg`, `coach→koc`, `kota baru→Kota Bharu`, `di siasat→disiasat`, `jadikan→jadi kat`, `Eisencourt→Eisenkot`,
  `Likut→Likud`, `Mai Kaseh→MyKasih`, `Mycat→MyKad`. Numbers come as digits (`9.54`, `15`, `12.20`). Capitalise after `. ?`.

---

## 7. Motion rules

- Every scene: enters with opacity 0 → 1, y +40 → 0, scale .985 → 1 (0.28 s, power2.out), then a slow push-in to scale 1.035
  for the rest of the scene, and fades out in 0.16 s just before the cut. Scene 1 has no fade-in (thumbnail).
- **Scene cuts sit 0.1 s before the first word of the new idea.** Every animated beat lands on its word
  (local time = word start − scene start).
- Pops: scale 1.35–1.8 → 1, opacity 0 → 1, `back.out(2.2)`, 0.3 s. Rises: y 60 → 0, 0.45 s, power3.out.
  Stamps: scale 2.2 → 1 with a slight rotation, 0.22 s, power4.in. Bars: scaleY / scaleX from 0.
- Counting numbers use a proxy object tween with `onUpdate` writing `textContent`.
- The status pill top-right swaps with a pop (scale 1.6 → 1) on its trigger word and pulses (scale 1.2 yoyo) on key words.
- Red blob opacity follows the mood (`tl.to("#b-red", {opacity: .7}, wordTime)`).

---

## 8. Sound

No music (unless the user asks). VO at volume 1, an SFX bed at volume 0.5, mix ≈ −12 LUFS. All SFX are synthesised with
numpy into one mono 48 kHz WAV placed at beat times:

```python
import numpy as np, wave
SR = 48000; rng = np.random.default_rng(7)
def lp(x, fc):                                   # one-pole low-pass
    a = 1 - np.exp(-2*np.pi*fc/SR); y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += a*(x[i]-acc); y[i] = acc
    return y
def env(n, att, rel):
    e = np.ones(n); a, r = int(att*SR), int(rel*SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if r: e[-r:] *= np.linspace(1, 0, r)**2
    return e
def tone(f, d, att=.003, rel=None):
    n = int(d*SR); t = np.arange(n)/SR; return np.sin(2*np.pi*f*t)*env(n, att, rel if rel is not None else d*.8)
def noise(d): return rng.standard_normal(int(d*SR))
def whoosh(d=.38):                               # every scene cut (0.2 s before)
    n = int(d*SR); s = noise(d); t = np.arange(n)/SR
    return (lp(s, 2600)-lp(s, 300))*np.sin(np.pi*np.clip(t/d, 0, 1))**2*1.4
def pop():                                        # every pill / card / tick
    d = .1; n = int(d*SR); t = np.arange(n)/SR
    return np.sin(2*np.pi*(620*np.exp(-t*28)+200)*t)*env(n, .001, .09)*.7
def tick(f=2100): return tone(f, .035, .001, .03)*.35          # counting numbers, stations
def ching(f=1900):
    a = tone(f, .35, .002, .33); c = tone(f*1.5, .25, .002, .23); a[:len(c)] += .5*c; return a*.25
def impact(d=.6):                                 # stamps, bad-news words
    n = int(d*SR); t = np.arange(n)/SR; s = lp(noise(d), 800)*env(n, .002, d*.9)
    return s*1.1 + np.sin(2*np.pi*(75*np.exp(-t*4)+42)*t)*env(n, .002, d*.85)
def ding():
    a = tone(1320, .9, .002, .85); c = tone(1980, .6, .002, .55); a[:len(c)] += .4*c; return a*.35
def drain(d=.68):                                 # money / time going down
    n = int(d*SR); t = np.arange(n)/SR; f = 900*np.exp(-t*2.6)+120
    return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n, .01, .2)*.35
def square(f, d, g=.25):
    n = int(d*SR); t = np.arange(n)/SR; return np.sign(np.sin(2*np.pi*f*t))*env(n, .003, .02)*g
def buzzer(d=.5): return lp(square(220, d, 1) + square(331, d, .6), 2500)*.4       # door fault, error
def chime():                                      # station "ding-dong"
    a = tone(988, .9, .003, .85)*.5; b = tone(784, 1.1, .003, 1.05)*.5
    s = np.zeros(int(1.5*SR)); s[:len(a)] += a; i = int(.42*SR); s[i:i+len(b)] += b[:len(s)-i]; return s
def knock():
    d = .09; n = int(d*SR); t = np.arange(n)/SR
    return (np.sin(2*np.pi*160*t)*np.exp(-t*55) + lp(noise(d), 1500)*np.exp(-t*70)*.6)*.9
def rumble(d=1.6):                                # train leaving
    n = int(d*SR); t = np.arange(n)/SR; s = lp(noise(d), 180)*3 + np.sin(2*np.pi*(40+30*t/d)*t)*.5
    return s*np.sin(np.pi*np.clip(t/d, 0, 1))**1.5
def coins():                                      # money hook (RM… bilion)
    s = np.zeros(int(.6*SR))
    for k, f in enumerate((2600, 3100, 2800, 3400, 3000)):
        c = ching(f); i = int(k*.07*SR); s[i:i+len(c)] += c[:len(s)-i]
    return s
# usage: out = np.zeros(int(SR*TOTAL)); put(sig, time, gain) adds sig at time; normalise peak to 0.85; write 16-bit WAV.
```

Placement: whoosh at every cut; pop per pill/card/✓; ticks while a number counts or a route passes stations; chime when a
train arrives; buzzer + impact on the failure word; impact (+33 ms) on every stamp; drain when a bar or balance drops;
coins on a money hook; ding near the end card.

---

## 8b. Script rules (what to write for the VO)

- **45–55 s ≈ 120–130 Malay words**, casual spoken Malay ("tu", "je", "kau", "macam tu je").
- **Hook in the first 3 s with a number or a contrast:** "Lima puluh bilion ringgit. Tu kos bina ECRL. Tapi baru dua hari
  beroperasi… pintu tren pun tak boleh buka."
- Then the facts in order (when, where, what), one sentence per scene; a "bayangkan…" moment for the character scene;
  the official response; the cost to people (time, money); what is still unknown; end with a question to the viewer.
- **Making it "panas" (angrier) is allowed only through framing and contrast, never invented facts.** Use real numbers
  (cost, hours lost, number of people), put the official answer next to the harm ("Jawapan MRL? Mohon maaf."), repeat the
  hook number at the end ("Lima puluh bilion… dan benda paling asas, buka pintu, pun gagal."). Dramatisation must be
  framed ("Bayangkan…"). Do not add unverified claims from social media.
- Ship a **fact check** with every script: ✅ confirmed (with sources), ⚠️ estimate / approximate, ❌ left out (unverified).
  Party claims are labelled "dakwaan, belum dibuktikan".
- Give the script as **one paragraph** ready to paste into the TTS, plus a short scene table.

---

## 9. Process (with the user's approval stops)

1. **Research** the news: several Malaysian sources (Bernama, BH, Kosmo!, The Star, NST, Malay Mail, Utusan, RTM), official
   statements first. Note exact times, numbers, names.
2. **Storyboard**: one image with 9–11 frames (each 1080×1920 drawn at 0.375 scale) showing the real layout, the caption line
   and a note per frame (VO line, what moves, what sound). **Stop and wait.**
3. **Script** (paragraph + fact check). Revise on request (e.g. "buat lagi org marah"). **Wait for the VO.**
4. **VO arrives** (WAV): convert to MP3, transcribe word-level (Whisper small, language ms), fix names.
5. **Build**: derive scene cuts and every beat from word times with a phrase finder
   (`T("tak terbuka")` → start time of that phrase, prefix match on normalised tokens, optional `after=` to find a later
   occurrence). TOTAL = VO length + 2.4 s (room for the end card). Generate the scene HTML, captions, SFX.
6. **Check** (lint, layout overlap, text ≥ 28 px, lines on screen long enough), take stills at 15–20 beat times and look at
   them: labels inside the frame, nothing covering a face, captions clear.
7. **Preview** 540×960 and wait, unless the user said "proceed final" / "proceed terus final" (then render straight away).
8. **Final render** 1080×1920, then a **cover** (big hook text top, a strong still from the character or map scene below,
   one-line strap) and a **TikTok caption** (2–4 sentences with the hook number, a question, sources, 6–8 hashtags).
9. Tell the user what is approximate (station positions, estimates, drawn train is not the real livery, date-bound pills).

---

## 10. Tech pipeline

The original is built with **HyperFrames** (HTML + GSAP compositions rendered to MP4 by a headless browser). Any equivalent
works: one HTML page with a **paused GSAP timeline** that is driven frame by frame.

Structure used:

- `index.html`: root 1080×1920 with bg, grid, blobs, top bar, status pills, one host per scene (start, duration), the
  captions layer, vignette, `<audio>` for VO and SFX; a root timeline for blobs and status pills.
- `compositions/<scene>.html`: each scene's CSS + HTML + its own paused timeline registered as
  `window.__timelines["<scene>"] = tl`.
- `tools/build.py`: Python that reads the transcript, sets `SCENES` and beats, writes all HTML (so timings regenerate
  when the VO changes). `tools/make_sfx.py`: the SFX bed from `beats.json`.

**If you don't have HyperFrames**, render the same page yourself:

```js
// render.cjs: node render.cjs index.html frames/   (then ffmpeg)
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const [src, outDir] = process.argv.slice(2); const FPS = 30;
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.resolve(src)); await p.evaluate(() => document.fonts.ready);
  const total = await p.evaluate(() => window.TOTAL);               // seconds
  for (let f = 0; f < Math.round(total * FPS); f++) {
    await p.evaluate(t => window.seekAll(t), f / FPS);              // seeks every timeline: tl.seek(t - sceneStart)
    await p.screenshot({ path: `${outDir}/${String(f).padStart(5, '0')}.png` });
  }
  await b.close();
})();
```

```bash
ffmpeg -framerate 30 -i frames/%05d.png -i voiceover.mp3 -i sfx.wav \
  -filter_complex "[2]volume=0.5[s];[1][s]amix=inputs=2:normalize=0,loudnorm=I=-12:TP=-1[a]" \
  -map 0:v -map "[a]" -c:v libx264 -pix_fmt yuv420p -crf 18 -c:a aac -b:a 192k -shortest final.mp4
```

All animation must be **seekable**: GSAP timelines only, no `setTimeout`, no CSS animations, no random values at runtime.

---

## 11. Example: ECRL "RM50 Bilion, Pintu Tak Buka" (54 s, 11 scenes)

| Time | Scene | VO | On screen |
|---|---|---|---|
| 0:00 | hook | "Lima puluh bilion ringgit. Tu kos bina ECRL," | `RM50 BILION` huge over a faint route map, pill `KOS BINA ECRL`, coins |
| 0:03.6 | pintu | "tapi baru dua hari beroperasi. Pintu tren pun tak boleh buka." | pill `BARU 2 HARI BEROPERASI`, big door jitters, red ✕ draws, stamp `PINTU TAK BUKA` |
| 0:07.3 | peta | "Isnin, pukul 9.54 pagi, tren ME32 berhenti di stesen Kuala Terengganu." | Peninsula map, route draws Gombak→KT with red train dot, clock 9:00→9:54, pill `TREN ME32`, pulse rings at KT; top pill → `ME32 · 9.54 PG` |
| 0:13.5 | watak | "Bayangkan, beg dah pegang… tak terbuka. Pintu lain elok je. Tren jalan semula, 15 penumpang terbawa" | the 2D character scene (§5); top pill → red `15 TERLEPAS` |
| 0:24.2 | jauh | "lebih sejam lagi, sampai Kota Bharu." | zoomed map KT→KB, dot moves, KT red `TERLEPAS`, `15 PENUMPANG`, pill `+ LEBIH 1 JAM` |
| 0:26.7 | tiket | "Stesen yang mereka beli tiket, depan mata, tapi tak dapat turun." | ticket card (KUALA TERENGGANU, ME32, 9:54, pintu 2 koc 1), stamp `TAK DAPAT TURUN` |
| 0:30.5 | mrl | "Jawapan MRL? Mohon maaf. Bagi makan tengah hari percuma, duduk ruang VIP." | quote card "mohon maaf.", two ✓ tiles |
| 0:35.6 | balik | "Lepas tu tunggu tren pukul 12.20… Lebih tiga jam hilang macam tu je." | M33 12:20 card, red time bar 9:54 → ±1:20, big `3+` + stamp `JAM HILANG` |
| 0:41.8 | punca | "Punca? Masih disiasat." | blue ring + "?", pill `MASIH DISIASAT` |
| 0:43.8 | gagal | "Lima puluh bilion… dan benda paling asas, buka pintu, pun gagal." | `RM50` counts again, card `BUKA PINTU · BENDA PALING ASAS`, stamp `GAGAL` |
| 0:48.7 | pilih | "Kalau jadi kat kau, cukup ke sekadar mohon maaf?" | A `CUKUP MOHON MAAF?` / B `MESTI ADA YANG BERTANGGUNGJAWAB?`, pill `KAU PILIH A ATAU B? KOMEN ↓` |

---

## 12. Pitfalls already solved

- CSS `font:` shorthand resets `line-height`: always write `line-height` after `font`.
- GSAP on an SVG `<g>` that already has `transform="translate(...)"` overwrites it and the element jumps: wrap it.
- Rotating an SVG arm: GSAP uses the element's bounding box for `transformOrigin`; give it in % of the bbox (shoulder ≈ "33% 10%").
- Round-cap dashed paths (the ✕, ring arcs) show a dot before they "draw": keep them `opacity:0` until the draw starts.
- Repeated `fromTo` on one target makes the earliest "from" state wrong when seeking: use one `fromTo` then `.to`, or
  `immediateRender:false` on the later ones.
- Labels near the frame edge get cut: flip them to the other side of their point.
- Emoji don't render in the headless font stack and break the palette: use drawn ✓ / ✕ circles.
- Text that a stamp or train covers on purpose must be marked as intentional, or overlap checks complain.
- A line or pill must stay on screen ≥ 0.5 s + 0.3 s per word: move pops earlier rather than shortening.
- Whisper splits on pauses mid-phrase ("buka … pintu"): don't break a caption group on a pause inside a fixed phrase.
- Date-bound text ("BARU 2 HARI", "HARI KE-4", "19 HARI LAGI") is in the VO, pill and cover: tell the user to post that day.

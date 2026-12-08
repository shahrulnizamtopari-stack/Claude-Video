"""Generates index.html, compositions/captions.html and compositions/gfx.html from the edit plan below.

Style "PUNCH" (after the reference talking-head edit the user sent): heavy italic upper-case captions
(Montserrat 900 italic) centred on the chest or on the dark wall above the head, revealed word by word
with a pop; key words big in glowing lime, bad-news words in red; black-and-white "bad news" beats that
flash back to colour with an orange light leak; numbered lime tiles, stacked white cards, a ring timer,
B-roll product shown as a card on a white-to-lime paper; hard punch-ins every 1-3 s.

Every number that matters lives here or in tools/gfx.template.html.
Edit, run `python3 tools/build.py`, then `npx hyperframes check`.  Timeline seconds (T) match tools/edl.json.
"""
import json, os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUR = 29.95
VOICE = 28.34
W, H = 1080, 1920
LIME = "#DFFF4F"
RED = "#FF3B3B"
INK = "#1A1A1A"

# ---------------------------------------------------------------- picture edit
# Talking-head media starts come from tools/edl.json (segment holding T0), so the picture stays in sync with the voice.
_SEGS = json.load(open(os.path.join(ROOT, "tools/edl.json")))["segments"]


def th(vid, f, a, b, grade="std"):
    """A talking-head shot: media start = the voice segment's source time at T a."""
    seg = [s for s in _SEGS if s["start"] <= a + 1e-6][-1]
    return (vid, f, a, b, round(seg["src_in"] + a - seg["start"], 3), grade)


# (id, file, T start, T end, media start, grade)   -- the voice track runs underneath, untouched
# Mite / follicle shots are AI illustrations: each carries an ILUSTRASI tag (gfx.template.html).
SHOTS = [
    ("v-mite0", "br_mite", 0.00, 0.49, 0.30, "std"),      # frame 0 = thumbnail: mite crawling out of a pore
    ("v-tidur", "br_tidur", 0.49, 1.86, 1.40, "std"),     # malam masa korang tidur (push-in to the cheek)
    th("v-h3", "th1", 1.86, 3.10),                        # ada hama halus
    ("v-mite1", "br_mite", 3.10, 4.38, 1.20, "std"),      # merayap keluar kat kulit korang
    ("v-pori", "br_pori", 4.38, 5.64, 0.50, "std"),       # dia makan minyak kulit
    th("v-h5", "th1", 5.64, 6.30),                        # duduk dalam (points at his nose)
    ("v-fol", "br_folikel", 6.30, 7.08, 2.40, "std"),     # liang roma
    th("v-y1", "thY", 7.08, 8.70, "bw"),                  # hampir semua orang dewasa ada
    th("v-y2", "thY", 8.70, 9.59),
    th("v-y3", "thY", 9.59, 10.79),
    th("v-y4", "thY", 10.79, 11.86),
    th("v-y5", "thY", 11.86, 13.28),
    ("v-prod", "br_botol", 13.28, 14.40, 0.60, "card"),   # ClearLab Sulfur: product card on lime paper
    th("v-x1", "thX", 14.40, 16.29),
    th("v-x3", "thX", 16.29, 17.50),
    th("v-x4", "thX", 17.50, 18.19),
    th("v-x5", "thX", 18.19, 19.38),
    ("v-pam", "br_pam", 19.38, 20.36, 1.80, "std"),       # guna masa mandi
    ("v-buih", "br_buih", 20.36, 21.18, 2.20, "std"),     # buih lembut
    th("v-x8", "thX", 21.18, 22.15),
    th("v-f1", "th4", 22.15, 22.96),
    th("v-f2", "th4", 22.96, 24.67),
    th("v-f3", "th4", 24.67, 25.60),
    ("v-mite2", "br_mite", 25.60, 27.01, 2.40, "std"),    # selesa sangat kat kulit korang (+ red X)
    th("v-f4", "th4_hold", 27.01, DUR),
]
_ADJ = {"contrast": 0.16, "highlights": -0.25, "shadows": -0.02, "blacks": -0.06, "vibrance": -0.08, "temperature": 0.03}
GRADES = {
    "std": {"adjust": _ADJ, "details": {"vignette": 0.38}},
    "bw": {"adjust": {**_ADJ, "saturation": -1.0, "contrast": 0.3, "vibrance": 0}, "details": {"vignette": 0.45}},
    "card": {"adjust": _ADJ},
}
PAPER = (13.28, 14.40)


def P(t, vid, s, x=0, d=None, ds=0.04, dx=0):
    """Hard punch-in at T t (scale s, chin kept above the chest caption: ty = -100(s-1)), then a slow drift to the
    shot's end or d seconds."""
    y = 0 if s <= 1.001 else round(-100 * (s - 1), 1)
    out = [(t, f"#{vid}", dict(scale=s, x=x, y=y), 0, None)]
    if d:
        s2 = s + ds
        y2 = 0 if s2 <= 1.001 else round(-100 * (s2 - 1), 1)
        out.append((t, f"#{vid}", dict(scale=s2, x=x + dx, y=y2), d, "none"))
    return out


def B(t, vid, s0, s1, d, y1=0):
    """B-roll: set + slow push."""
    return [(t, f"#{vid}", dict(scale=s0, x=0, y=0), 0, None), (t, f"#{vid}", dict(scale=s1, y=y1), d, "none")]


# reframes: (T, selector, props, duration or 0 for a hard set, ease)
# origin = frame centre; |x| <= 540*(s-1), |y| <= 960*(s-1) keeps the frame covered.
# thY / thX hold the bottle on the right (punches use x <= 0 to keep it in frame), th4 on the left from ~1 s (x > 0).
MOVES = [
    *B(0.00, "v-mite0", 1.1, 1.14, 0.49),
    *B(0.49, "v-tidur", 1.0, 1.08, 1.37),
    *P(1.86, "v-h3", 1.12, d=0.44),
    *P(2.30, "v-h3", 1.36, d=0.80, ds=0.03),            # punch: HAMA HALUS
    *B(3.10, "v-mite1", 1.12, 1.26, 1.28),
    *B(4.38, "v-pori", 1.0, 1.1, 1.26),
    *P(5.64, "v-h5", 1.2, d=0.66, ds=0.03),
    *B(6.30, "v-fol", 1.0, 1.08, 0.78),
    *P(7.08, "v-y1", 1.1, d=0.74),
    *P(7.82, "v-y1", 1.32, d=0.88, ds=0.03),            # punch: ORANG DEWASA
    *P(8.70, "v-y2", 1.0, d=0.89, ds=0.03),
    *P(9.59, "v-y3", 1.12, d=1.20),
    *P(10.79, "v-y4", 1.2, d=0.35),
    *P(11.14, "v-y4", 1.42, d=0.72, ds=0.03),           # punch: HAMA SUKA
    *P(11.86, "v-y5", 1.0, d=1.42, ds=0.05),
    # product: the clip becomes a rounded card on lime paper
    (13.28, "#v-prod", dict(scale=0.46, x=0, y=-300, opacity=0, rotation=-4), 0, None),
    (13.28, "#v-prod", dict(scale=0.5, y=-300, opacity=1, rotation=0), 0.42, "back.out(1.6)"),
    (13.70, "#v-prod", dict(scale=0.53, y=-306), 0.70, "none"),
    *P(14.40, "v-x1", 1.0, d=0.50, ds=0.03),
    *P(14.90, "v-x1", 1.16, x=-20, d=0.52, ds=0.03),    # punch: SULFUR
    *P(15.42, "v-x1", 1.3, x=-20, d=0.87, ds=0.03),     # punch: 3 DALAM 1
    *P(16.29, "v-x3", 1.0, d=1.21, ds=0.03),            # tiles: keep it wide
    *P(17.50, "v-x4", 1.08, x=-40, d=0.69, ds=0.02),
    *P(18.19, "v-x5", 1.0, d=1.19, ds=0.03),
    *B(19.38, "v-pam", 1.08, 1.18, 0.98, 40),
    *B(20.36, "v-buih", 1.12, 1.2, 0.82, -20),
    *P(21.18, "v-x8", 1.12, x=-50, d=0.64),
    *P(21.82, "v-x8", 1.34, x=-100, d=0.33, ds=0.02),   # punch: SEGAR
    *P(22.15, "v-f1", 1.2, x=-60, d=0.81, ds=0.03),     # SENSITIF (bottle still on the right here)
    *P(22.96, "v-f2", 1.06, x=30, d=1.02),
    *P(23.98, "v-f2", 1.3, x=80, d=0.69, ds=0.03),      # KENA MATA
    *P(24.67, "v-f3", 1.14, x=60, d=0.93),
    *B(25.60, "v-mite2", 1.1, 1.22, 1.41),
    *P(27.01, "v-f4", 1.0, d=DUR - 27.01, ds=0.05),     # CTA: wide, he points down
]

# ---------------------------------------------------------------- sound
SFX = [
    ("sx-crawl0", "sfx_crawl.wav", 0.00, 0.4),
    ("sx-tidur", "whoosh-short.mp3", 0.44, 0.25),
    ("sx-hama", "pop.mp3", 2.30, 0.3),
    ("sx-crawl1", "sfx_crawl.wav", 3.10, 0.45),
    ("sx-crawl2", "sfx_crawl.wav", 6.30, 0.35),
    ("sx-bw1", "sfx_impact.wav", 7.08, 0.55),
    ("sx-rise1", "sfx_riser.wav", 8.20, 0.4),
    ("sx-leak1", "whoosh-short.mp3", 8.58, 0.35),
    ("sx-c1", "pop.mp3", 8.76, 0.32),
    ("sx-c2", "pop.mp3", 9.70, 0.32),
    ("sx-suka", "pop.mp3", 11.14, 0.3),
    ("sx-prod", "whoosh-short.mp3", 13.22, 0.35),
    ("sx-shine", "sparkle.mp3", 13.55, 0.22),
    ("sx-3in1", "pop.mp3", 15.42, 0.35),
    ("sx-f0", "click-soft.mp3", 16.37, 0.4),
    ("sx-f1", "pop.mp3", 16.70, 0.32),
    ("sx-f2", "pop.mp3", 17.58, 0.32),
    ("sx-f3", "pop.mp3", 18.30, 0.32),
    ("sx-mandi", "whoosh-short.mp3", 19.34, 0.22),
    ("sx-crawl3", "sfx_crawl.wav", 25.60, 0.4),
    ("sx-x", "click.mp3", 26.16, 0.3),
    ("sx-cta", "whoosh-short.mp3", 26.98, 0.25),
    ("sx-tap", "click.mp3", 27.40, 0.35),
    ("sx-tap2", "click.mp3", 29.00, 0.25),
]
MUSIC_VOL = 0.3

# ---------------------------------------------------------------- captions
# Word clock (timeline seconds): faster-whisper on assets/audio/voice.wav; segment-first words moved to the speech
# onset in the envelope. Fixes: "Clear Lab" -> ClearLab, "satu" shown as 1 ("3 DALAM 1", as on the pack).
# TAHU TAK? is on screen from frame 0 (thumbnail).
WORDS = """Tahu 0.00 tak? 0.00 Malam 0.60 masa 1.00 korang 1.24 tidur, 1.48 ada 2.00 hama 2.30 halus 2.66
merayap 3.12 keluar 3.56 kat 3.76 kulit 3.94 korang? 4.16 Dia 4.48 makan 4.68 minyak 5.04 kulit, 5.36
duduk 5.72 dalam 6.16 liang 6.44 roma. 6.70 Hampir 7.12 semua 7.54 orang 7.82 dewasa 8.02 ada. 8.42
Kulit 8.76 berminyak, 9.04 peluh 9.70 tak 9.98 cuci 10.14 bersih, 10.40 Itu 10.84 yang 10.96 hama 11.14 suka. 11.42
Sebab 11.94 tu 12.22 ramai 12.36 tukar 12.68 ke 13.08 ClearLab 13.32 Sulfur 13.70 ni. 14.14
Sabun 14.48 sulfur, 14.90 3 15.42 dalam 15.72 1. 15.94 Bantu 16.35 bersihkan 16.70 hama, 17.18 kawal 17.58
minyak, 17.90 kurangkan 18.30 rasa 18.78 gatal. 18.98 Guna 19.45 masa 19.72 mandi, 19.96 buih 20.50 lembut, 20.84
kulit 21.30 rasa 21.60 segar. 21.82 Kulit 22.20 sensitif, 22.50 cuba 23.02 sikit 23.36 dulu, 23.52 elak 23.98
kena 24.12 mata. 24.28 Jangan 24.76 bagi 25.16 hama 25.46 selesa 25.74 sangat 26.16 kat 26.40 kulit 26.52
korang. 26.76 Tekan 27.04 beg 27.40 kuning 27.56 kat 27.84 bawah 27.96 ni. 28.28""".split()
WORDS = [(WORDS[i], float(WORDS[i + 1])) for i in range(0, len(WORDS), 2)]

CHEST, TOP = 1140, 330
# optional 6th field: "l" / "r" puts the group in a side column (x, width) clear of the bottle he holds
SIDE = {"c": (0, 1080), "l": (40, 540), "r": (420, 580)}
# (T start, T end, lines, top px, theme[, side])
# lines: (kind, n words)  s = small white line, K = big lime key, R = big red key.
# theme "none" = the words are carried by a graphic in gfx.template.html (still consumed here, in order).
CAPS = [
    (0.00, 0.47, [("K", 2)], CHEST, "dark"),                     # TAHU TAK?
    (0.51, 1.84, [("s", 2), ("K", 2)], CHEST, "dark"),           # malam masa / KORANG TIDUR,
    (1.88, 3.08, [("s", 1), ("K", 2)], CHEST, "dark"),           # ada / HAMA HALUS
    (3.12, 4.36, [("R", 2), ("s", 3)], CHEST, "dark"),           # MERAYAP KELUAR / kat kulit korang?
    (4.42, 5.62, [("s", 2), ("K", 2)], CHEST, "dark"),           # dia makan / MINYAK KULIT,
    (5.66, 7.06, [("s", 2), ("K", 2)], CHEST, "dark"),           # duduk dalam / LIANG ROMA.
    (7.10, 8.68, [("s", 2), ("R", 2), ("s", 1)], CHEST, "dark"),  # hampir semua / ORANG DEWASA / ada. (B&W)
    (8.72, 10.77, [("s", 6)], 0, "none"),                        # kulit berminyak, peluh tak cuci bersih -> cards
    (10.81, 11.84, [("s", 2), ("K", 2)], CHEST, "dark"),         # itu yang / HAMA SUKA.
    (11.90, 13.26, [("s", 3), ("K", 2)], CHEST, "dark", "l"),    # sebab tu ramai / TUKAR KE
    (13.30, 14.38, [("K", 2), ("s", 1)], 1190, "light"),         # CLEARLAB SULFUR / ni.
    (14.44, 15.38, [("s", 1), ("K", 1)], CHEST, "dark", "l"),    # sabun / SULFUR,
    (15.40, 16.27, [("K", 2), ("K", 1)], CHEST, "dark", "l"),    # 3 DALAM / 1.
    (16.31, 19.36, [("s", 8)], 0, "none"),                       # bantu ... -> 1 2 3 tiles
    (19.40, 20.34, [("s", 2), ("K", 1)], TOP, "dark"),           # guna masa / MANDI, (pump B-roll)
    (20.38, 21.16, [("s", 1), ("K", 1)], TOP, "dark"),           # buih / LEMBUT, (lather B-roll)
    (21.20, 22.13, [("s", 2), ("K", 1)], CHEST, "dark", "l"),    # kulit rasa / SEGAR.
    (22.19, 22.94, [("s", 1), ("K", 1)], CHEST, "dark", "l"),    # kulit / SENSITIF,
    (22.98, 23.96, [("s", 2), ("K", 1)], CHEST, "dark", "r"),    # cuba sikit / DULU,
    (23.98, 24.65, [("s", 1), ("R", 1), ("R", 1)], CHEST, "dark", "r"),  # elak / KENA / MATA.
    (24.70, 25.58, [("s", 2), ("K", 1)], CHEST, "dark", "r"),    # jangan bagi / HAMA
    (25.62, 26.99, [("R", 2), ("s", 3)], TOP, "dark"),           # SELESA SANGAT / kat kulit korang. (mite + X)
    (27.03, DUR, [("s", 6)], 0, "none"),                         # CTA card
]

# ---------------------------------------------------------------- html helpers


def fmt(v):
    return f"{v:.3f}".rstrip("0").rstrip(".")


def js_props(d):
    return "{" + ", ".join(f"{k}: {fmt(v) if isinstance(v, (int, float)) else json.dumps(v)}" for k, v in d.items()) + "}"


def attr_json(d):
    return json.dumps(d, separators=(",", ":")).replace('"', "&quot;")


def dur_of(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                 os.path.join(ROOT, "assets/audio", f)], capture_output=True, text=True).stdout)


def build_index():
    vids = []
    for i, (vid, f, a, b, ms, g) in enumerate(SHOTS):
        cls = "clip shot card" if g == "card" else "clip shot"
        vids.append(f'      <video id="{vid}" class="{cls}" src="assets/footage/{f}.mp4" muted playsinline '
                    f'data-color-grading="{attr_json(GRADES[g])}" '
                    f'data-start="{fmt(a)}" data-duration="{fmt(b - a)}" data-media-start="{fmt(ms)}" '
                    f'data-track-index="{1 + i % 2}" style="z-index:{2 + i}"></video>')
    auds = [f'      <audio id="voice" class="clip" src="assets/audio/voice.wav" data-start="0" data-duration="{fmt(VOICE)}" data-track-index="10" data-volume="1"></audio>',
            f'      <audio id="music" class="clip" src="assets/audio/music.wav" data-start="0" data-duration="{fmt(DUR)}" data-track-index="11" data-volume="{MUSIC_VOL}" data-fade-out="0.3"></audio>']
    for k, (sid, f, t, v) in enumerate(SFX):
        d = min(dur_of(f), DUR - t)
        auds.append(f'      <audio id="{sid}" class="clip" src="assets/audio/{f}" data-start="{fmt(t)}" data-duration="{fmt(d)}" data-track-index="{12 + k % 3}" data-volume="{v}"></audio>')
    moves = []
    for t, sel, props, d, ease in MOVES:
        if d == 0:
            moves.append(f'      tl.set("{sel}", {js_props(props)}, {fmt(t)});')
        else:
            moves.append(f'      tl.to("{sel}", {{ ...{js_props(props)}, duration: {fmt(d)}, ease: "{ease}" }}, {fmt(t)});')
    pa, pb = PAPER
    html = f'''<!doctype html>
<html lang="ms">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #111; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: #111; }}
      .shot {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
      .shot.card {{ border-radius: 64px; box-shadow: 0 50px 110px rgba(60, 70, 0, 0.32), 0 10px 28px rgba(40, 40, 0, 0.22); }}
      #paper {{ position: absolute; inset: 0; background: radial-gradient(110% 70% at 50% 30%, #FFFFFF 0%, #FBFDEB 45%, #F1F8B8 80%, #E6F28A 100%); }}
    </style>
  </head>
  <body>
    <!-- ClearLab Sulfur Mite Removal (version B, mites) - TikTok affiliate edit, PUNCH style. Generated by tools/build.py (edit the plan there). -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{fmt(DUR)}" data-width="{W}" data-height="{H}">
      <div id="paper" class="clip" data-start="{fmt(pa)}" data-duration="{fmt(pb - pa)}" data-track-index="3" style="z-index:1"></div>
{chr(10).join(vids)}
{chr(10).join(auds)}
      <div id="gfx" data-composition-id="gfx" data-composition-src="compositions/gfx.html" data-start="0" data-duration="{fmt(DUR)}"
        data-track-index="20" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:50"></div>
      <div id="caps" data-composition-id="caps" data-composition-src="compositions/captions.html" data-start="0" data-duration="{fmt(DUR)}"
        data-track-index="21" data-track-kind="captions" data-width="{W}" data-height="{H}" style="z-index:60"></div>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join(moves)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
    open(os.path.join(ROOT, "index.html"), "w").write(html)


def key_size(text, theme, width=1080):
    """Big key words shrink to fit the column (Montserrat 900 italic upper-case ~0.74 em per glyph)."""
    base = 100 if theme == "light" else 118
    avail = 940 if width >= 1080 else width - 30
    return min(base, int(avail / (0.74 * max(1, len(text)))))


def pop(sid, st):
    if st <= 0.001:   # frame 0 is the thumbnail: the first word is already there
        return f'    tl.set("#{sid}", {{ opacity: 1, scale: 1, filter: "blur(0px)" }}, 0);'
    return (f'    tl.fromTo("#{sid}", {{ opacity: 0, scale: 0.55, filter: "blur(6px)" }}, '
            f'{{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.2, ease: "back.out(2.4)" }}, {fmt(st)});')


def build_captions():
    rows, anims = [], []
    wi = 0
    for gi, (a, b, lines, top, theme, *al) in enumerate(CAPS):
        cx, cw = SIDE[al[0] if al else "c"]
        gid = f"cap{gi}"
        lhtml = []
        for li, (kind, n) in enumerate(lines):
            words = WORDS[wi: wi + n]
            wi += n
            if theme == "none":
                continue
            lid = f"{gid}l{li}"
            spans = []
            cls = {"s": "s", "K": "k", "R": "k r"}[kind]
            style = ""
            if kind != "s":
                style = f' style="font-size:{key_size(" ".join(w for w, _ in words), theme, cw)}px"'
            for k, (w, t) in enumerate(words):
                sid = f"{lid}w{k}"
                spans.append(f'<span class="w" id="{sid}">{w.upper() if kind != "s" else w}</span>')
                anims.append(pop(sid, max(a, t - 0.05) if t > 0.001 else 0))
            lhtml.append(f'<div class="ln {cls}" id="{lid}"{style}>{"".join(spans)}</div>')
        if theme == "none":
            continue
        rows.append(f'    <div id="{gid}" class="clip cap {theme}" data-start="{fmt(a)}" data-duration="{fmt(b - a)}" data-track-index="1" '
                    f'style="top:{top}px;left:{cx}px;width:{cw}px"><div class="in" id="{gid}in">{"".join(lhtml)}</div></div>')
        if b < DUR - 0.01:
            anims.append(f'    tl.to("#{gid}in", {{ opacity: 0, scale: 0.92, duration: 0.1, ease: "power2.in" }}, {fmt(b - 0.11)});')
    assert wi == len(WORDS), (wi, len(WORDS))
    html = f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    #root .cap {{ position: absolute; left: 0; width: 100%; text-align: center; overflow: visible; }}
    #root .in {{ display: inline-block; max-width: 1000px; position: relative; transform-origin: 50% 50%; }}
    #root .dark .in::before {{ content: ""; position: absolute; left: -110px; right: -110px; top: -60px; bottom: -60px; z-index: -1;
      background: radial-gradient(closest-side, rgba(0,0,0,0.5), rgba(0,0,0,0.25) 60%, rgba(0,0,0,0)); }}
    #root .ln {{ font-family: "Montserrat", sans-serif; font-style: italic; font-weight: 900; white-space: nowrap; text-transform: none; }}
    #root .ln .w {{ display: inline-block; margin: 0 0.12em; transform-origin: 50% 70%; }}
    #root .ln.s {{ font-size: 56px; line-height: 1.1; letter-spacing: 0.005em; color: #FFFFFF; text-transform: uppercase; }}
    #root .ln.k {{ line-height: 0.98; letter-spacing: -0.01em; color: {LIME}; margin-top: 4px; }}
    #root .dark .ln.s {{ text-shadow: 0 3px 0 rgba(0,0,0,0.35), 0 6px 22px rgba(0,0,0,0.6); }}
    #root .dark .ln.k {{ text-shadow: 0 0 26px rgba(223,255,79,0.55), 0 0 6px rgba(223,255,79,0.35), 0 5px 0 rgba(0,0,0,0.3); }}
    #root .dark .ln.k.r {{ color: {RED}; text-shadow: 0 0 28px rgba(255,59,59,0.65), 0 0 6px rgba(255,59,59,0.4), 0 5px 0 rgba(0,0,0,0.35); }}
    #root .light .ln.s {{ color: #5E6146; font-size: 50px; }}
    #root .light .ln.k {{ color: {INK}; }}
  </style>
  <div id="root" data-composition-id="caps" data-width="{W}" data-height="{H}" data-layout-allow-overflow>
{chr(10).join(rows)}
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(anims)}
    window.__timelines["caps"] = tl;
  </script>
</template>
'''
    open(os.path.join(ROOT, "compositions/captions.html"), "w").write(html)


def build_gfx():
    html = open(os.path.join(ROOT, "tools/gfx.template.html")).read()
    open(os.path.join(ROOT, "compositions/gfx.html"), "w").write(html)


if __name__ == "__main__":
    build_index(); build_captions(); build_gfx()
    print("built")

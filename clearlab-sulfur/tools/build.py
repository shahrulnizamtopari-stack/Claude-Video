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
DUR = 31.60
VOICE = 30.00
W, H = 1080, 1920
LIME = "#DFFF4F"
RED = "#FF3B3B"
INK = "#1A1A1A"

# ---------------------------------------------------------------- picture edit
# Talking-head media starts come from tools/edl.json (segment holding T0), so the picture stays in sync with the voice.
_SEGS = json.load(open(os.path.join(ROOT, "tools/edl.json")))["segments"]


def th(vid, f, a, b, grade="std", src=None):
    """A talking-head shot: media start = the voice segment's source time at T a."""
    seg = [s for s in _SEGS if s["start"] <= a + 1e-6][-1]
    return (vid, f, a, b, round(seg["src_in"] + a - seg["start"], 3), grade)


# (id, file, T start, T end, media start, grade)   -- the voice track runs underneath, untouched
SHOTS = [
    th("v-h1", "th1_hook", 0.00, 0.75),
    th("v-h2", "th1_hook", 0.75, 3.96),
    ("v-garu", "br_garu", 3.96, 6.95, 0.30, "bw"),        # badan selalu gatal, berminyak, naik bintik kecil
    th("v-a1", "thA", 6.95, 8.21),
    th("v-a2", "thA", 8.21, 9.80),
    th("v-a3", "thA", 9.80, 10.78),
    ("v-sabun", "br_sabun", 10.78, 12.24, 0.80, "bw"),    # sabun biasa kadang tak cukup
    th("v-a5", "thA", 12.24, 13.75),
    ("v-prod", "br_botol", 13.75, 14.86, 0.60, "card"),   # ClearLab Sulfur: product card on lime paper
    th("v-c1", "thC", 14.86, 16.83),
    th("v-c3", "thC", 16.83, 18.03),
    th("v-c4", "thC", 18.03, 18.74),
    th("v-c5", "thC", 18.74, 19.92),
    ("v-pam", "br_pam", 19.92, 20.64, 2.10, "std"),       # pam sikit
    ("v-buih", "br_buih", 20.64, 21.41, 2.20, "std"),     # buih lembut
    ("v-bilas", "br_bilas", 21.41, 22.03, 0.60, "std"),   # bilas
    th("v-c9", "thC", 22.03, 22.99),
    ("v-mandi", "br_buih", 22.99, 24.12, 0.0, "std"),    # guna masa mandi
    th("v-b1", "thB", 24.12, 25.13),
    th("v-b2", "thB", 25.13, 26.02),
    th("v-b3", "thB", 26.02, 27.08),
    th("v-b4", "thB", 27.08, 28.08),
    th("v-b5", "thB", 28.08, 28.65),
    th("v-b6", "thB_hold", 28.65, DUR),
]
_ADJ = {"contrast": 0.16, "highlights": -0.25, "shadows": -0.02, "blacks": -0.06, "vibrance": -0.08, "temperature": 0.03}
GRADES = {
    "std": {"adjust": _ADJ, "details": {"vignette": 0.38}},
    "bw": {"adjust": {**_ADJ, "saturation": -1.0, "contrast": 0.3, "vibrance": 0}, "details": {"vignette": 0.45}},
    "card": {"adjust": _ADJ},
}
PAPER = (13.75, 14.86)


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


# reframes: (T, selector, props, duration or 0 for a hard set, ease)
# origin = frame centre; |x| <= 540*(s-1), |y| <= 960*(s-1) keeps the frame covered.
# His face fills y 130-1060 at 1.0x; ty = -100(s-1) keeps the chin near y 1050 so the chest captions (y 1140) clear it.
MOVES = [
    *P(0.00, "v-h1", 1.0, d=0.75, ds=0.03),
    *P(0.75, "v-h2", 1.14, d=1.37),
    *P(2.12, "v-h2", 1.36, d=0.68, ds=0.03),            # punch: HAMA HALUS
    *P(2.80, "v-h2", 1.2, d=0.70),
    *P(3.50, "v-h2", 1.48, d=0.46, ds=0.03),            # punch: TAK NAMPAK
    (3.96, "#v-garu", dict(scale=1.06, x=0, y=0), 0, None),
    (3.96, "#v-garu", dict(scale=1.16, y=-60), 2.99, "none"),
    *P(6.95, "v-a1", 1.0, d=1.26),
    *P(8.21, "v-a2", 1.12, d=1.01),
    *P(9.22, "v-a2", 1.34, d=0.58, ds=0.03),            # punch: TERPERANGKAP
    *P(9.80, "v-a3", 1.18, d=0.32),
    *P(10.12, "v-a3", 1.4, d=0.66, ds=0.03),            # punch: HAMA SUKA
    (10.78, "#v-sabun", dict(scale=1.06, x=0, y=0), 0, None),
    (10.78, "#v-sabun", dict(scale=1.16, y=-30), 1.46, "none"),
    *P(12.24, "v-a5", 1.0, d=1.51, ds=0.05),
    # product: the clip becomes a rounded card on lime paper
    (13.75, "#v-prod", dict(scale=0.46, x=0, y=-300, opacity=0, rotation=-4), 0, None),
    (13.75, "#v-prod", dict(scale=0.5, y=-300, opacity=1, rotation=0), 0.42, "back.out(1.6)"),
    (14.17, "#v-prod", dict(scale=0.53, y=-306), 0.69, "none"),
    *P(14.86, "v-c1", 1.0, d=0.44, ds=0.03),
    *P(15.30, "v-c1", 1.16, x=70, d=0.56, ds=0.03),     # punch: SULFUR
    *P(15.86, "v-c1", 1.3, x=120, d=0.97, ds=0.03),     # punch: 3 DALAM 1
    *P(16.83, "v-c3", 1.0, d=1.20, ds=0.03),            # tiles: keep it wide
    *P(18.03, "v-c4", 1.08, x=40, d=0.71, ds=0.02),
    *P(18.74, "v-c5", 1.0, d=1.18, ds=0.03),
    (19.92, "#v-pam", dict(scale=1.08, x=0, y=0), 0, None),
    (19.92, "#v-pam", dict(scale=1.18, y=40), 0.72, "none"),
    (20.64, "#v-buih", dict(scale=1.12, x=0, y=0), 0, None),
    (20.64, "#v-buih", dict(scale=1.2, y=-20), 0.77, "none"),
    (21.41, "#v-bilas", dict(scale=1.1, x=0, y=0), 0, None),
    (21.41, "#v-bilas", dict(scale=1.18, y=20), 0.62, "none"),
    *P(22.03, "v-c9", 1.16, d=0.59),
    *P(22.62, "v-c9", 1.38, d=0.37, ds=0.02),           # punch: SEGAR
    (22.99, "#v-mandi", dict(scale=1.06, x=0, y=0), 0, None),
    (22.99, "#v-mandi", dict(scale=1.16, y=-30), 1.13, "none"),
    *P(24.12, "v-b1", 1.1, x=50, d=1.01),               # SABUN BIASA
    *P(25.13, "v-b2", 1.3, x=60, d=0.89, ds=0.03),      # KULIT SENSITIF
    *P(26.02, "v-b3", 1.1, x=30, d=1.06),
    *P(27.08, "v-b4", 1.32, x=60, d=1.00, ds=0.03),     # KENA MATA
    *P(28.08, "v-b5", 1.48, x=0, d=0.57, ds=0.03),      # NAK CUBA?
    *P(28.65, "v-b6", 1.0, d=DUR - 28.65, ds=0.06),     # CTA: wide, he points down at the card
]

# ---------------------------------------------------------------- sound
SFX = [
    ("sx-hama", "pop.mp3", 2.12, 0.3),
    ("sx-bw1", "sfx_impact.wav", 3.96, 0.55),
    ("sx-s0", "pop.mp3", 4.06, 0.3),
    ("sx-s1", "pop.mp3", 4.72, 0.32),
    ("sx-s2", "pop.mp3", 5.50, 0.32),
    ("sx-s3", "pop.mp3", 6.14, 0.32),
    ("sx-rise1", "sfx_riser.wav", 6.45, 0.4),
    ("sx-leak1", "whoosh-short.mp3", 6.82, 0.35),
    ("sx-c1", "pop.mp3", 7.04, 0.3),
    ("sx-c2", "pop.mp3", 7.70, 0.3),
    ("sx-c3", "pop.mp3", 8.36, 0.3),
    ("sx-trap", "sfx_impact.wav", 9.22, 0.25),
    ("sx-bw2", "sfx_impact.wav", 10.78, 0.5),
    ("sx-x", "click.mp3", 11.72, 0.3),
    ("sx-rise2", "sfx_riser.wav", 11.74, 0.4),
    ("sx-leak2", "whoosh-short.mp3", 12.12, 0.32),
    ("sx-prod", "whoosh-short.mp3", 13.69, 0.35),
    ("sx-shine", "sparkle.mp3", 14.0, 0.22),
    ("sx-3in1", "pop.mp3", 15.88, 0.35),
    ("sx-f0", "click-soft.mp3", 16.88, 0.4),
    ("sx-f1", "pop.mp3", 17.22, 0.32),
    ("sx-f2", "pop.mp3", 18.08, 0.32),
    ("sx-f3", "pop.mp3", 18.86, 0.32),
    ("sx-st1", "whoosh-short.mp3", 19.88, 0.22),
    ("sx-b1", "pop.mp3", 19.99, 0.33),
    ("sx-b2", "pop.mp3", 20.70, 0.33),
    ("sx-b3", "pop.mp3", 21.50, 0.33),
    ("sx-cta", "whoosh-short.mp3", 28.62, 0.25),
    ("sx-tap", "click.mp3", 29.02, 0.35),
    ("sx-tap2", "click.mp3", 30.70, 0.25),
]
MUSIC_VOL = 0.3

# ---------------------------------------------------------------- captions
# Word clock (timeline seconds): faster-whisper on assets/audio/voice.wav, cross-checked with large-v3-turbo on the
# takes. Segment-first words moved to the speech onset in the envelope. Fixes: "clear lab" -> ClearLab, "pem" -> Pam,
# "tu" -> Itu, "satu" shown as 1 ("3 DALAM 1", as on the pack). KORANG TAHU TAK is all on screen from frame 0 (thumbnail).
WORDS = """Korang 0.00 tahu 0.00 tak? 0.00 Kat 0.86 kulit 1.02 kita 1.30 ni 1.58 ada 1.88 hama 2.12 halus 2.44
yang 2.80 mata 2.94 kasar 3.20 tak 3.50 nampak? 3.60 Badan 4.06 selalu 4.46 gatal, 4.72 berminyak, 5.50 naik 6.14
bintik 6.32 kecil? 6.56 Peluh, 7.04 minyak, 7.70 sel 8.36 kulit 8.54 mati 8.86 terperangkap. 9.20
Itu 9.84 yang 9.98 hama 10.12 suka. 10.36 Sabun 10.86 biasa 11.16 kadang 11.46 tak 11.72 cukup. 11.88
Sebab 12.36 tu 12.68 ramai 12.82 dah 13.16 tukar 13.28 ke 13.62 ClearLab 13.82 Sulfur 14.18 ni. 14.58
Sabun 14.98 sulfur, 15.30 3 15.88 dalam 16.18 1. 16.40 Bantu 16.87 bersihkan 17.22 hama, 17.64 kawal 18.08
minyak, 18.40 kurangkan 18.86 rasa 19.30 gatal. 19.50 Pam 19.99 sikit, 20.16 buih 20.70 lembut, 20.98 bilas. 21.50
Kulit 22.11 rasa 22.40 segar. 22.62 Guna 23.08 masa 23.52 mandi 23.74 macam 24.16 sabun 24.44 biasa. 24.78
Kulit 25.18 sensitif, 25.50 cuba 26.10 sikit 26.48 dulu, 26.68 elak 27.14 kena 27.40 mata. 27.62 Nak 28.09
cuba? 28.28 Tekan 28.68 beg 29.02 kuning 29.20 kat 29.48 bawah 29.60 ni. 29.90""".split()
WORDS = [(WORDS[i], float(WORDS[i + 1])) for i in range(0, len(WORDS), 2)]

CHEST, TOP = 1140, 330
# optional 6th field: "l" / "r" puts the group in a side column (x, width) clear of the bottle he holds
SIDE = {"c": (0, 1080), "l": (40, 540), "r": (420, 580)}
# (T start, T end, lines, top px, theme)
# lines: (kind, n words)  s = small white line, K = big lime key, R = big red key.
# theme "none" = the words are carried by a graphic in gfx.template.html (still consumed here, in order).
CAPS = [
    (0.00, 0.73, [("s", 1), ("K", 2)], CHEST, "dark"),           # korang / TAHU TAK?
    (0.77, 2.78, [("s", 5), ("K", 2)], CHEST, "dark"),           # kat kulit kita ni ada / HAMA HALUS
    (2.80, 3.94, [("s", 3), ("R", 2)], CHEST, "dark"),           # yang mata kasar / TAK NAMPAK
    (3.98, 6.93, [("s", 7)], 0, "none"),                         # badan selalu ... -> symptom cards (B&W)
    (6.97, 9.18, [("s", 5)], 0, "none"),                         # peluh, minyak, sel kulit mati -> cause cards
    (9.20, 9.78, [("R", 1)], CHEST, "dark"),                     # TERPERANGKAP
    (9.82, 10.76, [("s", 2), ("K", 2)], CHEST, "dark"),          # itu yang / HAMA SUKA
    (10.82, 12.22, [("s", 3), ("R", 2)], TOP, "dark"),           # sabun biasa kadang / TAK CUKUP (B&W + X)
    (12.28, 13.73, [("s", 3), ("K", 2), ("s", 1)], CHEST, "dark", "l"),  # sebab tu ramai / DAH TUKAR / ke
    (13.77, 14.84, [("K", 2), ("s", 1)], 1190, "light"),         # CLEARLAB SULFUR / ni
    (14.90, 15.84, [("s", 1), ("K", 1)], CHEST, "dark", "l"),         # sabun / SULFUR
    (15.86, 16.81, [("K", 2), ("K", 1)], CHEST, "dark", "l"),    # 3 DALAM / 1
    (16.85, 19.90, [("s", 8)], 0, "none"),                       # bantu ... -> 1 2 3 tiles
    (19.94, 22.01, [("s", 5)], 0, "none"),                       # pam sikit / buih lembut / bilas -> step badges
    (22.05, 22.97, [("s", 2), ("K", 1)], CHEST, "dark", "r"),         # kulit rasa / SEGAR
    (23.03, 24.10, [("s", 2), ("K", 1)], TOP, "dark"),           # guna masa / MANDI (shower B-roll)
    (24.12, 25.11, [("s", 1), ("K", 1), ("K", 1)], CHEST, "dark", "r"),  # macam / SABUN / BIASA
    (25.15, 26.00, [("s", 1), ("K", 1)], CHEST, "dark", "r"),    # kulit / SENSITIF
    (26.04, 27.06, [("s", 2), ("K", 1)], CHEST, "dark", "r"),    # cuba sikit / DULU
    (27.10, 28.06, [("s", 1), ("R", 1), ("R", 1)], CHEST, "dark", "r"),  # elak / KENA / MATA
    (28.09, 28.63, [("K", 1), ("K", 1)], CHEST, "dark", "r"),    # NAK / CUBA?
    (28.67, DUR, [("s", 6)], 0, "none"),                         # CTA card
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
    <!-- ClearLab Sulfur Mite Removal - TikTok affiliate edit, PUNCH style. Generated by tools/build.py (edit the plan there). -->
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

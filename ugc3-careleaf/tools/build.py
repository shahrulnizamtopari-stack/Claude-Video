"""UGC style 3: Careleaf Beetroot Gummies, full 35 s edit (same takes + voice as careleaf-gummies/).

Writes index.html (footage, moves, blur veil, audio) + compositions/film.html (all graphics and type).
Edit the data blocks and re-run:  python3 tools/build.py && npx hyperframes check

Look (copied by eye/ear from a reference teaser, style only):
  dark grade + top spotlight cone on the talking head, frosted glass "badge" card framing him,
  three-tier type (small sans / yellow script / giant gradient word with a yellow mark), lemon-yellow accents
  (spinning plus signs, loading squares, hand-drawn circle, glowing streak), a full black re-hook card,
  blur-to-sharp transitions, SFX only (no music).
"""
import json

DUR = 36.6               # 35.1 s of takes + a 1.5 s freeze to hold the CTA
VOICE = 34.4
Y = "#F8F83C"            # lemon yellow
BLACK = (8.41, 11.02)    # full black re-hook card (covers "tangan kaki pula selalu sejuk, kebas")
MORPH = 14.36            # glass card shrinks into the tick icon (product turn)
BLACK2 = (21.97, 23.95)  # second black card: the ingredients (L-Citrulline, Hawthorn)
CTA = 33.40              # glass card returns with the yellow bag

_ADJ = {"contrast": 0.2, "highlights": -0.22, "shadows": -0.14, "blacks": -0.18, "vibrance": -0.3, "saturation": -0.22}
GRADES = {
    "std": {"adjust": _ADJ, "details": {"vignette": 0.55}},
    "bw": {"adjust": {**_ADJ, "saturation": -1.0, "contrast": 0.32, "vibrance": 0}, "details": {"vignette": 0.6}},
    "warm": {"adjust": {**_ADJ, "saturation": -0.1, "vibrance": -0.1}, "details": {"vignette": 0.5}},
    # B-roll pulled into the same dark world as the talking head
    "broll": {"adjust": {"contrast": 0.24, "highlights": -0.4, "shadows": -0.22, "blacks": -0.26, "vibrance": -0.35,
                         "saturation": -0.32, "temperature": -0.06}, "details": {"vignette": 0.72}},
}
# (id, footage, start, end, media-start, grade)
SHOTS = [
    ("v-a1", "th1_penat", 0.00, 2.25, 0.04, "std"),
    ("v-bola", "br_bola", 2.25, 5.14, 0.50, "broll"),
    ("v-yawn", "br_menguap", 5.14, 6.12, 0.20, "broll"),
    ("v-a5", "th1_penat", 6.12, BLACK[0], 7.36, "bw"),
    ("v-b2", "th2_kotak", BLACK[1], 14.36, 3.15, "std"),
    ("v-b3", "th2_kotak", 14.36, 15.80, 6.68, "std"),
    ("v-prod", "br_produk", 15.80, 17.39, 0.20, "warm"),
    ("v-c1", "th3_terang", 17.39, 18.61, 0.00, "std"),
    ("v-c2", "th3_terang", 18.61, 20.58, 1.35, "std"),
    ("v-blend", "br_blender", 20.58, BLACK2[0], 1.60, "bw"),
    ("v-c4", "th3_terang", BLACK2[1], 26.50, 7.07, "std"),
    ("v-d1", "th4_cta", 26.50, 27.33, 0.25, "std"),
    ("v-d2", "th4_cta", 27.33, 28.65, 1.10, "std"),
    ("v-d3", "th4_cta", 28.65, 29.26, 2.54, "std"),
    ("v-d4", "th4_cta", 29.26, 30.71, 3.63, "std"),
    ("v-d5", "th4_cta", 30.71, 33.47, 5.34, "std"),
    ("v-d6", "th4_cta", 33.47, 35.10, 8.29, "std"),
    ("v-d7", "th4_hold", 35.10, DUR, 0.0, "std"),
]
# (t, selector, props, duration, ease)  duration 0 = hard set
MOVES = [
    (0.00, "#v-a1", dict(scale=1.0, x=0, y=0), 0, None),
    (0.00, "#v-a1", dict(scale=1.05), 1.6, "none"),
    (1.60, "#v-a1", dict(scale=1.14, y=40), 0, None),                  # punch on the giant word
    (1.60, "#v-a1", dict(scale=1.17, y=44), 0.65, "none"),
    (2.25, "#v-bola", dict(scale=1.06, x=0, y=0), 0, None),
    (2.25, "#v-bola", dict(scale=1.14, y=-40), 2.11, "none"),
    (4.36, "#v-bola", dict(scale=1.36, x=40, y=-60), 0, None),
    (4.36, "#v-bola", dict(scale=1.42, x=44, y=-70), 0.78, "none"),
    (5.14, "#v-yawn", dict(scale=1.12, x=0, y=60), 0, None),
    (5.14, "#v-yawn", dict(scale=1.2, y=80), 0.98, "none"),
    (6.12, "#v-a5", dict(scale=1.1, x=0, y=40), 0, None),
    (6.12, "#v-a5", dict(scale=1.14, y=46), 1.78, "none"),
    (7.90, "#v-a5", dict(scale=1.3, y=90), 0, None),                   # punch: malas
    (7.90, "#v-a5", dict(scale=1.33, y=96), 0.51, "none"),
    (BLACK[1], "#v-b2", dict(scale=1.04, x=0, y=0), 0, None),
    (BLACK[1], "#v-b2", dict(scale=1.08, y=10), 13.94 - BLACK[1], "none"),
    (13.94, "#v-b2", dict(scale=1.22, y=40), 0, None),                 # punch: lancar
    (13.94, "#v-b2", dict(scale=1.24, y=44), 0.42, "none"),
    (14.36, "#v-b3", dict(scale=1.0, x=0, y=0), 0, None),
    (14.36, "#v-b3", dict(scale=1.06, y=20), 1.44, "none"),
    (15.80, "#v-prod", dict(scale=1.22, x=0, y=180), 0, None),
    (15.80, "#v-prod", dict(scale=1.27, y=200), 1.59, "none"),
    (17.39, "#v-c1", dict(scale=1.06, x=0, y=60), 0, None),
    (17.39, "#v-c1", dict(scale=1.09, y=66), 1.22, "none"),
    (18.61, "#v-c2", dict(scale=1.14, x=30, y=110), 0, None),
    (18.61, "#v-c2", dict(scale=1.16, x=32, y=116), 0.97, "none"),
    (19.58, "#v-c2", dict(scale=1.28, x=40, y=170), 0, None),          # punch: 5 biji
    (19.58, "#v-c2", dict(scale=1.31, x=42, y=176), 1.0, "none"),
    (20.58, "#v-blend", dict(scale=1.08, x=0, y=0), 0, None),
    (20.58, "#v-blend", dict(scale=1.2, y=-40), BLACK2[0] - 20.58, "none"),
    (BLACK2[1], "#v-c4", dict(scale=1.06, x=0, y=60), 0, None),
    (BLACK2[1], "#v-c4", dict(scale=1.09, y=66), 25.98 - BLACK2[1], "none"),
    (25.98, "#v-c4", dict(scale=1.24, x=30, y=150), 0, None),          # punch: stamina
    (25.98, "#v-c4", dict(scale=1.27, x=32, y=156), 0.52, "none"),
    (26.50, "#v-d1", dict(scale=1.1, x=0, y=90), 0, None),
    (27.33, "#v-d2", dict(scale=1.16, x=20, y=120), 0, None),
    (28.65, "#v-d3", dict(scale=1.24, x=40, y=170), 0, None),
    (29.26, "#v-d4", dict(scale=1.1, x=0, y=90), 0, None),
    (29.26, "#v-d4", dict(scale=1.14, y=100), 1.45, "none"),
    (30.71, "#v-d5", dict(scale=1.12, x=20, y=100), 0, None),
    (30.71, "#v-d5", dict(scale=1.15, x=22, y=106), 2.33, "none"),
    (33.04, "#v-d5", dict(scale=1.3, x=50, y=200), 0, None),           # punch: jimat
    (33.04, "#v-d5", dict(scale=1.32, x=52, y=206), 0.43, "none"),
    (33.47, "#v-d6", dict(scale=1.08, x=0, y=70), 0, None),
    (33.47, "#v-d6", dict(scale=1.13, y=80), 35.10 - 33.47, "none"),
    (35.10, "#v-d7", dict(scale=1.13, x=0, y=80), 0, None),
    (35.10, "#v-d7", dict(scale=1.16, y=86), DUR - 35.10, "none"),
]
# blur-to-sharp moments on the footage (a backdrop-blur veil): (t, peak blur px, in-duration, out-duration)
BLURS = [(0.0, 0, 0, 0.01),   # frame 0 is sharp (TikTok thumbnail); first entry only sets the baseline
         (2.25, 14, 0, 0.3), (6.12, 14, 0, 0.3), (BLACK[1], 22, 0, 0.4), (15.80, 16, 0, 0.35),
         (17.39, 14, 0, 0.3), (20.58, 12, 0, 0.25), (BLACK2[1], 22, 0, 0.4), (26.50, 14, 0, 0.3)]
BLUR_OUTS = [BLACK[0], BLACK2[0]]   # footage blurs away into each black card

# Caption groups. top = y of the small line. small/trail: [(word, t)], script: (text, t), giant: (text, mark, t).
GROUPS = [
    dict(id="g1", t0=0.0, out=2.14, top=300, small=[("Abang,", 0.0), ("akak,", .58)],
         script=[("umur", .98, "c"), ("baru", 1.36, "s")], giant=("30-an", ",", 1.60)),
    dict(id="g2", t0=2.25, out=5.02, top=790, small=[("tapi", 2.26), ("main", 2.56), ("bola", 2.78)],
         script=[("dengan", 3.06, "c"), ("anak,", 3.30, "s")], giant=("5 minit", "", 3.52),
         swap=dict(script=[("je,", 4.10, "s"), ("dah", 4.36, "c")], giant=("semput", ".", 4.36))),
    dict(id="g3", t0=5.14, out=6.0, top=1000, small=[("Petang", 5.24)], script=None, giant=("sikit", ",", 5.68)),
    dict(id="g4", t0=6.12, out=8.16, top=300, small=[("badan", 6.16), ("dah", 6.52), ("lembik,", 6.64)],
         script=[("nak", 7.18, "s"), ("bangun", 7.34, "c"), ("pun", 7.76, "s")], giant=("malas", ".", 7.90), streak=True),
    dict(id="g5", t0=BLACK[1], out=12.0, top=300, small=[("Ramai", 11.08), ("tak", 11.44)], script=None,
         giant=("sedar", ",", 11.60)),
    dict(id="g6", t0=12.06, out=14.26, top=300, small=[("ni", 12.10), ("mungkin", 12.36), ("sebab", 12.70)],
         script=[("aliran", 13.04, "c"), ("darah", 13.38, "s")], giant=("kurang", "", 13.66), swap=dict(giant=("lancar", ".", 13.94))),
    dict(id="g7", t0=14.40, top=300, small=[("Sebab", 14.44), ("tu", 14.78), ("ramai", 14.90), ("amalkan", 15.18)],
         script=[("Careleaf", 15.82, "c")], giant=("Beetroot", "", 16.40), trail=[("Gummies", 16.78), ("ni.", 17.18)], circle=16.6,
         out=17.26),
    dict(id="g8", t0=17.42, out=20.46, top=300, small=[("Dua", 17.52), ("biji", 17.78), ("gummy", 18.04), ("ni", 18.38)],
         script=[("sama", 18.76, "s"), ("macam", 19.08, "c"), ("makan", 19.34, "s")], giant=("5 biji", "", 19.58),
         swap=dict(giant=("beetroot", ".", 20.20))),
    dict(id="g9", t0=20.60, out=BLACK2[0] - 0.22, top=300, small=[("Tak", 20.64), ("payah", 20.88)], script=None,
         giant=("blend", "", 21.12), trail=[("juice", 21.40), ("lagi.", 21.62)], strike=21.5),
    dict(id="g10", t0=BLACK2[1], out=26.40, top=300, small=[("bantu", 24.14), ("sokong", 24.58)],
         script=[("aliran", 24.92, "c"), ("darah", 25.30, "s"), ("dan", 25.74, "s")], giant=("stamina", ".", 25.98)),
    dict(id="g11", t0=26.52, out=27.86, top=290, small=[("Rasa", 26.54)], script=[("peach,", 26.92, "c")],
         giant=("sedap", ",", 27.62)),
    dict(id="g12", t0=27.92, out=29.14, top=300, small=[], script=None, giant=None,
         chips=[("Zero sugar", 27.96), ("Halal", 28.86)]),
    dict(id="g13", t0=29.24, out=30.62, top=290, small=[("Kunyah", 29.26)],
         script=[("dua", 29.66, "c"), ("biji", 29.88, "s"), ("je", 30.22, "s")], giant=("sehari", ".", 30.34)),
    dict(id="g14", t0=30.74, out=33.30, top=290, small=[("Tengah", 30.76), ("promo", 31.12), ("sekarang,", 31.40)],
         script=[("ambil", 31.96, "s"), ("3", 32.28, "c"), ("kotak", 32.50, "s"), ("lagi", 32.84, "s")], giant=("jimat", ".", 33.04), tiles=32.28),
    dict(id="g15", t0=CTA, out=None, top=330, small=[("Tekan", 33.44)], script=[("beg", 33.78, "c")],
         giant=("kuning", ".", 33.96), glow=True),
]
BK_SMALL = [[("Tangan", 8.62), ("kaki", 9.04), ("pula", 9.38)], [("selalu", 9.56), ("sejuk,", 9.88)]]
BK_GIANT = ("kebas", ".", 10.60)
# glass card + spotlight + sparkles live on the talking-head shots only
TH_WINDOWS = [(0.0, 2.25), (6.12, BLACK[0]), (BLACK[1], 15.80), (17.39, 20.58), (BLACK2[1], 26.50), (26.50, DUR)]
CARD_WINDOWS = [(0.0, 2.25), (BLACK[1], MORPH + 0.5), (CTA, DUR)]
BK2_CHIPS = [("L-Citrulline", 22.34), ("Hawthorn", 23.46)]
STAMINA = [24.14, 24.58, 24.92, 25.30, 25.74]   # stamina meter squares fill on these words

# (id, file, start, volume)
SFX = [
    ("sx-tone", "tone.wav", 0.0, 0.05),
    ("sx-in", "whoosh.wav", 0.0, 0.35),
    *[(f"sx-t{i}", "tick.wav", 0.20 + 0.08 * i, 0.22) for i in range(5)],
    ("sx-i1", "impact.wav", 1.60, 0.42),
    ("sx-w1", "whoosh.wav", 2.18, 0.25),
    ("sx-i2", "impact.wav", 3.52, 0.32),
    ("sx-r2", "riser.wav", 3.76, 0.25),
    ("sx-i2b", "impact.wav", 4.36, 0.45),
    ("sx-w3", "whoosh.wav", 5.08, 0.2),
    ("sx-i3", "impact.wav", 5.68, 0.3),
    ("sx-w4", "whoosh.wav", 6.06, 0.25),
    ("sx-i4", "impact.wav", 7.90, 0.48),
    ("sx-dun", "dun.wav", 8.0, 0.4),
    ("sx-i5", "impact.wav", 10.60, 0.5),
    ("sx-w5", "whoosh.wav", 10.80, 0.3),
    ("sx-i6", "impact.wav", 11.60, 0.3),
    ("sx-i7", "impact.wav", 13.94, 0.42),
    ("sx-r8", "riser.wav", 13.80, 0.28),
    ("sx-tk", "tick.wav", 14.62, 0.3),
    ("sx-w9", "whoosh.wav", 15.74, 0.25),
    ("sx-i9", "impact.wav", 16.40, 0.45),
    ("sx-wc", "whoosh.wav", 16.6, 0.2),
    ("sx-b", "tick.wav", 17.25, 0.2),
    ("sx-w10", "whoosh.wav", 17.33, 0.25),
    ("sx-i10", "impact.wav", 19.58, 0.35),
    ("sx-i11", "impact.wav", 20.20, 0.45),
    ("sx-i12", "impact.wav", 21.12, 0.4),
    ("sx-w12", "whoosh.wav", 21.46, 0.3),
    ("sx-dun2", "dun.wav", 21.6, 0.35),
    ("sx-tone2", "tone_short.wav", BLACK2[0], 0.04),
    ("sx-c1", "tick.wav", 22.34, 0.35),
    ("sx-c2", "tick.wav", 23.46, 0.35),
    ("sx-w13", "whoosh.wav", BLACK2[1] - 0.06, 0.3),
    *[(f"sx-st{i}", "tick.wav", t, 0.25) for i, t in enumerate(STAMINA)],
    ("sx-i14", "impact.wav", 25.98, 0.48),
    ("sx-w15", "whoosh.wav", 26.45, 0.22),
    ("sx-i15", "impact.wav", 27.62, 0.35),
    ("sx-i16", "impact.wav", 28.86, 0.38),
    ("sx-i17", "impact.wav", 30.34, 0.38),
    ("sx-r18", "riser.wav", 32.44, 0.3),
    ("sx-i18", "impact.wav", 33.04, 0.48),
    ("sx-w19", "whoosh.wav", 33.36, 0.28),
    ("sx-i19", "impact.wav", 33.96, 0.45),
    ("sx-click", "tick.wav", 34.46, 0.4),
    ("sx-bed", "bed.wav", 0.0, 0.2),
]
KEY_HITS = {1.60, 4.36, 10.60, 16.40, 25.98, 33.96}   # only these keep the big impact; other giant words get a soft tap
SFX = [(i, "tap.wav", t, min(0.5, v + 0.1)) if fn == "impact.wav" and round(t, 2) not in KEY_HITS else (i, fn, t, v)
       for i, fn, t, v in SFX]
SFX_LEN = {"tone.wav": 8.4, "tone_short.wav": 2.0, "bed.wav": 36.6, "tap.wav": 0.25, "whoosh.wav": 0.35, "tick.wav": 0.06, "impact.wav": 1.4, "riser.wav": 0.6, "dun.wav": 0.45}

# ------------------------------------------------------------------ helpers
tw = []    # film timeline
rtw = []   # root timeline


def f(v):
    return f"{v:.3f}".rstrip("0").rstrip(".")


def _props(d):
    return ", ".join(f"{k}: {json.dumps(v) if isinstance(v, (str, bool)) else f(v)}" for k, v in d.items())


def to(sel, props, t, dur, ease="power3.out", frm=None, out=None):
    out = tw if out is None else out
    if frm is not None:
        out.append(f'tl.fromTo("{sel}", {{{_props(frm)}}}, {{{_props(props)}, duration: {f(dur)}, ease: "{ease}"}}, {f(t)});')
    else:
        out.append(f'tl.to("{sel}", {{{_props(props)}, duration: {f(dur)}, ease: "{ease}"}}, {f(t)});')


def giant_size(text):
    return min(250, int(800 / (0.56 * max(1, len(text)))))


def small_words(prefix, words):
    out = []
    for i, (w, t) in enumerate(words):
        wid = f"{prefix}w{i}"
        letters = "".join(f'<span class="l">{c}</span>' for c in w)
        if t <= 0.01:     # on screen from frame 0 (thumbnail), no reveal
            out.append(f'<span id="{wid}" class="w" style="opacity:1">{letters}</span>')
            continue
        out.append(f'<span id="{wid}" class="w">{letters}</span>')
        to(f"#{wid}", {"opacity": 1, "filter": "blur(0px)"}, max(0, t - 0.04), 0.22, frm={"opacity": 0, "filter": "blur(10px)"})
        for j in range(len(w)):  # letters assemble from scattered x offsets (deterministic)
            off = ((j * 37 + i * 11) % 11 - 5) * 7
            to(f"#{wid} .l:nth-child({j + 1})", {"x": 0}, max(0, t - 0.04), 0.3, frm={"x": off})
    return " ".join(out)


def script_el(sid, tokens):
    """Middle line: yellow script words (c) mixed with small sans words (s), each revealed at its spoken time."""
    spans = []
    for i, (text, t, kind) in enumerate(tokens):
        tid = f"{sid}k{i}"
        if kind == "c":   # script: written on left to right
            to(f"#{tid}", {"clipPath": "inset(-30% -10% -40% 0%)", "opacity": 1}, t - 0.05, 0.4, "power2.out",
               frm={"clipPath": "inset(-30% 100% -40% 0%)", "opacity": 1})
            spans.append(f'<span id="{tid}" class="scp">{text}</span>')
        else:
            to(f"#{tid}", {"opacity": 1, "filter": "blur(0px)", "x": 0}, t - 0.04, 0.24, frm={"opacity": 0, "filter": "blur(10px)", "x": -14})
            spans.append(f'<span id="{tid}" class="scs">{text}</span>')
    return f'<div id="{sid}" class="sc">{" ".join(spans)}</div>'


def giant_el(gid, text, mark, t, drift=1.6):
    size = giant_size(text + mark)
    to(f"#{gid}", {"opacity": 1, "scale": 1, "filter": "blur(0px)"}, t - 0.06, 0.26, "power4.out",
       frm={"opacity": 0, "scale": 1.28, "filter": "blur(16px)"})
    to(f"#{gid}", {"scale": 1.035}, t + 0.2, drift, "none")
    m = f'<span class="mk">{mark}</span>' if mark else ""
    return f'<div id="{gid}" class="gi" style="font-size:{size}px"><span class="gt">{text}</span>{m}</div>'


# ------------------------------------------------------------------ captions
groups_html = []
for g in GROUPS:
    gid, top = g["id"], g["top"]
    end = g["out"] + 0.2 if g["out"] else DUR
    sw = g.get("swap")
    parts = [f'<div class="sm" style="top:{top}px">{small_words(gid + "s", g["small"])}</div>']
    gtop = top + (205 if g["script"] else 100)
    if g["script"]:
        parts.append(f'<div class="scw" style="top:{top + 50}px">{script_el(gid + "-sc", g["script"])}')
        if sw and sw.get("script"):
            to(f"#{gid}-sc", {"opacity": 0, "filter": "blur(8px)"}, sw["script"][0][1] - 0.08, 0.12, "power1.in")
            parts.append(script_el(gid + "-sc2", sw["script"]))
        parts.append("</div>")
    if g.get("chips"):    # glass pills in place of a giant word
        cps = "".join(f'<div id="{gid}-cp{i}" class="chip gchip" style="top:{top + i * 170}px"><i></i>{n}</div>' for i, (n, _) in enumerate(g["chips"]))
        parts.append(cps)
        for i, (_, t) in enumerate(g["chips"]):
            to(f"#{gid}-cp{i}", {"opacity": 1, "y": 0, "scale": 1, "xPercent": -50, "filter": "blur(0px)"}, t - 0.06, 0.32, "back.out(1.7)",
               frm={"opacity": 0, "y": 40, "scale": 0.85, "xPercent": -50, "filter": "blur(10px)"})
    if g.get("tiles"):    # three small glass tiles for "3 kotak"
        tl3 = "".join(f'<div id="{gid}-tl{i}" class="tile"><span>{i + 1}</span></div>' for i in range(3))
        parts.append(f'<div class="tiles">{tl3}</div>')
        for i in range(3):
            to(f"#{gid}-tl{i}", {"opacity": 1, "y": 0, "scale": 1}, g["tiles"] + 0.09 * i, 0.3, "back.out(2)", frm={"opacity": 0, "y": 30, "scale": 0.6})
    if g["giant"]:
        drift = 0.4 if sw else min(1.6, (g["out"] or DUR) - g["giant"][2] - 0.25)
        parts.append(f'<div class="giw" style="top:{gtop}px">{giant_el(gid + "-gi", *g["giant"], drift=drift)}')
        if sw:
            to(f"#{gid}-gi", {"opacity": 0, "scale": 0.92, "filter": "blur(14px)"}, sw["giant"][2] - 0.1, 0.12, "power1.in")
            parts.append(giant_el(gid + "-gi2", *sw["giant"], drift=0.4))
        parts.append("</div>")
    if g.get("trail"):
        parts.append(f'<div class="tr" style="top:{gtop + 250}px">{small_words(gid + "t", g["trail"])}</div>')
    if g.get("streak"):
        parts.append(f'<div id="{gid}-stk" class="stk" style="top:{top + 90}px"></div>')
        to(f"#{gid}-stk", {"x": 1300, "opacity": 0.95}, g["out"] - 0.02, 0.24, "power2.in", frm={"x": -500, "opacity": 0})
        to(f"#{gid}", {"x": 760, "filter": "blur(12px)", "opacity": 0}, g["out"], 0.24, "power3.in")
    elif g["out"]:
        to(f"#{gid}", {"opacity": 0, "filter": "blur(14px)", "scale": 1.04}, g["out"], 0.14, "power1.in")
    if g.get("strike"):   # hand-drawn yellow strike through the giant word
        st = g["strike"]
        parts.append(f'''<svg id="{gid}-st" class="circ" style="top:{gtop + 30}px;left:170px" width="680" height="200" viewBox="0 0 680 200">
<path d="M 20 120 C 160 90, 330 70, 470 78 C 560 82, 620 92, 660 104" fill="none" stroke="{Y}" stroke-width="14" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1"/></svg>''')
        to(f"#{gid}-st path", {"strokeDashoffset": 0}, st, 0.22, "power2.out")
        to(f"#{gid}-gi .gt", {"opacity": 0.55}, st + 0.1, 0.2, "power1.out")
    if g.get("glow"):
        to(f"#{gid}-gi .gt", {"backgroundImage": "linear-gradient(90deg, #ffffff 10%, #F8F83C 80%)"}, g["giant"][2] + 0.25, 0.35, "power1.out")
    if g.get("circle"):
        c = g["circle"]
        parts.append(f'''<svg id="{gid}-ci" class="circ" style="top:{gtop - 40}px" width="950" height="370" viewBox="0 0 1080 420">
<path d="M 300 70 C 520 10, 930 40, 990 190 C 1040 320, 760 400, 520 395 C 250 392, 70 330, 85 210 C 98 110, 260 60, 420 50 C 520 44, 600 46, 660 58" fill="none" stroke="{Y}" stroke-width="9" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1"/></svg>''')
        to(f"#{gid}-ci path", {"strokeDashoffset": 0}, c, 0.42, "power2.inOut")
        to(f"#{gid}-ci", {"opacity": 0.45}, c + 0.7, 0.6, "power1.out")
    groups_html.append(f'<div id="{gid}" class="clip grp" data-start="{f(g["t0"])}" data-duration="{f(end - g["t0"])}" data-track-index="20">{"".join(parts)}</div>')

# black re-hook card
bk_lines = "".join(f'<div class="sm">{small_words(f"bk{i}", ws)}</div>' for i, ws in enumerate(BK_SMALL))
bk_html = f'''<div id="bk" class="clip" data-start="{f(BLACK[0])}" data-duration="{f(BLACK[1] - BLACK[0])}" data-track-index="30">
  <div id="bk-grid"></div>
  <svg id="bk-arcs" width="760" height="760" viewBox="0 0 760 760">
    <circle cx="380" cy="380" r="350" fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round" pathLength="100" stroke-dasharray="14 36"/>
  </svg>
  <div id="bk-txt">{bk_lines}<div class="giw">{giant_el("bk-gi", *BK_GIANT)}</div></div>
</div>'''
to("#bk-grid", {"opacity": 1}, BLACK[0], 0.3, frm={"opacity": 0})
to("#bk-arcs", {"rotation": 210, "opacity": 1, "scale": 1}, BLACK[0], BLACK[1] - BLACK[0], "power1.inOut", frm={"rotation": 0, "opacity": 0, "scale": 0.8})
to("#bk-txt", {"scale": 1.06}, BLACK[0], BLACK[1] - BLACK[0], "none", frm={"scale": 1})
to("#bk", {"opacity": 0}, BLACK[1] - 0.12, 0.12, "power1.in")

# second black card: ingredients as glass chips
chips = "".join(f'<div id="chip{i}" class="chip"><i></i>{n}</div>' for i, (n, _) in enumerate(BK2_CHIPS))
bk2_html = f'''<div id="bk2" class="clip" data-start="{f(BLACK2[0])}" data-duration="{f(BLACK2[1] - BLACK2[0])}" data-track-index="31">
  <div id="bk2-grid" class="grid"></div>
  <svg id="bk2-arcs" class="arcs" width="760" height="760" viewBox="0 0 760 760">
    <circle cx="380" cy="380" r="350" fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round" pathLength="100" stroke-dasharray="14 36"/>
  </svg>
  <div id="bk2-txt"><div class="sm">{small_words("bk2a", [("Ada", 22.06)])}</div>
    <div id="chips">{chips}</div>
    <div class="sc2">{script_el("bk2-sc", [("dengan", 23.18, "c")])}</div></div>
</div>'''
to("#bk2-grid", {"opacity": 1}, BLACK2[0], 0.3, frm={"opacity": 0})
to("#bk2-arcs", {"rotation": -210, "opacity": 1, "scale": 1}, BLACK2[0], BLACK2[1] - BLACK2[0], "power1.inOut", frm={"rotation": 0, "opacity": 0, "scale": 0.8})
for i, (_, t) in enumerate(BK2_CHIPS):
    to(f"#chip{i}", {"opacity": 1, "y": 0, "scale": 1, "xPercent": -50, "filter": "blur(0px)"}, t - 0.06, 0.3, "back.out(1.7)",
       frm={"opacity": 0, "y": 40, "scale": 0.85, "xPercent": -50, "filter": "blur(10px)"})
to("#bk2-txt", {"scale": 1.06}, BLACK2[0], BLACK2[1] - BLACK2[0], "none", frm={"scale": 1})
to("#bk2", {"opacity": 0}, BLACK2[1] - 0.12, 0.12, "power1.in")

# stamina meter (re-uses the loading squares)
for i, t in enumerate(STAMINA):
    to(f"#bar2 .q:nth-child({i + 1})", {"backgroundColor": Y}, t - 0.03, 0.08, "none", frm={"backgroundColor": "rgba(248,248,60,0.18)"})
to("#bar2", {"opacity": 1, "y": 0}, 24.08, 0.25, frm={"opacity": 0, "y": 30})
to("#bar2", {"opacity": 0, "filter": "blur(8px)"}, 26.38, 0.12, "power1.in")

# ------------------------------------------------------------------ card, spotlight, decorations
light_html = ""
for i, (a, b) in enumerate(TH_WINDOWS):
    light_html += (f'<div id="lt{i}" class="clip lt" data-start="{f(a)}" data-duration="{f(b - a)}" data-track-index="3" data-layout-ignore>'
                   f'<div class="cone"></div><div class="lamp"></div></div>')
card_html = ""
for i, (a, b) in enumerate(CARD_WINDOWS):
    card_html += (f'<div id="cardc{i}" class="clip" data-start="{f(a)}" data-duration="{f(b - a)}" data-track-index="4" data-layout-ignore>'
                  f'<div id="card{i}" class="card"><div class="notch"></div></div></div>')
    if i:  # the opening card is already there on frame 0
        to(f"#card{i}", {"opacity": 1, "y": 0, "filter": "blur(0px)"}, a + 0.05, 0.45, "power3.out", frm={"opacity": 0, "y": -80, "filter": "blur(12px)"})
to("#card0", {"opacity": 0, "filter": "blur(10px)"}, 2.1, 0.15, "power1.in")
to("#card1", {"scale": 0.27, "y": -760, "opacity": 0}, MORPH - 0.05, 0.42, "power3.inOut")
to("#icon2", {"opacity": 1, "scale": 1, "y": 0}, 33.78, 0.32, "back.out(1.8)", frm={"opacity": 0, "scale": 0.5, "y": 40})
to("#bag", {"scale": 1}, 34.46, 0.08, "power1.out", frm={"scale": 0.86})
to("#cur2", {"x": -200, "y": -220, "opacity": 1}, 33.9, 0.5, "power2.inOut", frm={"x": 0, "y": 0, "opacity": 0})
to("#cur2", {"scale": 0.85}, 34.4, 0.06, "power1.out")
to("#cur2", {"scale": 1}, 34.46, 0.1, "power1.out")
to("#cur2-ring", {"scale": 2.4, "opacity": 0}, 34.42, 0.4, "power2.out", frm={"scale": 0.3, "opacity": 1})
to("#icon", {"opacity": 1, "scale": 1, "y": 0}, MORPH + 0.18, 0.3, "back.out(1.6)", frm={"opacity": 0, "scale": 0.6, "y": 40})
to("#icon-tick", {"scale": 1, "opacity": 1}, MORPH + 0.26, 0.22, "back.out(2.5)", frm={"scale": 0, "opacity": 0})

for i in range(5):  # loading bar
    to(f"#bar .q:nth-child({i + 1})", {"backgroundColor": Y, "opacity": 1}, 0.2 + 0.08 * i, 0.06, "none",
       frm={"backgroundColor": "rgba(248,248,60,0.18)", "opacity": 1})
to("#bar", {"opacity": 0, "y": 40, "filter": "blur(8px)"}, 0.86, 0.14, "power1.in")

SP = [("sp1", 120, 420, 64), ("sp2", 880, 600, 96), ("sp3", 160, 1000, 34), ("sp4", 900, 1300, 44)]
sp_html = ""
for k, (a, b) in enumerate(TH_WINDOWS + [(2.25, 6.12)]):
    for sid, x, y, s in SP:
        el = f"{sid}w{k}"
        sp_html += (f'<div id="{el}" class="clip sp" data-start="{f(a + 0.1)}" data-duration="{f(b - a - 0.1)}" data-track-index="{12 + k}" '
                    f'style="left:{x}px;top:{y}px;width:{s}px;height:{s}px"><i></i><i></i></div>')
        to(f"#{el}", {"scale": 1, "opacity": 1}, a + 0.1, 0.3, "back.out(2)", frm={"scale": 0, "opacity": 0})
        to(f"#{el}", {"rotation": 45 * (b - a) * (1 if s % 2 else -1)}, a + 0.1, b - a - 0.1, "none")

to("#sw1", {"x": 900, "opacity": 0, "rotation": -12}, 0.12, 0.5, "power2.out", frm={"x": -200, "opacity": 1, "rotation": -12})
to("#sw2", {"x": -900, "opacity": 0, "rotation": -12}, BLACK[1] + 0.02, 0.5, "power2.out", frm={"x": 200, "opacity": 1, "rotation": -12})

to("#cur", {"x": -260, "y": 260, "opacity": 1}, 0.9, 0.6, "power2.inOut", frm={"x": 0, "y": 0, "opacity": 0})
to("#cur", {"scale": 0.85}, 1.56, 0.06, "power1.out")
to("#cur", {"scale": 1}, 1.62, 0.1, "power1.out")
to("#cur-ring", {"scale": 2.2, "opacity": 0}, 1.58, 0.35, "power2.out", frm={"scale": 0.3, "opacity": 1})
to("#cur", {"x": 80, "y": 120, "opacity": 0}, 1.9, 0.25, "power2.in")

for i in range(3):  # thought bubbles at the end
    to(f"#bub i:nth-child({i + 1})", {"opacity": 1, "scale": 1, "y": 0}, 16.95 + 0.08 * i, 0.3, "back.out(2)", frm={"opacity": 0, "scale": 0.3, "y": 20})
    to(f"#bub i:nth-child({i + 1})", {"y": -14}, 17.3 + 0.08 * i, 0.6, "sine.inOut")
    to(f"#bub2 i:nth-child({i + 1})", {"opacity": 1, "scale": 1, "y": 0}, 34.6 + 0.08 * i, 0.3, "back.out(2)", frm={"opacity": 0, "scale": 0.3, "y": 20})

# ------------------------------------------------------------------ root: footage, moves, blur veil
for t, sel, props, d, ease in MOVES:
    if d == 0:
        rtw.append(f'tl.set("{sel}", {{{_props(props)}}}, {f(t)});')
    else:
        to(sel, props, t, d, ease, out=rtw)
for i, (t, px, _, dout) in enumerate(BLURS):
    to("#veil", {"backdropFilter": "blur(0px)"}, t, dout, "power2.out", frm={"backdropFilter": f"blur({px}px)", **({} if i == 0 else {"immediateRender": False})}, out=rtw)
for t in BLUR_OUTS:
    to("#veil", {"backdropFilter": "blur(18px)"}, t - 0.26, 0.24, "power2.in",
       frm={"backdropFilter": "blur(0px)", "immediateRender": False}, out=rtw)

FONT = """
@font-face { font-family: "InterHeavy"; font-weight: 800; src: url("assets/fonts/inter-latin-800-normal.woff2") format("woff2"); }
@font-face { font-family: "InterTight"; font-weight: 400; src: url("assets/fonts/inter-tight-latin-400-normal.woff2") format("woff2"); }
@font-face { font-family: "GreatVibes"; font-weight: 400; src: url("assets/fonts/great-vibes-latin-400-normal.woff2") format("woff2"); }"""

CSS = f"""{FONT}
#root {{ position: absolute; inset: 0; overflow: hidden; color: #fff; font-family: "InterTight", sans-serif; }}
#root .clip {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }}
/* soft darkening at the top so the type reads, plus a top spotlight cone on the talking head */
#scrim {{ background: linear-gradient(180deg, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0.25) 22%, rgba(0,0,0,0) 40%, rgba(0,0,0,0) 70%, rgba(0,0,0,0.45) 100%); }}
#root .lt .cone {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; mix-blend-mode: screen;
        background: linear-gradient(180deg, rgba(255,255,255,0.20) 0%, rgba(255,255,255,0.06) 50%, rgba(255,255,255,0) 85%);
        clip-path: polygon(450px 0, 630px 0, 1000px 1700px, 80px 1700px); filter: blur(30px); }}
#root .lt .lamp {{ position: absolute; left: 420px; top: -50px; width: 240px; height: 100px; border-radius: 50%;
        background: radial-gradient(ellipse at center, #fff 0%, rgba(255,255,255,0.6) 35%, rgba(255,255,255,0) 70%); }}
/* glass badge card */
#root .card {{ position: absolute; left: 150px; top: 100px; width: 780px; height: 1500px; border-radius: 90px; transform-origin: 50% 50%;
        background: linear-gradient(170deg, rgba(255,255,255,0.10), rgba(255,255,255,0.02) 40%, rgba(255,255,255,0.05));
        border: 2px solid rgba(255,255,255,0.2);
        box-shadow: inset 0 2px 0 rgba(255,255,255,0.2), 0 40px 90px rgba(0,0,0,0.35); }}
#root .notch {{ position: absolute; left: 325px; top: 50px; width: 130px; height: 24px; border-radius: 12px; background: #fff;
         box-shadow: 0 0 22px rgba(255,255,255,0.9); }}
#icon {{ position: absolute; left: 440px; top: 60px; width: 200px; height: 170px; border-radius: 46px;
        background: linear-gradient(170deg, rgba(255,255,255,0.24), rgba(255,255,255,0.07));
        border: 2px solid rgba(255,255,255,0.32); box-shadow: inset 0 2px 0 rgba(255,255,255,0.3), 0 20px 50px rgba(0,0,0,0.5); }}
#icon-tick {{ position: absolute; right: 22px; bottom: 20px; width: 50px; height: 50px; }}
#bar {{ position: absolute; left: 0; top: 470px; width: 1080px; display: flex; justify-content: center; gap: 14px; }}
#bar .q {{ width: 74px; height: 74px; border-radius: 12px; background: rgba(248,248,60,0.18); }}
#root .sp i {{ position: absolute; left: 50%; top: 50%; width: 100%; height: 26%; margin: -13% 0 0 -50%; border-radius: 99px; background: {Y};
              box-shadow: 0 0 14px rgba(248,248,60,0.55); }}
#root .sp i + i {{ transform: rotate(90deg); }}
#sw1, #sw2 {{ position: absolute; top: 330px; left: 0; width: 300px; height: 8px; border-radius: 8px;
             background: linear-gradient(90deg, rgba(255,255,255,0), #fff 70%, rgba(255,255,255,0)); }}
#sw2 {{ top: 900px; left: 600px; }}
#cur {{ position: absolute; left: 880px; top: 180px; width: 54px; height: 54px; }}
#cur-ring {{ position: absolute; left: -20px; top: -20px; width: 50px; height: 50px; border-radius: 50%; border: 3px solid #fff; opacity: 0; }}
/* type */
#root .grp {{ text-align: center; }}
#root .grp > .sm {{ position: absolute; left: 60px; right: 130px; }}
#root .grp > .scw {{ position: absolute; left: 0; right: 70px; height: 150px; }}
#root .grp > .giw {{ position: absolute; left: 0; right: 70px; }}
#root .grp > .tr {{ position: absolute; left: 0; right: 210px; text-align: right; }}
#root .sm, #root .tr, #root .scs {{ font-weight: 400; font-size: 66px; letter-spacing: -0.05em; line-height: 1.1;
                        text-shadow: 0 2px 6px rgba(0,0,0,0.55), 0 4px 26px rgba(0,0,0,0.75); }}
#root .w {{ display: inline-block; opacity: 0; }}
#root .l {{ display: inline-block; }}
#root .sc {{ position: absolute; left: 0; right: 0; top: 0; white-space: nowrap; line-height: 1.25; font-size: 66px; font-weight: 400; letter-spacing: -0.05em; }}
#root .scp {{ display: inline-block; font-family: "GreatVibes", cursive; font-size: 132px; color: {Y}; opacity: 0; padding: 0 8px 0 4px; margin: 0 10px 0 6px;
             text-shadow: 0 0 22px rgba(248,248,60,0.3), 0 4px 16px rgba(0,0,0,0.6); letter-spacing: -0.01em; }}
#root .scs {{ display: inline-block; opacity: 0; color: #fff; }}
#root .gi {{ position: absolute; left: 0; right: 0; top: 0; font-family: "InterHeavy", sans-serif; font-weight: 800; line-height: 1; letter-spacing: -0.065em;
            white-space: nowrap; opacity: 0; filter: drop-shadow(0 8px 24px rgba(0,0,0,0.55)); }}
#root .gt {{ background: linear-gradient(180deg, #ffffff 25%, #a3a3a3 100%); -webkit-background-clip: text; background-clip: text; color: transparent;
            padding: 0 0.04em; }}
#root .mk {{ color: {Y}; }}
#root .stk {{ position: absolute; left: 0; width: 520px; height: 60px; border-radius: 40px; opacity: 0;
             background: linear-gradient(90deg, rgba(248,248,60,0), {Y} 70%, rgba(255,255,255,0.9)); filter: blur(10px); }}
#root .circ {{ position: absolute; left: 30px; overflow: visible; filter: drop-shadow(0 0 10px rgba(248,248,60,0.5)); }}
#bub {{ position: absolute; left: 680px; top: 70px; width: 300px; height: 120px; }}
#bub i {{ position: absolute; border: 4px solid rgba(255,255,255,0.85); border-radius: 50%; opacity: 0; }}
#bk {{ background: radial-gradient(ellipse 900px 1300px at 50% 50%, #0d0d0d 0%, #020202 75%); }}
#bk-grid {{ position: absolute; inset: 0; opacity: 0;
           background-image: radial-gradient(circle, rgba(255,255,255,0.22) 2px, rgba(0,0,0,0) 2.5px); background-size: 64px 64px; }}
#bk-arcs {{ position: absolute; left: 160px; top: 590px; }}
#bk-txt {{ position: absolute; left: 0; right: 70px; top: 740px; text-align: center; }}
#bk-txt .sm {{ position: relative; margin-bottom: 4px; font-size: 58px; }}
#bk-txt .giw {{ position: relative; height: 270px; }}
#bk-gi .gt {{ background: linear-gradient(90deg, #ffffff 15%, {Y} 85%); -webkit-background-clip: text; background-clip: text; }}
#bk-gi {{ filter: drop-shadow(0 0 30px rgba(248,248,60,0.45)); }}
#bk2 {{ background: radial-gradient(ellipse 900px 1300px at 50% 50%, #0d0d0d 0%, #020202 75%); }}
#bk2 .grid {{ position: absolute; inset: 0; opacity: 0;
           background-image: radial-gradient(circle, rgba(255,255,255,0.22) 2px, rgba(0,0,0,0) 2.5px); background-size: 64px 64px; }}
#bk2 .arcs {{ position: absolute; left: 160px; top: 590px; }}
#bk2-txt {{ position: absolute; left: 0; right: 70px; top: 600px; height: 700px; text-align: center; }}
#bk2-txt .sm {{ position: absolute; left: 0; right: 0; top: 0; font-size: 64px; }}
#chips {{ position: absolute; left: 0; right: 0; top: 110px; }}
#chip0, #chip1 {{ position: absolute; left: 50%; }}
#chip0 {{ top: 0; }}
#bk2-txt .sc2 {{ position: absolute; left: 0; right: 0; top: 270px; height: 160px; }}
#root .chip {{ display: inline-flex; align-items: center; gap: 22px; padding: 26px 46px; border-radius: 999px; opacity: 0;
              font-family: "InterHeavy", sans-serif; font-weight: 800; font-size: 88px; letter-spacing: -0.045em; color: #fff; white-space: nowrap;
              background: linear-gradient(170deg, rgba(255,255,255,0.16), rgba(255,255,255,0.04)); border: 2px solid rgba(255,255,255,0.28);
              box-shadow: inset 0 2px 0 rgba(255,255,255,0.25), 0 24px 60px rgba(0,0,0,0.6); }}
#root .chip i {{ width: 26px; height: 26px; border-radius: 50%; background: {Y}; box-shadow: 0 0 18px rgba(248,248,60,0.8); }}
#chip1 {{ top: 330px; }}
#icon2 {{ position: absolute; left: 560px; top: 1220px; width: 330px; height: 290px; border-radius: 52px; opacity: 0;
         background: linear-gradient(170deg, rgba(255,255,255,0.24), rgba(255,255,255,0.07)); display: flex; align-items: center; justify-content: center;
         border: 2px solid rgba(255,255,255,0.32); box-shadow: inset 0 2px 0 rgba(255,255,255,0.3), 0 20px 50px rgba(0,0,0,0.5), 0 0 60px rgba(248,248,60,0.25); }}
#bag {{ width: 180px; height: 180px; }} #bag svg {{ width: 180px; height: 180px; }}
#root .gchip {{ position: absolute; left: 540px; }}
#root .tiles {{ position: absolute; left: 0; right: 70px; top: 1540px; display: flex; justify-content: center; gap: 22px; }}
#root .tile {{ width: 130px; height: 130px; border-radius: 34px; opacity: 0; display: flex; align-items: center; justify-content: center;
              background: linear-gradient(170deg, rgba(255,255,255,0.2), rgba(255,255,255,0.05)); border: 2px solid rgba(255,255,255,0.3);
              box-shadow: inset 0 2px 0 rgba(255,255,255,0.25), 0 20px 50px rgba(0,0,0,0.55); }}
#root .tile span {{ font-family: "InterHeavy", sans-serif; font-weight: 800; font-size: 64px; color: {Y}; letter-spacing: -0.04em; }}
#cur2 {{ position: absolute; left: 940px; top: 1620px; width: 54px; height: 54px; }}
#cur2-ring {{ position: absolute; left: -20px; top: -20px; width: 50px; height: 50px; border-radius: 50%; border: 3px solid #fff; opacity: 0; }}
#bar2 {{ position: absolute; left: 0; top: 1540px; width: 1080px; display: flex; justify-content: center; gap: 14px; opacity: 0; }}
#bar2 .q {{ width: 74px; height: 74px; border-radius: 12px; background: rgba(248,248,60,0.18); }}
#bub2 {{ position: absolute; left: 840px; top: 1110px; width: 300px; height: 120px; }}
#bub2 i {{ position: absolute; border: 4px solid rgba(255,255,255,0.85); border-radius: 50%; opacity: 0; }}
"""

ARROW = '<svg viewBox="0 0 24 24" width="54" height="54"><path d="M4 2 L4 19 L8.5 14.8 L11.6 21.5 L14.4 20.2 L11.3 13.6 L17.5 13.6 Z" fill="#fff" stroke="#000" stroke-width="0.8"/></svg>'
BAG = '<svg viewBox="0 0 64 64" width="110" height="110"><rect x="10" y="20" width="44" height="36" rx="7" fill="#F8F83C"/><path d="M22 24 V18 a10 10 0 0 1 20 0 V24" fill="none" stroke="#F8F83C" stroke-width="5" stroke-linecap="round"/><circle cx="24" cy="30" r="2.6" fill="#111"/><circle cx="40" cy="30" r="2.6" fill="#111"/></svg>'
TICK = '<svg viewBox="0 0 50 50" width="50" height="50"><circle cx="25" cy="25" r="23" fill="#fff"/><path d="M14 26 L22 33 L36 18" fill="none" stroke="#111" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>'

film = f"""<template>
<style>{CSS}</style>
<div id="root" data-composition-id="film" data-width="1080" data-height="1920" data-layout-allow-overflow data-layout-allow-overlap>
  <div id="scrim" class="clip" data-start="0" data-duration="{f(DUR)}" data-track-index="1" data-layout-ignore></div>
  {light_html}
  {card_html}
  <div id="iconc" class="clip" data-start="{f(MORPH)}" data-duration="{f(17.39 - MORPH)}" data-track-index="5" data-layout-ignore>
    <div id="icon"><div id="icon-tick">{TICK}</div></div>
  </div>
  <div id="iconc2" class="clip" data-start="33.7" data-duration="{f(DUR - 33.7)}" data-track-index="5" data-layout-ignore>
    <div id="icon2"><div id="bag">{BAG}</div></div>
  </div>
  <div id="curc2" class="clip" data-start="33.86" data-duration="{f(DUR - 33.86)}" data-track-index="8" data-layout-ignore><div id="cur2"><div id="cur2-ring"></div>{ARROW}</div></div>
  <div id="bar2c" class="clip" data-start="24.05" data-duration="2.5" data-track-index="6"><div id="bar2">{'<div class="q"></div>' * 5}</div></div>
  <div id="bubc2" class="clip" data-start="34.55" data-duration="{f(DUR - 34.55)}" data-track-index="9" data-layout-ignore><div id="bub2">
    <i style="left:0;top:60px;width:46px;height:46px"></i><i style="left:70px;top:30px;width:32px;height:32px"></i><i style="left:124px;top:12px;width:18px;height:18px"></i>
  </div></div>
  <div id="barc" class="clip" data-start="0.1" data-duration="0.95" data-track-index="6"><div id="bar">{'<div class="q"></div>' * 5}</div></div>
  <div id="swc1" class="clip" data-start="0.1" data-duration="0.6" data-track-index="7" data-layout-ignore><div id="sw1"></div></div>
  <div id="swc2" class="clip" data-start="{f(BLACK[1])}" data-duration="0.6" data-track-index="7" data-layout-ignore><div id="sw2"></div></div>
  <div id="curc" class="clip" data-start="0.88" data-duration="1.3" data-track-index="8" data-layout-ignore><div id="cur"><div id="cur-ring"></div>{ARROW}</div></div>
  <div id="bubc" class="clip" data-start="16.9" data-duration="{f(17.39 - 16.9)}" data-track-index="9" data-layout-ignore><div id="bub">
    <i style="left:0;top:60px;width:46px;height:46px"></i><i style="left:70px;top:30px;width:32px;height:32px"></i><i style="left:124px;top:12px;width:18px;height:18px"></i>
  </div></div>
  {sp_html}
  {"".join(groups_html)}
  {bk_html}
  {bk2_html}
</div>
<script>
  window.__timelines = window.__timelines || {{}};
  const tl = gsap.timeline({{ paused: true }});
  {chr(10).join("  " + l for l in tw)}
  window.__timelines["film"] = tl;
</script>
</template>
"""
open("compositions/film.html", "w").write(film)


def attr_json(d):
    return json.dumps(d, separators=(",", ":")).replace('"', "&quot;")


vids = "\n".join(
    f'      <video id="{vid}" class="clip shot" src="assets/footage/{fn}.mp4" muted playsinline data-color-grading="{attr_json(GRADES[g])}" '
    f'data-start="{f(a)}" data-duration="{f(b - a)}" data-media-start="{f(ms)}" data-track-index="{1 + i % 2}" style="z-index:{2 + i}"></video>'
    for i, (vid, fn, a, b, ms, g) in enumerate(SHOTS))
aud = "\n".join(
    f'      <audio id="{i}" class="clip" src="assets/audio/{fn}" data-start="{f(t)}" data-duration="{f(min(SFX_LEN[fn], DUR - t))}" data-track-index="{11 + k}" data-volume="{f(v)}"></audio>'
    for k, (i, fn, t, v) in enumerate(SFX))
index = f"""<!doctype html>
<html lang="ms">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
      #main {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: #000; }}
      .shot {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; }}
      #veil {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }}
    </style>
  </head>
  <body>
    <!-- UGC style 3 sample (Careleaf Gummies footage). Generated by tools/build.py: edit the data there. -->
    <div id="main" data-composition-id="main" data-start="0" data-duration="{f(DUR)}" data-width="1080" data-height="1920">
{vids}
      <div id="veil" class="clip" data-start="0" data-duration="{f(DUR)}" data-track-index="3" style="z-index:40"></div>
      <div id="film" data-composition-id="film" data-composition-src="compositions/film.html" data-start="0" data-duration="{f(DUR)}"
        data-track-index="4" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:50"></div>
      <audio id="voice" class="clip" src="assets/audio/voice.wav" data-start="0" data-duration="{f(VOICE)}" data-track-index="10" data-volume="1"></audio>
{aud}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      {chr(10).join("      " + l for l in rtw)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open("index.html", "w").write(index)
print(f"ok: {len(tw)} film tweens, {len(rtw)} root tweens, {len(SFX)} sfx")

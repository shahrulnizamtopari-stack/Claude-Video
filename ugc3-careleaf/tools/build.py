"""UGC style 3 sample (Careleaf voice, product under a spotlight). Writes index.html + compositions/film.html.

Edit the data blocks (GROUPS, SFX, timing constants) and re-run:  python3 tools/build.py && npx hyperframes check
Look: black stage, one top spotlight, frosted glass "badge" card, three-tier type
(small sans / yellow script / giant gradient word with a yellow mark), lemon-yellow accents, SFX only.
"""
import json

DUR = 18.0
Y = "#F8F83C"           # lemon yellow
TOP = 300               # top of every caption group
BLACK = (8.34, 11.36)   # full black re-hook card
MORPH = 13.85           # glass card shrinks into the tick icon (product turn)

# Caption groups. small/trail: list of (word, t). script: (text, t). giant: (text, mark, t). swap: optional second
# script/giant (the "price -> value" move). out: exit time (None = holds to the end).
GROUPS = [
    dict(id="g1", t0=0.0, out=2.13, small=[("Abang", .06), ("kak,", .40), ("selalu", .98)],
         script=("pening-pening", 1.18), giant=("kepala", "", 1.60), trail=[("tak?", 1.94)]),
    dict(id="g2", t0=2.20, out=4.76, small=[("Bangun", 2.30), ("dari", 2.60), ("duduk", 2.80), ("je,", 3.16)],
         script=("terus rasa nak", 3.72), giant=("pitam", ".", 4.26)),
    dict(id="g3", t0=4.88, out=8.05, small=[("Kerja", 4.94), ("tak", 5.18), ("berat", 5.36), ("pun,", 5.64), ("tapi", 6.20)],
         script=("cepat sangat", 6.42), giant=("mengah", ",", 7.00),
         swap=dict(script=("cepat", 7.68), giant=("penat", ".", 7.90)), streak=True),
    dict(id="g5", t0=11.40, out=13.70, small=[("Selalunya", 11.52), ("ni", 11.84), ("sebab", 12.04)],
         script=("aliran darah tak", 12.34), giant=("lancar", ".", 13.12)),
    dict(id="g6", t0=13.88, out=None, small=[("Sebab", 13.92), ("tu", 14.18), ("ramai", 14.28), ("dah", 14.60), ("amalkan", 14.74)],
         script=("Careleaf", 15.30), giant=("Beetroot", "", 15.74), trail=[("Gummies", 16.06), ("ni.", 16.46)], circle=15.95),
]
# black card (re-hook): two small lines then a glowing giant word
BK_SMALL = [[("Hati-hati", 8.36), ("tau,", 8.96)], [("jangan", 9.38), ("tunggu", 9.62)], [("sampai", 9.94), ("jatuh", 10.20), ("dalam", 10.48)]]
BK_GIANT = ("toilet", ".", 10.72)

# (id, file, start, volume)
SFX = [
    ("sx-tone", "tone.wav", 0.0, 0.05),
    ("sx-in", "whoosh.wav", 0.0, 0.35),
    *[(f"sx-t{i}", "tick.wav", 0.20 + 0.08 * i, 0.22) for i in range(5)],
    ("sx-i1", "impact.wav", 1.60, 0.42),
    ("sx-w1", "whoosh.wav", 2.05, 0.22),
    ("sx-i2", "impact.wav", 4.26, 0.42),
    ("sx-w2", "whoosh.wav", 4.68, 0.22),
    ("sx-r3", "riser.wav", 7.30, 0.3),
    ("sx-i3", "impact.wav", 7.90, 0.48),
    ("sx-dun", "dun.wav", 7.98, 0.4),
    ("sx-i4", "impact.wav", 10.72, 0.5),
    ("sx-w4", "whoosh.wav", 11.24, 0.3),
    ("sx-i5", "impact.wav", 13.12, 0.4),
    ("sx-r6", "riser.wav", 13.25, 0.3),
    ("sx-i6", "impact.wav", 13.85, 0.45),
    ("sx-tk", "tick.wav", 14.12, 0.3),
    ("sx-i7", "impact.wav", 15.74, 0.45),
    ("sx-w7", "whoosh.wav", 15.95, 0.2),
    ("sx-b", "tick.wav", 16.15, 0.2),
]
SFX_LEN = {"tone.wav": 8.4, "whoosh.wav": 0.35, "tick.wav": 0.06, "impact.wav": 1.4, "riser.wav": 0.6, "dun.wav": 0.45}

# ------------------------------------------------------------------ helpers
tw = []   # GSAP lines


def f(v):
    return f"{v:.3f}".rstrip("0").rstrip(".")


def to(sel, props, t, dur, ease="power3.out", frm=None):
    p = ", ".join(f"{k}: {json.dumps(v) if isinstance(v, str) else f(v)}" for k, v in props.items())
    if frm is not None:
        q = ", ".join(f"{k}: {json.dumps(v) if isinstance(v, (str, bool)) else f(v)}" for k, v in frm.items())
        tw.append(f'tl.fromTo("{sel}", {{{q}}}, {{{p}, duration: {f(dur)}, ease: "{ease}"}}, {f(t)});')
    else:
        tw.append(f'tl.to("{sel}", {{{p}, duration: {f(dur)}, ease: "{ease}"}}, {f(t)});')


def setp(sel, props, t):
    p = ", ".join(f"{k}: {json.dumps(v) if isinstance(v, str) else f(v)}" for k, v in props.items())
    tw.append(f'tl.set("{sel}", {{{p}}}, {f(t)});')


def giant_size(text):
    return min(250, int(800 / (0.56 * max(1, len(text)))))


def small_words(prefix, words):
    out = []
    for i, (w, t) in enumerate(words):
        wid = f"{prefix}w{i}"
        letters = "".join(f'<span class="l">{c}</span>' for c in w)
        out.append(f'<span id="{wid}" class="w">{letters}</span>')
        to(f"#{wid}", {"opacity": 1, "filter": "blur(0px)"}, t - 0.04, 0.22, frm={"opacity": 0, "filter": "blur(10px)"})
        # letters assemble from scattered x offsets (deterministic)
        for j in range(len(w)):
            off = ((j * 37 + i * 11) % 11 - 5) * 7
            to(f"#{wid} .l:nth-child({j + 1})", {"x": 0}, t - 0.04, 0.3, frm={"x": off})
    return " ".join(out)


def script_el(sid, text, t):
    to(f"#{sid}", {"clipPath": "inset(0% 0% 0% 0%)", "opacity": 1}, t - 0.05, 0.38, "power2.out",
       frm={"clipPath": "inset(0% 100% 0% 0%)", "opacity": 1})
    return f'<div id="{sid}" class="sc">{text}</div>'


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
    gid = g["id"]
    end = g["out"] + 0.2 if g["out"] else DUR
    parts = [f'<div class="sm">{small_words(gid + "s", g["small"])}</div>']
    parts.append(f'<div class="scw">{script_el(gid + "-sc", *g["script"])}')
    if "swap" in g:
        sw = g["swap"]
        to(f"#{gid}-sc", {"opacity": 0, "filter": "blur(8px)"}, sw["script"][1] - 0.08, 0.12, "power1.in")
        parts.append(script_el(gid + "-sc2", *sw["script"]))
    parts.append("</div>")
    parts.append(f'<div class="giw">{giant_el(gid + "-gi", *g["giant"], drift=0.6 if "swap" in g else 1.6)}')
    if "swap" in g:
        to(f"#{gid}-gi", {"opacity": 0, "scale": 0.92, "filter": "blur(14px)"}, sw["giant"][2] - 0.1, 0.12, "power1.in")
        parts.append(giant_el(gid + "-gi2", *sw["giant"]))
    parts.append("</div>")
    if g.get("trail"):
        parts.append(f'<div class="tr">{small_words(gid + "t", g["trail"])}</div>')
    if g.get("streak"):
        parts.append(f'<div id="{gid}-stk" class="stk"></div>')
        to(f"#{gid}-stk", {"x": 1300, "opacity": 0.95}, g["out"] - 0.02, 0.24, "power2.in", frm={"x": -500, "opacity": 0})
        to(f"#{gid}", {"x": 760, "filter": "blur(12px)", "opacity": 0}, g["out"], 0.26, "power3.in")
    elif g["out"]:
        to(f"#{gid}", {"opacity": 0, "filter": "blur(14px)", "scale": 1.04}, g["out"], 0.16, "power1.in")
    if g.get("circle"):
        c = g["circle"]
        parts.append(f'''<svg id="{gid}-ci" class="circ" width="950" height="370" viewBox="0 0 1080 420">
<path d="M 300 70 C 520 10, 930 40, 990 190 C 1040 320, 760 400, 520 395 C 250 392, 70 330, 85 210 C 98 110, 260 60, 420 50 C 520 44, 600 46, 660 58" fill="none" stroke="{Y}" stroke-width="9" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1"/></svg>''')
        to(f"#{gid}-ci path", {"strokeDashoffset": 0}, c, 0.42, "power2.inOut")
        to(f"#{gid}-ci", {"opacity": 0.4}, c + 0.7, 0.6, "power1.out")
    groups_html.append(f'<div id="{gid}" class="clip grp" data-start="{f(g["t0"])}" data-duration="{f(end - g["t0"])}" data-track-index="20">{"".join(parts)}</div>')

# black card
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

# ------------------------------------------------------------------ stage, card, decorations
# stage: blur in at start, out into the black card, in again after it; slow push; punch on the product turn
to("#stage", {"filter": "blur(0px)", "scale": 1}, 0, 0.4, "power2.out", frm={"filter": "blur(22px)", "scale": 1.06})
to("#stage", {"scale": 1.03}, 0.4, 7.6, "none")
to("#stage", {"filter": "blur(20px)"}, 8.1, 0.24, "power2.in")
to("#stage", {"filter": "blur(0px)", "scale": 1.03}, 11.3, 0.4, "power2.out", frm={"filter": "blur(20px)", "scale": 1.08, "immediateRender": False})
to("#stage", {"scale": 1.1}, MORPH, 0.5, "power3.out")
to("#stage", {"scale": 1.14}, MORPH + 0.5, DUR - MORPH - 0.5, "none")
to("#boxlit", {"opacity": 1}, MORPH, 0.5, "power2.out", frm={"opacity": 0})

# glass badge card
to("#card", {"opacity": 1, "y": 0, "filter": "blur(0px)"}, 0.05, 0.45, "power3.out", frm={"opacity": 0, "y": -80, "filter": "blur(12px)"})
to("#card", {"opacity": 0}, 8.12, 0.2, "power1.in")
to("#card", {"opacity": 1}, 11.36, 0.3, "power2.out")
to("#card", {"scale": 0.29, "y": -690, "opacity": 0}, MORPH - 0.05, 0.42, "power3.inOut")
to("#icon", {"opacity": 1, "scale": 1, "y": 0}, MORPH + 0.18, 0.3, "back.out(1.6)", frm={"opacity": 0, "scale": 0.6, "y": 40})
to("#icon-tick", {"scale": 1, "opacity": 1}, 14.1, 0.22, "back.out(2.5)", frm={"scale": 0, "opacity": 0})

# loading bar
for i in range(5):
    to(f"#bar .q:nth-child({i + 1})", {"backgroundColor": Y, "opacity": 1}, 0.2 + 0.08 * i, 0.06, "none",
       frm={"backgroundColor": "rgba(248,248,60,0.18)", "opacity": 1})
to("#bar", {"opacity": 0, "y": 40, "filter": "blur(8px)"}, 1.0, 0.16, "power1.in")

# sparkles: yellow plus signs that spin and breathe
SP = [("sp1", 160, 360, 64, 0.1), ("sp2", 860, 540, 96, 0.2), ("sp3", 210, 930, 34, 0.35), ("sp4", 880, 1210, 44, 0.5)]
sp_html = ""
for sid, x, y, s, d in SP:
    sp_html += (f'<div id="{sid}" class="clip sp" data-start="{f(d)}" data-duration="{f(BLACK[0] - 0.2 - d)}" data-track-index="12" '
                f'style="left:{x}px;top:{y}px;width:{s}px;height:{s}px"><i></i><i></i></div>')
    sp_html += (f'<div id="{sid}b" class="clip sp" data-start="11.4" data-duration="{f(MORPH - 11.4)}" data-track-index="13" '
                f'style="left:{x}px;top:{y}px;width:{s}px;height:{s}px"><i></i><i></i></div>')
    for sel, a, b in ((f"#{sid}", d, BLACK[0] - 0.2), (f"#{sid}b", 11.4, MORPH)):
        to(sel, {"scale": 1, "opacity": 1}, a, 0.3, "back.out(2)", frm={"scale": 0, "opacity": 0})
        to(sel, {"rotation": 45 * (b - a) * (1 if s % 2 else -1)}, a, b - a, "none")

# swooshes
to("#sw1", {"x": 900, "opacity": 0, "rotation": -12}, 0.12, 0.5, "power2.out", frm={"x": -200, "opacity": 1, "rotation": -12})
to("#sw2", {"x": -900, "opacity": 0, "rotation": -12}, 11.4, 0.5, "power2.out", frm={"x": 200, "opacity": 1, "rotation": -12})

# cursor glides to the giant word and clicks
to("#cur", {"x": -170, "y": 330, "opacity": 1}, 0.9, 0.6, "power2.inOut", frm={"x": 0, "y": 0, "opacity": 0})
to("#cur", {"scale": 0.85}, 1.56, 0.06, "power1.out")
to("#cur", {"scale": 1}, 1.62, 0.1, "power1.out")
to("#cur-ring", {"scale": 2.2, "opacity": 0}, 1.58, 0.35, "power2.out", frm={"scale": 0.3, "opacity": 1})
to("#cur", {"x": 120, "y": 120, "opacity": 0}, 1.9, 0.3, "power2.in")

# thought bubbles at the end
for i in range(3):
    to(f"#bub i:nth-child({i + 1})", {"opacity": 1, "scale": 1, "y": 0}, 16.12 + 0.08 * i, 0.3, "back.out(2)", frm={"opacity": 0, "scale": 0.3, "y": 20})
    to(f"#bub i:nth-child({i + 1})", {"y": -14}, 16.5 + 0.08 * i, 0.5, "sine.inOut")

# ------------------------------------------------------------------ write
FONT = """
@font-face { font-family: "InterTight"; font-weight: 800; src: url("assets/fonts/inter-tight-latin-800-normal.woff2") format("woff2"); }
@font-face { font-family: "InterTight"; font-weight: 500; src: url("assets/fonts/inter-tight-latin-500-normal.woff2") format("woff2"); }
@font-face { font-family: "Yellowtail"; font-weight: 400; src: url("assets/fonts/yellowtail-latin-400-normal.woff2") format("woff2"); }"""

CSS = f"""{FONT}
#root {{ position: absolute; inset: 0; overflow: hidden; background: #030303; color: #fff; font-family: "InterTight", sans-serif; }}
#root .clip {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }}
/* stage: curtain, spotlight cone, floor pool, product */
#bg {{ background: repeating-linear-gradient(90deg, rgba(255,255,255,0.018) 0 14px, rgba(0,0,0,0) 14px 46px),
       radial-gradient(ellipse 760px 1300px at 540px 420px, #1b1b1b 0%, #0a0a0a 50%, #030303 100%); }}
#cone {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px;
        background: linear-gradient(180deg, rgba(255,255,255,0.24) 0%, rgba(255,255,255,0.07) 55%, rgba(255,255,255,0.02) 80%);
        clip-path: polygon(470px 0, 610px 0, 980px 1520px, 100px 1520px); filter: blur(28px); }}
#lamp {{ position: absolute; left: 430px; top: -40px; width: 220px; height: 90px; border-radius: 50%;
        background: radial-gradient(ellipse at center, #fff 0%, rgba(255,255,255,0.6) 35%, rgba(255,255,255,0) 70%); }}
#pool {{ position: absolute; left: 90px; top: 1380px; width: 900px; height: 240px; border-radius: 50%;
        background: radial-gradient(ellipse at center, rgba(255,255,255,0.42) 0%, rgba(255,255,255,0.16) 45%, rgba(255,255,255,0) 72%); }}
#stage {{ transform-origin: 540px 1200px; }}
#shadow {{ position: absolute; left: 290px; top: 1440px; width: 500px; height: 70px; border-radius: 50%;
          background: radial-gradient(ellipse at center, rgba(0,0,0,0.85) 0%, rgba(0,0,0,0) 70%); }}
#box {{ position: absolute; left: 290px; top: 920px; width: 500px; height: 545px; object-fit: cover; border-radius: 10px;
       box-shadow: 0 30px 60px rgba(0,0,0,0.7); }}
#boxlit {{ position: absolute; left: 250px; top: 880px; width: 580px; height: 620px; border-radius: 40px;
          background: radial-gradient(ellipse at 50% 30%, rgba(255,255,255,0.16), rgba(255,255,255,0) 65%); }}
#shade {{ position: absolute; inset: 0; background: linear-gradient(180deg, rgba(0,0,0,0) 40%, rgba(0,0,0,0.35) 100%); }}
/* glass badge card */
#card {{ position: absolute; left: 250px; top: 230px; width: 580px; height: 1230px; border-radius: 72px; transform-origin: 50% 50%;
        background: linear-gradient(170deg, rgba(255,255,255,0.10), rgba(255,255,255,0.03) 40%, rgba(255,255,255,0.05));
        border: 2px solid rgba(255,255,255,0.16);
        box-shadow: inset 0 2px 0 rgba(255,255,255,0.18), 0 40px 90px rgba(0,0,0,0.45); }}
#notch {{ position: absolute; left: 230px; top: 46px; width: 120px; height: 22px; border-radius: 11px; background: #fff;
         box-shadow: 0 0 22px rgba(255,255,255,0.9); }}
#icon {{ position: absolute; left: 440px; top: 70px; width: 200px; height: 170px; border-radius: 46px;
        background: linear-gradient(170deg, rgba(255,255,255,0.22), rgba(255,255,255,0.06));
        border: 2px solid rgba(255,255,255,0.3); box-shadow: inset 0 2px 0 rgba(255,255,255,0.3), 0 20px 50px rgba(0,0,0,0.5); }}
#icon-tick {{ position: absolute; right: 22px; bottom: 20px; width: 50px; height: 50px; }}
/* loading bar */
#bar {{ position: absolute; left: 0; top: 520px; width: 1080px; display: flex; justify-content: center; gap: 14px; }}
#bar .q {{ width: 74px; height: 74px; border-radius: 12px; background: rgba(248,248,60,0.18); }}
/* sparkles */
#root .sp i {{ position: absolute; left: 50%; top: 50%; width: 100%; height: 26%; margin: -13% 0 0 -50%; border-radius: 99px; background: {Y};
              box-shadow: 0 0 14px rgba(248,248,60,0.55); }}
#root .sp i + i {{ transform: rotate(90deg); }}
#sw1, #sw2 {{ position: absolute; top: 400px; left: 0; width: 300px; height: 8px; border-radius: 8px;
             background: linear-gradient(90deg, rgba(255,255,255,0), #fff 70%, rgba(255,255,255,0)); }}
#sw2 {{ top: 980px; left: 600px; }}
#cur {{ position: absolute; left: 860px; top: 260px; width: 54px; height: 54px; }}
#cur-ring {{ position: absolute; left: -20px; top: -20px; width: 50px; height: 50px; border-radius: 50%; border: 3px solid #fff; opacity: 0; }}
/* captions */
#root .grp {{ text-align: center; }}
#root .grp > .sm, #root .grp > .scw, #root .grp > .giw {{ margin-right: 0; }}
#root .grp > .sm {{ position: absolute; left: 60px; right: 130px; top: {TOP}px; }}
#root .grp > .scw {{ position: absolute; left: 0; right: 70px; top: {TOP + 52}px; height: 150px; }}
#root .grp > .giw {{ position: absolute; left: 0; right: 70px; top: {TOP + 170}px; }}
#root .grp > .tr {{ position: absolute; left: 0; right: 110px; top: {TOP + 430}px; text-align: right; }}
#root .sm, #root .tr {{ font-weight: 500; font-size: 64px; letter-spacing: -0.03em; line-height: 1.1;
                        text-shadow: 0 2px 18px rgba(0,0,0,0.6); }}
#root .w {{ display: inline-block; opacity: 0; }}
#root .l {{ display: inline-block; }}
#root .sc {{ position: absolute; left: 0; right: 0; top: 0; font-family: "Yellowtail", cursive; font-size: 124px; line-height: 1.2;
            color: {Y}; transform: rotate(-4deg); opacity: 0; text-shadow: 0 0 24px rgba(248,248,60,0.35); white-space: nowrap; }}
#root .gi {{ position: absolute; left: 0; right: 0; top: 0; font-weight: 800; line-height: 1; letter-spacing: -0.06em;
            white-space: nowrap; opacity: 0; }}
#root .gt {{ background: linear-gradient(180deg, #ffffff 25%, #9b9b9b 100%); -webkit-background-clip: text; background-clip: text; color: transparent;
            padding: 0 0.04em; }}
#root .mk {{ color: {Y}; }}
#root .stk {{ position: absolute; left: 0; top: {TOP + 90}px; width: 520px; height: 60px; border-radius: 40px; opacity: 0;
             background: linear-gradient(90deg, rgba(248,248,60,0), {Y} 70%, rgba(255,255,255,0.9)); filter: blur(10px); }}
#root .circ {{ position: absolute; left: 30px; top: {TOP + 140}px; overflow: visible; filter: drop-shadow(0 0 10px rgba(248,248,60,0.5)); }}
#bub {{ position: absolute; left: 200px; top: 190px; width: 300px; height: 120px; }}
#bub i {{ position: absolute; border: 4px solid rgba(255,255,255,0.85); border-radius: 50%; opacity: 0; }}
/* black re-hook card */
#bk {{ background: radial-gradient(ellipse 900px 1300px at 50% 50%, #0d0d0d 0%, #020202 75%); }}
#bk-grid {{ position: absolute; inset: 0; opacity: 0;
           background-image: radial-gradient(circle, rgba(255,255,255,0.22) 2px, rgba(0,0,0,0) 2.5px); background-size: 64px 64px; }}
#bk-arcs {{ position: absolute; left: 160px; top: 590px; }}
#bk-txt {{ position: absolute; left: 0; right: 70px; top: 740px; text-align: center; }}
#bk-txt .sm {{ position: relative; margin-bottom: 4px; font-size: 54px; }}
#bk-txt .giw {{ position: relative; height: 270px; }}
#bk-gi .gt {{ background: linear-gradient(90deg, #ffffff 15%, {Y} 85%); -webkit-background-clip: text; background-clip: text; }}
#bk-gi {{ filter: drop-shadow(0 0 30px rgba(248,248,60,0.45)); }}
"""

ARROW = '<svg viewBox="0 0 24 24" width="54" height="54"><path d="M4 2 L4 19 L8.5 14.8 L11.6 21.5 L14.4 20.2 L11.3 13.6 L17.5 13.6 Z" fill="#fff" stroke="#000" stroke-width="0.8"/></svg>'
TICK = f'<svg viewBox="0 0 50 50" width="50" height="50"><circle cx="25" cy="25" r="23" fill="#fff"/><path d="M14 26 L22 33 L36 18" fill="none" stroke="#111" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>'

film = f"""<template>
<style>{CSS}</style>
<div id="root" data-composition-id="film" data-width="1080" data-height="1920" data-layout-allow-overflow data-layout-allow-overlap>
  <div id="bg" class="clip" data-start="0" data-duration="{f(DUR)}" data-track-index="1" data-layout-ignore>
    <div id="cone"></div><div id="lamp"></div><div id="pool"></div>
  </div>
  <div id="stage" class="clip" data-start="0" data-duration="{f(DUR)}" data-track-index="2" data-layout-ignore>
    <div id="shadow"></div>
    <img id="box" src="assets/img/box.png" alt="Careleaf Beetroot Gummies">
    <div id="boxlit"></div>
    <div id="shade"></div>
  </div>
  <div id="cardc" class="clip" data-start="0" data-duration="{f(MORPH + 0.5)}" data-track-index="3" data-layout-ignore>
    <div id="card"><div id="notch"></div></div>
  </div>
  <div id="iconc" class="clip" data-start="{f(MORPH)}" data-duration="{f(DUR - MORPH)}" data-track-index="4" data-layout-ignore>
    <div id="icon"><div id="icon-tick">{TICK}</div></div>
  </div>
  <div id="barc" class="clip" data-start="0.1" data-duration="1.2" data-track-index="5"><div id="bar">{'<div class="q"></div>' * 5}</div></div>
  <div id="swc1" class="clip" data-start="0.1" data-duration="0.6" data-track-index="6" data-layout-ignore><div id="sw1"></div></div>
  <div id="swc2" class="clip" data-start="11.38" data-duration="0.6" data-track-index="6" data-layout-ignore><div id="sw2"></div></div>
  <div id="curc" class="clip" data-start="0.88" data-duration="1.4" data-track-index="7" data-layout-ignore><div id="cur"><div id="cur-ring"></div>{ARROW}</div></div>
  <div id="bubc" class="clip" data-start="16.1" data-duration="{f(DUR - 16.1)}" data-track-index="8" data-layout-ignore><div id="bub">
    <i style="left:0;top:60px;width:46px;height:46px"></i><i style="left:70px;top:30px;width:32px;height:32px"></i><i style="left:124px;top:12px;width:18px;height:18px"></i>
  </div></div>
  {sp_html}
  {"".join(groups_html)}
  {bk_html}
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
    </style>
  </head>
  <body>
    <!-- UGC style 3 sample (Careleaf). Generated by tools/build.py: edit the data there. -->
    <div id="main" data-composition-id="main" data-start="0" data-duration="{f(DUR)}" data-width="1080" data-height="1920">
      <div id="film" data-composition-id="film" data-composition-src="compositions/film.html" data-start="0" data-duration="{f(DUR)}"
        data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920"></div>
      <audio id="voice" class="clip" src="assets/audio/voice.wav" data-start="0" data-duration="17" data-track-index="10" data-volume="1"></audio>
{aud}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
open("index.html", "w").write(index)
print(f"ok: {len(tw)} tweens, {len(SFX)} sfx")

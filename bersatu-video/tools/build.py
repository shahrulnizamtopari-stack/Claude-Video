#!/usr/bin/env python3
"""Build index.html + compositions/*.html for bersatu-video ("Bersatu Kosong"), MERAH BIRU look.
Builder pattern from sara-video/tools/build.py. Beats are absolute VO seconds converted to local scene time with L().
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO_LEN = 52.44
TOTAL = 54.0
SCENES = [  # id, start, duration
    ("dulu", 0.0, 2.85),
    ("jawatan", 2.85, 6.70),
    ("kosong", 9.55, 1.00),
    ("gugur", 10.55, 13.20),
    ("perak", 23.75, 3.25),
    ("hamzah", 27.00, 4.30),
    ("peta", 31.30, 6.90),
    ("bar", 38.20, 2.00),
    ("status", 40.20, 4.10),
    ("pilih", 44.30, TOTAL - 44.30),
]
ST = {sid: st for sid, st, _ in SCENES}
def L(sid, t): return round(max(0.02, t - ST[sid]), 3)

BLUE, BLUE2, RED, INK, DIM, DIM2 = "#2f6bff", "#5b8cff", "#e5484d", "#eef0ff", "#8a93ad", "#5b6582"
PARTY = {"PAS": BLUE, "WAWASAN": INK, "PEJUANG": DIM, "GERAKAN": DIM2}
MAP = json.load(open(os.path.join(ROOT, "assets", "geo", "map.json")))
SLUG = lambda n: n.lower().replace(" ", "")
BORNEO = ("Sabah", "Sarawak", "Labuan")
TAGS = ["Perlis", "Kedah", "Pulau Pinang", "Perak", "Kelantan", "Terengganu", "Pahang", "Selangor", "Kuala Lumpur",
        "Negeri Sembilan", "Melaka", "Johor", "Sabah"]

BASE_CSS = r"""
#root { position:absolute; inset:0; color:#eef0ff; font-family:"Inter",sans-serif; }
#root .cam { position:absolute; inset:0; }
#root .kick { position:absolute; left:0; right:0; top:318px; text-align:center; font:900 28px "Inter"; line-height:1; letter-spacing:9px; color:#8a93ad; }
#root .c { position:absolute; left:0; right:0; text-align:center; }
#root .pill { display:inline-block; font:900 30px "Inter"; line-height:1; letter-spacing:2px; color:#fff; padding:20px 38px; border-radius:60px; white-space:nowrap; }
#root .pb { background:#2f6bff; box-shadow:0 0 48px rgba(47,107,255,.55); }
#root .pr { background:#e5484d; box-shadow:0 0 48px rgba(229,72,77,.5); }
#root .pw { background:#fff; color:#0a0f1f; box-shadow:0 0 40px rgba(255,255,255,.36); }
#root .glass { position:absolute; background:rgba(14,18,32,.82); border:2px solid rgba(255,255,255,.09); border-radius:32px; box-shadow:0 24px 70px rgba(0,0,0,.45); }
#root .note { position:absolute; left:0; right:0; text-align:center; font:700 26px "Inter"; color:#5b6582; letter-spacing:1px; }
#root .por { position:absolute; border-radius:50%; overflow:hidden; background:#1d2948; }
#root .por img { width:100%; height:100%; object-fit:cover; filter:grayscale(1) contrast(1.08) brightness(1.05); }
#root .tag { position:absolute; width:48px; height:48px; border-radius:50%; background:#2f6bff; box-shadow:0 0 0 4px #fff,0 0 24px #2f6bff; font:900 24px "Inter"; line-height:48px; text-align:center; }
"""

def portrait(pid, name, x, y, size, ring=BLUE, glow=True):
    sh = f"box-shadow:0 0 0 {max(5, size // 40)}px {ring}" + (f",0 0 {size // 3}px {ring}88" if glow else "")
    return (f'<div class="por" id="{pid}" style="left:{x}px;top:{y}px;width:{size}px;height:{size}px;{sh}">'
            f'<img src="../assets/photos/{name}-sq.jpg"></div>')

def xmark(xid, x, y, size):
    return (f'<svg id="{xid}" style="position:absolute;left:{x}px;top:{y}px;overflow:visible" width="{size}" height="{size}" viewBox="0 0 100 100">'
            f'<path id="{xid}-a" d="M24 24L76 76" stroke="{RED}" stroke-width="9" stroke-linecap="butt" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"/>'
            f'<path id="{xid}-b" d="M76 24L24 76" stroke="{RED}" stroke-width="9" stroke-linecap="butt" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"/></svg>')

def malaysia(pfx, x, y, w, view=None, tags=False, sarawak_note=True):
    """SVG map; every state path gets id {pfx}-{slug}. Returns (html, scale) with tags as positioned divs."""
    vb = view or (0, 0, MAP["w"], MAP["h"])
    h = w * vb[3] / vb[2]; sc = vb[2] / w
    paths = []
    for n, s in MAP["states"].items():
        if view and n in BORNEO: continue
        if n == "Sarawak":
            paths.append(f'<path id="{pfx}-{SLUG(n)}" d="{s["d"]}" fill="rgba(255,255,255,.02)" stroke="rgba(255,255,255,.45)" '
                         f'stroke-width="{3*sc:.2f}" stroke-dasharray="{8*sc:.1f} {6*sc:.1f}"/>')
        else:
            paths.append(f'<path id="{pfx}-{SLUG(n)}" d="{s["d"]}" fill="#141c33" stroke="rgba(255,255,255,.16)" stroke-width="{2*sc:.2f}"/>')
    out = [f'<svg id="{pfx}" style="position:absolute;left:{x}px;top:{y}px;overflow:visible" width="{w}" height="{h:.0f}" viewBox="{" ".join(map(str, vb))}">'
           + "".join(paths) + "</svg>"]
    pos = lambda n: (x + (MAP["states"][n]["cx"] - vb[0]) / sc, y + (MAP["states"][n]["cy"] - vb[1]) / sc)
    if tags:
        for i, n in enumerate(TAGS, 1):
            tx, ty = pos(n)
            out.append(f'<div class="tag" id="{pfx}-t{i}" style="left:{tx-24:.0f}px;top:{ty-24:.0f}px">{i}</div>')
    if sarawak_note and not view:
        tx, ty = pos("Sarawak")
        out.append(f'<div id="{pfx}-swk" style="position:absolute;left:{tx-160:.0f}px;top:{ty-14:.0f}px;width:320px;text-align:center;'
                   f'font:900 24px Inter;line-height:1;letter-spacing:5px;color:{DIM}">SARAWAK · DITANGGUH</div>')
    return "".join(out), sc

def count_js(sel, a, b, t, d, fmt, ease="power2.out"):
    return (f'{{const el=document.querySelector("{sel}");const o={{v:{a}}};'
            f'tl.fromTo(o,{{v:{a}}},{{v:{b},duration:{d},ease:"{ease}",onUpdate:()=>{{const v=o.v;el.textContent={fmt};}}}},{t});}}\n')
def pop(sel, t, s=1.35, d=.32):
    return f'tl.fromTo("{sel}",{{opacity:0,scale:{s}}},{{opacity:1,scale:1,duration:{d},ease:"back.out(2.2)"}},{t});\n'
def rise(sel, t, y=60, d=.45):
    return f'tl.fromTo("{sel}",{{opacity:0,y:{y}}},{{opacity:1,y:0,duration:{d},ease:"power3.out"}},{t});\n'
def hide(sel): return f'tl.set("{sel}",{{opacity:0}},0);'

S = {}

# ------------------------------------------------------------------ 01 DULU (frame 0 = thumbnail)
S["dulu"] = dict(css=r"""
#dulu-glow { position:absolute; left:90px; top:300px; width:900px; height:900px; background:radial-gradient(circle,rgba(47,107,255,.35),transparent 62%); }
#dulu-p1 { top:960px; } #dulu-p2 { top:1080px; }
""", html=f"""
<div id="dulu-glow"></div>
<div class="kick">PERIKATAN NASIONAL · DULU</div>
{portrait("dulu-por", "muhyiddin", 310, 420, 460)}
<div class="c" id="dulu-p1"><span class="pill pw" style="font-size:46px;padding:24px 50px">BERSATU</span></div>
<div class="c" id="dulu-p2"><span class="pill pb">PENERAJU PN</span></div>
""", js='tl.to("#dulu-por",{scale:1.04,duration:2.8,ease:"none"},0);\n'
    + pop("#dulu-p2", L("dulu", 1.0), 1.6, .32)
    + 'tl.fromTo("#dulu-p1",{scale:1},{scale:1.08,duration:.14,yoyo:true,repeat:1},0.3);\n')

# ------------------------------------------------------------------ 02 13 JAWATAN
m2, _ = malaysia("j-map", 60, 420, 960, tags=True)
tag_t = [round(L("jawatan", 4.3) + i * (7.3 - 4.3) / 12, 3) for i in range(13)]
S["jawatan"] = dict(css=r"""
#jawatan-n { position:absolute; left:620px; width:400px; top:470px; text-align:center; font:900 200px "Inter"; letter-spacing:-8px; line-height:.9; }
#jawatan-p { position:absolute; left:620px; width:400px; top:690px; text-align:center; }
""", html='<div class="kick">PENGERUSI PN NEGERI + WP</div>\n' + m2 +
    '<div id="jawatan-n">0</div><div id="jawatan-p"><span class="pill pw">BERSATU: ?</span></div>',
js=rise("#j-map", 0.05, 60, .5) + hide("#j-map-swk") + 'tl.fromTo("#j-map-swk",{opacity:0},{opacity:1,duration:.4},1.2);\n'
   + rise("#jawatan-n", 0.1, 30, .4)
   + "".join(hide(f"#j-map-t{i+1}") + pop(f"#j-map-t{i+1}", t, 1.8, .28) for i, t in enumerate(tag_t))
   + count_js("#jawatan-n", 0, 13, tag_t[0], tag_t[-1] - tag_t[0] + .1, 'Math.round(v)', "none")
   + hide("#jawatan-p") + pop("#jawatan-p", L("jawatan", 8.9), 1.5, .32)
   + f'tl.fromTo("#jawatan-p",{{scale:1}},{{scale:1.08,duration:.22,yoyo:true,repeat:1,ease:"sine.inOut"}},{L("jawatan", 9.25)});\n')

# ------------------------------------------------------------------ 03 KOSONG
S["kosong"] = dict(css=r"""
#kosong-n { top:470px; font:900 560px "Inter"; line-height:.85; letter-spacing:-20px; color:#e5484d; text-shadow:0 0 80px rgba(229,72,77,.5); }
#kosong-p { top:1010px; }
""", html='<div class="kick">JAWATAN UNTUK BERSATU</div><div class="c" id="kosong-n">0</div>'
    '<div class="c" id="kosong-p"><span class="pill pr" style="font-size:46px;padding:24px 54px">KOSONG</span></div>',
js='tl.fromTo("#kosong-n",{opacity:0,scale:2.4},{opacity:1,scale:1,duration:.22,ease:"power4.in"},0.03);\n'
   'tl.fromTo("#kosong-cam",{x:0},{x:16,duration:.035,yoyo:true,repeat:7,ease:"none"},0.25);\n'
   + hide("#kosong-p") + pop("#kosong-p", 0.3, 1.6, .3))

# ------------------------------------------------------------------ 04 4 DIGUGURKAN
ROWS = [("azmin", "AZMIN ALI", "SELANGOR", "DIGUGURKAN", 14.2), ("peja", "PEJA", "PERAK", "DIGUGURKAN", 15.8),
        ("sahruddin", "SAHRUDDIN JAMAL", "JOHOR", "DIGUGURKAN", 17.0), ("radzi", "RADZI JIDIN", "MELAKA + WP", "DIGUGURKAN", 18.8)]
rows, rjs = "", ""
for i, (ph, nm, st, pl, t) in enumerate(ROWS):
    y = 520 + i * 170
    rows += (f'<div class="glass" id="gugur-g{i}" style="left:60px;top:{y}px;width:960px;height:146px"></div>'
             f'<div id="gugur-r{i}" style="position:absolute;left:0;top:0;width:1080px;height:1920px">'
             + portrait(f"gugur-p{i}", ph, 84, y + 17, 112, ring=RED, glow=False) +
             f'<div style="position:absolute;left:226px;top:{y+30}px;font:900 46px Inter;line-height:1.1;letter-spacing:-1px">{nm}</div>'
             f'<div style="position:absolute;left:228px;top:{y+92}px;font:900 24px Inter;line-height:1;letter-spacing:5px;color:{DIM}">PENGERUSI PN {st}</div>'
             f'<div id="gugur-s{i}" style="position:absolute;right:88px;top:{y+46}px"><span class="pill pr" style="font-size:24px;padding:16px 24px">{pl}</span></div></div>')
    rjs += (hide(f"#gugur-g{i}") + f'tl.fromTo("#gugur-g{i}",{{opacity:0,y:30}},{{opacity:.6,y:0,duration:.3,ease:"power3.out"}},{L("gugur", 11.1) + i * .1:.3f});\n'
            + f'tl.to("#gugur-g{i}",{{opacity:1,duration:.2}},{L("gugur", t - .12)});\n'
            + hide(f"#gugur-r{i}") + f'tl.fromTo("#gugur-r{i}",{{opacity:0,x:-120}},{{opacity:1,x:0,duration:.42,ease:"power3.out"}},{L("gugur", t - .12)});\n'
            + hide(f"#gugur-s{i}") + f'tl.fromTo("#gugur-s{i}",{{opacity:0,scale:2.2,rotation:-8}},{{opacity:1,scale:1,rotation:0,duration:.22,ease:"power4.in"}},{L("gugur", t + .55)});\n')
rows += (f'<div id="gugur-x2" style="position:absolute;right:72px;top:{520+3*170-22}px"><span class="pill pw" style="font-size:34px;padding:12px 22px">×2</span></div>')
S["gugur"] = dict(css=r"""
#gugur-h { top:368px; font:900 130px "Inter"; line-height:1; letter-spacing:-4px; color:#e5484d; }
#gugur-h span { font-size:60px; letter-spacing:0; color:#fff; }
""", html='<div class="kick">DIGUGURKAN SERENTAK</div><div class="c" id="gugur-h"><span id="gugur-hn" style="font-size:130px;letter-spacing:-4px;color:#e5484d">0</span> <span>NAMA BESAR</span></div>' + rows,
js=rise("#gugur-h", 0.1, 30, .4) + count_js("#gugur-hn", 0, 4, L("gugur", 11.0), .5, 'Math.round(v)')
   + f'tl.fromTo("#gugur-h",{{scale:1}},{{scale:1.08,duration:.14,yoyo:true,repeat:1}},{L("gugur", 12.6)});\n'
   + rjs + hide("#gugur-x2") + pop("#gugur-x2", L("gugur", 20.3), 2.0, .3)
   + f'tl.fromTo("#gugur-x2",{{scale:1}},{{scale:1.15,duration:.16,yoyo:true,repeat:1}},{L("gugur", 21.9)});\n')

# ------------------------------------------------------------------ 05 PERAK: siapa ganti?
PEN = (0, 0, 560, 600)
m5, sc5 = malaysia("k-map", 140, 400, 800, view=PEN)
pk = MAP["states"]["Perak"]
S["perak"] = dict(css=r"""
#perak-q { top:1300px; }
""", html='<div class="kick">PERAK · SIAPA GANTI?</div>\n' + m5 +
    f'<svg style="position:absolute;left:140px;top:400px;overflow:visible" width="800" height="{800*600/560:.0f}" viewBox="0 0 560 600">'
    f'<path id="perak-hi" d="{pk["d"]}" fill="rgba(229,72,77,.12)" stroke="{RED}" stroke-width="{5*sc5:.2f}" pathLength="1" stroke-dasharray="1 1" style="filter:drop-shadow(0 0 6px {RED})"/></svg>'
    + portrait("perak-por", "peja", 140 + int(pk["cx"] / sc5) - 95, 400 + int(pk["cy"] / sc5) - 95, 190, ring=RED, glow=False)
    + xmark("perak-x", 140 + int(pk["cx"] / sc5) - 95, 400 + int(pk["cy"] / sc5) - 95, 190)
    + '<div class="c" id="perak-q"><span class="pill pw" style="font-size:62px;padding:22px 66px">?</span></div>',
js=f'tl.fromTo("#k-map",{{scale:.82,opacity:.3,transformOrigin:"35% 35%"}},{{scale:1,opacity:1,duration:.6,ease:"power3.out"}},0);\n'
   + f'tl.fromTo("#perak-hi",{{strokeDashoffset:1,opacity:1}},{{strokeDashoffset:0,duration:.6,ease:"power2.inOut"}},{L("perak", 24.6)});\n'
   + hide("#perak-q") + pop("#perak-q", L("perak", 24.7), 1.8, .32)
   + f'tl.fromTo("#perak-q",{{scale:1}},{{scale:1.12,duration:.3,yoyo:true,repeat:3,ease:"sine.inOut"}},{L("perak", 25.1)});\n'
   + hide("#perak-por") + pop("#perak-por", L("perak", 26.05), 1.4, .3)
   + f'tl.to("#perak-x-a",{{strokeDashoffset:0,duration:.14}},{L("perak", 26.5)});tl.to("#perak-x-b",{{strokeDashoffset:0,duration:.14}},{L("perak", 26.62)});\n'
   + f'tl.to("#perak-por",{{opacity:.35,duration:.25}},{L("perak", 26.8)});\n')

# ------------------------------------------------------------------ 06 HAMZAH
S["hamzah"] = dict(css=r"""
#hamzah-n { top:870px; font:900 84px "Inter"; line-height:1; letter-spacing:-2px; }
#hamzah-p { top:990px; }
#hamzah-q { left:110px; top:1110px; width:860px; height:200px; }
#hamzah-qm { top:1135px; font:900 90px "Inter"; color:#5b8cff; line-height:.8; }
#hamzah-qt { top:1212px; font:700 44px "Inter"; line-height:1.2; }
#hamzah-red { color:#fff; font-weight:900; }
""", html='<div class="kick">PENGERUSI PN PERAK · BARU</div>' + portrait("hamzah-por", "hamzah", 330, 400, 420, ring="#fff") +
    '<div class="c" id="hamzah-n">HAMZAH ZAINUDIN</div><div class="c" id="hamzah-p"><span class="pill pw">PRESIDEN WAWASAN</span></div>'
    '<div id="hamzah-qb"><div class="glass" id="hamzah-q"></div><div class="c" id="hamzah-qm">“</div>'
    '<div class="c" id="hamzah-qt">Pernah <span id="hamzah-red">dipecat</span> daripada Bersatu</div></div>',
js=hide("#hamzah-por") + 'tl.fromTo("#hamzah-por",{opacity:0,scale:1.5},{opacity:1,scale:1,duration:.32,ease:"back.out(2)"},0.08);\n'
   + rise("#hamzah-n", 0.3, 30, .4) + hide("#hamzah-p") + pop("#hamzah-p", L("hamzah", 27.75), 1.5, .3)
   + hide("#hamzah-qb") + rise("#hamzah-qb", L("hamzah", 28.45), 100, .5)
   + f'tl.to("#hamzah-red",{{color:"#e5484d",duration:.2}},{L("hamzah", 29.4)});\n'
   + f'tl.fromTo("#hamzah-red",{{display:"inline-block",scale:1}},{{scale:1.18,duration:.14,yoyo:true,repeat:1}},{L("hamzah", 29.4)});\n')

# ------------------------------------------------------------------ 07 PETA BARU
m7, _ = malaysia("p-map", 120, 390, 840)
PAS = ["Kelantan", "Terengganu", "Kedah", "Perlis", "Pahang", "Selangor", "Negeri Sembilan", "Sabah"]
WAW = ["Perak", "Melaka", "Johor"]
pas_t = [round(L("peta", 32.1) + i * 0.16, 3) for i in range(8)]
waw_t = [round(L("peta", 34.7) + i * 0.3, 3) for i in range(3)]
fill = lambda n, col, t: f'tl.to("#p-map-{SLUG(n)}",{{fill:"{col}",fillOpacity:.92,stroke:"rgba(3,4,7,.9)",duration:.18}},{t});\n'
tiles, tjs = "", ""
TL = [("PAS", 8, pas_t[0]), ("WAWASAN", 3, waw_t[0]), ("PEJUANG", 1, L("peta", 36.2)), ("GERAKAN", 1, L("peta", 36.6))]
for i, (p, n, t) in enumerate(TL):
    x = 60 + i * 246
    tiles += (f'<div id="peta-t{i}" style="position:absolute;left:0;top:0;width:1080px;height:1920px">'
              f'<div class="glass" style="left:{x}px;top:1180px;width:222px;height:200px;border-radius:28px"></div>'
              f'<div id="peta-n{i}" style="position:absolute;left:{x}px;top:1205px;width:222px;text-align:center;font:900 96px Inter;line-height:1.1;color:{PARTY[p]}">0</div>'
              f'<div style="position:absolute;left:{x}px;top:1330px;width:222px;text-align:center;font:900 24px Inter;line-height:1;letter-spacing:4px;color:{DIM}">{p}</div></div>')
    tjs += hide(f"#peta-t{i}") + rise(f"#peta-t{i}", max(0.05, t - .15), 40, .35) + count_js(f"#peta-n{i}", 0, n, t, max(.3, n * .15), "Math.round(v)", "none")
S["peta"] = dict(css="", html='<div class="kick">SELEPAS ROMBAKAN</div>\n' + m7 + tiles,
js=rise("#p-map", 0.0, 40, .45)
   + "".join(fill(n, BLUE, t) for n, t in zip(PAS, pas_t))
   + "".join(fill(n, INK, t) for n, t in zip(WAW, waw_t))
   + "".join(fill(n, DIM, L("peta", 36.2)) for n in ("Kuala Lumpur", "Putrajaya", "Labuan"))
   + fill("Pulau Pinang", DIM2, L("peta", 36.6)) + tjs)

# ------------------------------------------------------------------ 08 BAR: satu pun tak ada
bars, bjs = "", ""
for i, (p, n) in enumerate([("PAS", 8), ("WAWASAN", 3), ("PEJUANG", 1), ("GERAKAN", 1), ("BERSATU", 0)]):
    x = 90 + i * 186; base = 1130; h = n * 72; col = PARTY.get(p, RED)
    if n:
        bars += f'<div id="bar-b{i}" style="position:absolute;left:{x}px;top:{base-h}px;width:140px;height:{h}px;border-radius:18px 18px 6px 6px;background:{col};box-shadow:0 0 40px {col}55;transform-origin:50% 100%"></div>'
        bjs += f'tl.fromTo("#bar-b{i}",{{scaleY:0}},{{scaleY:1,duration:.4,ease:"back.out(1.4)"}},{0.05 + i * .08});\n'
    else:
        bars += f'<div id="bar-b{i}" style="position:absolute;left:{x}px;top:{base-60}px;width:140px;height:60px;border-radius:18px;border:4px dashed {RED}"></div>'
        bjs += hide(f"#bar-b{i}") + f'tl.to("#bar-b{i}",{{opacity:1,duration:.2}},{L("bar", 38.3)});\n'
    bars += (f'<div id="bar-v{i}" style="position:absolute;left:{x-20}px;top:{base-h-(140 if n else 210)}px;width:180px;text-align:center;font:900 {80 if n else 110}px Inter;line-height:1.2;color:{"#fff" if n else RED}">{n}</div>'
             f'<div style="position:absolute;left:{x-30}px;top:{base+24}px;width:200px;text-align:center;font:900 24px Inter;line-height:1;letter-spacing:3px;color:{DIM if n else RED}">{p}</div>')
    bjs += hide(f"#bar-v{i}") + pop(f"#bar-v{i}", (0.35 + i * .08) if n else L("bar", 39.0), 1.4 if n else 2.2, .3)
S["bar"] = dict(css="#bar-p { top:1240px; }", html='<div class="kick">PENGERUSI IKUT PARTI</div>' + bars +
    '<div class="c" id="bar-p"><span class="pill pr">SATU PUN TAK ADA</span></div>',
js=bjs + hide("#bar-p") + pop("#bar-p", L("bar", 39.05), 1.5, .3))

# ------------------------------------------------------------------ 09 STATUS
S["status"] = dict(css=r"""
#status-card { left:110px; top:420px; width:860px; height:760px; }
#status-l { top:470px; font:900 30px "Inter"; line-height:1; letter-spacing:7px; color:#8a93ad; }
#status-svg { position:absolute; left:340px; top:560px; overflow:visible; }
#status-q { top:640px; font:900 220px "Inter"; line-height:1; }
#status-p { top:1010px; }
#status-note { top:1210px; }
""", html=f"""<div class="kick">BERSATU DALAM PN</div>
<div class="glass" id="status-card"></div><div class="c" id="status-l">STATUS KEAHLIAN</div>
<svg id="status-svg" width="400" height="400" viewBox="0 0 400 400">
 <circle cx="200" cy="200" r="170" fill="none" stroke="#1a2240" stroke-width="26"/>
 <circle id="status-arc" cx="200" cy="200" r="170" fill="none" stroke="{BLUE}" stroke-width="26" pathLength="100" stroke-dasharray="88 100" stroke-dashoffset="88" transform="rotate(-90 200 200)" style="filter:drop-shadow(0 0 18px {BLUE})"/>
 <circle id="status-gap" cx="200" cy="200" r="170" fill="none" stroke="{RED}" stroke-width="26" pathLength="100" stroke-dasharray="12 100" stroke-dashoffset="-88" transform="rotate(-90 200 200)" opacity="0"/>
</svg>
<div class="c" id="status-q">?</div>
<div class="c" id="status-p"><span class="pill pr">BELUM MUKTAMAD</span></div>
<div class="note" id="status-note">Bersatu masih parti komponen PN · sumber: FMT, Malaysiakini</div>""",
js=rise("#status-card", 0.0, 60, .45) + 'tl.fromTo("#status-l",{opacity:0},{opacity:1,duration:.3},0.2);\n'
   + f'tl.to("#status-arc",{{strokeDashoffset:0,duration:1.4,ease:"power2.out"}},{L("status", 40.7)});\n'
   + f'tl.to("#status-gap",{{opacity:1,duration:.2}},{L("status", 42.1)});\n'
   + hide("#status-q") + pop("#status-q", L("status", 41.0), 1.6, .32)
   + hide("#status-p") + pop("#status-p", L("status", 43.2), 1.5, .3)
   + f'tl.to("#status-gap",{{opacity:.35,duration:.25,yoyo:true,repeat:3,ease:"sine.inOut"}},{L("status", 43.0)});\n'
   + 'tl.fromTo("#status-note",{opacity:0},{opacity:1,duration:.3},1.0);\n')

# ------------------------------------------------------------------ 10 PILIH (ending)
S["pilih"] = dict(css=r"""
#pilih-a .glass { border-color:rgba(91,140,255,.6); box-shadow:0 0 60px rgba(47,107,255,.25); }
#pilih-b .glass { border-color:rgba(229,72,77,.7); box-shadow:0 0 70px rgba(229,72,77,.3); }
#root .ab { position:absolute; left:110px; width:110px; height:110px; border-radius:50%; box-shadow:0 0 0 5px #fff; font:900 60px "Inter"; line-height:110px; text-align:center; }
#root .at { position:absolute; left:260px; font:900 70px "Inter"; line-height:1.05; letter-spacing:-1px; }
#pilih-end { top:1210px; }
""", html='<div class="kick">PERSOALANNYA…</div>'
    f'<div id="pilih-a" style="position:absolute;inset:0"><div class="glass" style="left:60px;top:400px;width:960px;height:270px"></div>'
    f'<div class="ab" style="top:450px;background:{BLUE}">A</div><div class="at" style="top:452px">ROMBAKAN<br>BIASA?</div></div>'
    f'<div id="pilih-b" style="position:absolute;inset:0"><div class="glass" style="left:60px;top:710px;width:960px;height:400px"></div>'
    f'<div class="ab" style="top:760px;background:{RED}">B</div><div class="at" style="top:762px">JALAN<br>KELUAR?</div>'
    f'<div id="pilih-exit" style="position:absolute;left:110px;top:990px;font:900 30px Inter;line-height:1;letter-spacing:6px;color:{RED}">EXIT</div>'
    f'<svg style="position:absolute;left:250px;top:960px;overflow:visible" width="700" height="110" viewBox="0 0 700 110">'
    f'<path id="pilih-line" d="M10 55H620" stroke="{RED}" stroke-width="14" stroke-linecap="round" stroke-dasharray="40 26" />'
    f'<path id="pilih-head" d="M590 15L660 55L590 95" fill="none" stroke="{RED}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/></svg></div>'
    + portrait("pilih-por", "muhyiddin", 700, 760, 200, ring=RED, glow=False)
    + '<div class="c" id="pilih-end"><span class="pill pw">KAU RASA A ATAU B? KOMEN ↓</span></div>',
js=hide("#pilih-a") + rise("#pilih-a", L("pilih", 46.7), 60, .45)
   + 'tl.fromTo("#pilih-a",{scale:1},{scale:1.03,duration:.2,yoyo:true,repeat:1},' + str(L("pilih", 47.3)) + ');\n'
   + hide("#pilih-b") + rise("#pilih-b", L("pilih", 49.95), 60, .45)
   + 'tl.fromTo("#pilih-line",{strokeDashoffset:0},{strokeDashoffset:-264,duration:3.6,ease:"none"},' + str(L("pilih", 50.3)) + ');\n'
   + hide("#pilih-por") + pop("#pilih-por", L("pilih", 51.05), 1.5, .3)
   + f'tl.to("#pilih-por",{{x:60,duration:.5,ease:"power2.in"}},{L("pilih", 51.9)});\n'
   + f'tl.fromTo("#pilih-head",{{x:0}},{{x:16,duration:.3,yoyo:true,repeat:5,ease:"sine.inOut"}},{L("pilih", 50.4)});\n'
   + hide("#pilih-end") + pop("#pilih-end", L("pilih", 52.5), 1.5, .35)
   + f'tl.fromTo("#pilih-end",{{scale:1}},{{scale:1.06,duration:.45,yoyo:true,repeat:1,ease:"sine.inOut"}},{L("pilih", 52.95)});\n')

# ------------------------------------------------------------------ scene wrapper
def scene_file(sid, dur, d):
    last = sid == SCENES[-1][0]; first = sid == SCENES[0][0]
    cam = ('' if first else f'tl.fromTo("#{sid}-cam",{{opacity:0,y:40,scale:.985}},{{opacity:1,y:0,scale:1,duration:.28,ease:"power2.out"}},0);\n') + \
          f'tl.to("#{sid}-cam",{{scale:1.035,duration:{dur-0.3:.2f},ease:"none"}},0.28);\n'
    if not last:
        cam += f'tl.to("#{sid}-cam",{{opacity:0,duration:.16}},{dur-0.17:.3f});\n'
    return f"""<template>
<style>{BASE_CSS}{d['css']}</style>
<div id="root" data-composition-id="{sid}" data-width="1080" data-height="1920" data-start="0" data-duration="{dur:.2f}">
<div class="cam" id="{sid}-cam" data-layout-allow-overlap>
{d['html']}
</div>
</div>
<script>
(function(){{
const tl = gsap.timeline({{ paused: true }});
{cam}{d['js']}
window.__timelines["{sid}"] = tl;
}})();
</script>
</template>
"""

# ------------------------------------------------------------------ CAPTIONS (one centred line)
words = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
words = words.get("words", words) if isinstance(words, dict) else words
raw = [dict(text=w["text"].strip(), start=w["start"], end=w["end"]) for w in words]
FIX = {"bersatu": "Bersatu", "bersatu?": "Bersatu?", "bersatu.": "Bersatu.", "perikatan": "Perikatan", "nasional.": "Nasional.",
       "pengurus": "pengerusi", "IPN": "PN", "wilayah": "Wilayah", "perseketuan,": "Persekutuan,", "perseketuan.": "Persekutuan.",
       "Razi": "Radzi", "Zainuddin!": "Zainudin!", "pas": "PAS", "pengurusi,": "pengerusi,", "wawasan": "Wawasan",
       "gerakan": "Gerakan", "dimuktamatkan,": "dimuktamadkan,", "Muhidin": "Muhyiddin"}
W_ = [dict(text=FIX.get(w["text"], w["text"]), start=w["start"], end=w["end"]) for w in raw]
KEY_RED = {"Kosong!", "digugurkan", "serentak.", "kehilangan", "dipecat", "Bersatu?", "Satu", "pun", "tak", "ada.", "belum", "dimuktamadkan,",
           "jalan", "keluar"}
KEY_BLUE = {"menerajui", "13", "4", "Hamzah", "Zainudin!", "PAS", "8", "Wawasan", "3.", "rombakan", "biasa,", "Muhyiddin"}
def color(t): return RED if t in KEY_RED else BLUE2 if t in KEY_BLUE else None
MAXC = 30
def ln(ws): return len(" ".join(x["text"] for x in ws))
NOBREAK = {("ambil", "alih"), ("jalan", "keluar"), ("pengerusi", "PN"), ("Wilayah", "Persekutuan,"), ("Wilayah", "Persekutuan.")}
def split_bal(ws):
    if ln(ws) <= MAXC or len(ws) == 1: return [ws]
    best = min(range(1, len(ws)), key=lambda k: max(ln(ws[:k]), ln(ws[k:])) + (40 if (ws[k-1]["text"], ws[k]["text"]) in NOBREAK else 0) + (8 if ws[k-1]["text"].lower() in ("di", "ke", "dan", "yang", "kat", "untuk", "daripada", "kepada") else 0))
    return split_bal(ws[:best]) + split_bal(ws[best:])
sents, cur = [], []
for j, w in enumerate(W_):
    cur.append(w); nxt = W_[j+1] if j + 1 < len(W_) else None
    if nxt is None or re.search(r"[.?!…]$", w["text"]) or nxt["start"] - w["end"] > 0.35:
        sents.append(cur); cur = []
groups = []
for snt in sents:
    if ln(snt) <= MAXC: groups.append(snt); continue
    clauses, c = [], []
    for w in snt:
        c.append(w)
        if w["text"].endswith(","): clauses.append(c); c = []
    if c: clauses.append(c)
    pack = []
    for cl in clauses:
        if pack and ln(pack + cl) <= MAXC: pack = pack + cl
        else:
            if pack: groups.extend(split_bal(pack))
            pack = cl
    if pack: groups.extend(split_bal(pack))
# hand-picked line breaks where the balancer splits a phrase
OVERRIDE = {"daripada 13 jawatan pengerusi PN negeri dan Wilayah Persekutuan,": ["daripada 13 jawatan", "pengerusi PN negeri", "dan Wilayah Persekutuan,"],
            "untuk menunjukkan jalan keluar kepada Muhyiddin dan Bersatu?": ["untuk menunjukkan", "jalan keluar kepada Muhyiddin", "dan Bersatu?"]}
gtxt = lambda g: " ".join(w["text"] for w in g)
for key, lines in OVERRIDE.items():
    for a in range(len(groups)):
        for b in range(a + 1, len(groups) + 1):
            if " ".join(gtxt(g) for g in groups[a:b]) == key:
                flat = [w for g in groups[a:b] for w in g]; new = []
                for line in lines:
                    n = len(line.split()); new.append(flat[:n]); flat = flat[n:]
                groups[a:b] = new; break
        else: continue
        break
cap_html, cap_js = [], []
for gi, g in enumerate(groups):
    g0 = max(0.05, g[0]["start"] - 0.06)
    nxt0 = groups[gi+1][0]["start"] - 0.06 if gi + 1 < len(groups) else TOTAL - 0.05
    g1 = min(g[-1]["end"] + 0.6, nxt0)
    spans = "".join(f'<span class="w" id="cap-{gi}-{wi}">{w["text"]}{" " if wi + 1 < len(g) else ""}</span>' for wi, w in enumerate(g))
    cap_html.append(f'<div class="grp" id="cap-{gi}">{spans}</div>')
    js = [f'tl.set("#cap-{gi}",{{opacity:0}},0);',
          f'tl.fromTo("#cap-{gi}",{{opacity:0,y:14}},{{opacity:1,y:0,duration:.14,ease:"power2.out"}},{g0:.3f});']
    for wi, w in enumerate(g):
        c = color(w["text"]) or "#ffffff"
        js.append(f'tl.fromTo("#cap-{gi}-{wi}",{{color:"rgba(255,255,255,.36)"}},{{color:"{c}",duration:.08}},{max(g0, w["start"] - 0.03):.3f});')
    js.append(f'tl.to("#cap-{gi}",{{opacity:0,duration:.1}},{g1 - 0.1:.3f});')
    cap_js.append("".join(js))
CAP = f"""<template>
<style>
#root {{ position:absolute; inset:0; }}
#root .grp {{ position:absolute; left:80px; right:80px; top:1452px; text-align:center; font:700 50px "Inter"; line-height:1.2; color:#fff; letter-spacing:-.3px; text-shadow:0 4px 24px rgba(0,0,0,.8); }}
#root .w {{ color:rgba(255,255,255,.36); white-space:pre; }}
</style>
<div id="root" data-composition-id="captions" data-width="1080" data-height="1920" data-start="0" data-duration="{TOTAL}">
{chr(10).join(cap_html)}
</div>
<script>
(function(){{
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(cap_js)}
window.__timelines["captions"] = tl;
}})();
</script>
</template>
"""

# ------------------------------------------------------------------ INDEX
hosts = "\n".join(
    f'  <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{st}" data-duration="{du:.2f}" '
    f'data-track-index="2" data-track-kind="graphics" data-width="1080" data-height="1920"></div>' for sid, st, du in SCENES)
INDEX = f"""<!doctype html>
<html lang="ms">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="assets/lib/gsap.min.js"></script>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:#030407; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; font-family:"Inter",sans-serif; }}
#bg {{ position:absolute; inset:0; background:radial-gradient(ellipse 120% 60% at 50% 0%,#0f1a3a 0,#070a14 50%,#030407 100%); }}
#grid {{ position:absolute; inset:0; background-image:linear-gradient(rgba(255,255,255,.03) 2px,transparent 2px),linear-gradient(90deg,rgba(255,255,255,.03) 2px,transparent 2px); background-size:54px 54px; }}
.blob {{ position:absolute; width:1100px; height:1100px; border-radius:50%; }}
#b-blue {{ left:-240px; top:200px; background:radial-gradient(circle,rgba(47,107,255,.38),transparent 62%); }}
#b-red {{ left:300px; top:700px; background:radial-gradient(circle,rgba(201,60,69,.42),transparent 62%); opacity:0; }}
#vig {{ position:absolute; inset:0; background:radial-gradient(ellipse 80% 62% at 50% 45%,transparent 55%,rgba(0,0,0,.6)); z-index:20; }}
#topbar {{ position:absolute; left:64px; top:236px; font:900 28px "Inter"; line-height:1; letter-spacing:5px; color:#8a93ad; z-index:12; }}
#topbar i {{ display:inline-block; width:14px; height:14px; border-radius:50%; background:#e5484d; margin-right:14px; vertical-align:2px; }}
.clk {{ position:absolute; right:56px; top:220px; font:900 28px "Inter"; line-height:1; letter-spacing:2px; color:#fff; padding:14px 22px; border-radius:60px; z-index:12; white-space:nowrap; }}
.clk i {{ display:inline-block; width:12px; height:12px; border-radius:50%; margin-right:10px; vertical-align:2px; }}
#clk-a {{ background:rgba(47,107,255,.16); border:2px solid rgba(91,140,255,.65); }} #clk-a i {{ background:#5b8cff; }}
#clk-b {{ background:rgba(229,72,77,.18); border:2px solid rgba(229,72,77,.75); opacity:0; }} #clk-b i {{ background:#e5484d; }}
#captions {{ z-index:15; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920" data-fps="30">
  <div id="bg" data-layout-ignore></div>
  <div id="grid" data-layout-ignore></div>
  <div class="blob" id="b-blue" data-layout-ignore></div>
  <div class="blob" id="b-red" data-layout-ignore></div>
  <div id="topbar"><i></i>PN 2026 · ISU SEMASA</div>
  <div class="clk" id="clk-a"><i></i>13 JAWATAN</div>
  <div class="clk" id="clk-b"><i></i>BERSATU 0/13</div>
{hosts}
  <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}" data-track-index="3" data-track-kind="captions" data-width="1080" data-height="1920"></div>
  <div id="vig" data-layout-ignore></div>
  <audio id="vo" class="clip" src="assets/voiceover.mp3" data-start="0" data-duration="{VO_LEN}" data-track-index="4" data-volume="1"></audio>
  <audio id="sfx" class="clip" src="assets/sfx.wav" data-start="0" data-duration="{TOTAL}" data-track-index="5" data-volume="0.5"></audio>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#b-blue",{{x:0,y:0}},{{x:260,y:-120,duration:{TOTAL/4:.2f},yoyo:true,repeat:3,ease:"sine.inOut"}},0);
tl.fromTo("#b-red",{{x:0,y:0}},{{x:-220,y:160,duration:{TOTAL/4:.2f},yoyo:true,repeat:3,ease:"sine.inOut"}},0);
// red follows the story: kosong, the drops, "dipecat", "satu pun tak ada", "jalan keluar"
tl.to("#b-red",{{opacity:.9,duration:.25}},9.6);
tl.to("#b-blue",{{opacity:.3,duration:.25}},9.6);
tl.to("#b-red",{{opacity:.5,duration:.5}},10.6);
tl.to("#b-blue",{{opacity:1,duration:.5}},10.6);
tl.to("#b-red",{{opacity:0,duration:.4}},23.75);
tl.to("#b-red",{{opacity:.5,duration:.4}},29.4);
tl.to("#b-red",{{opacity:0,duration:.5}},31.3);
tl.to("#b-red",{{opacity:.85,duration:.3}},38.3);
tl.to("#b-red",{{opacity:0,duration:.5}},40.2);
tl.to("#b-red",{{opacity:.6,duration:.8}},50.0);
// top-right pill: "13 JAWATAN" until "Kosong!", then "BERSATU 0/13" to the end
tl.set("#clk-a",{{opacity:1,scale:1}},0);
tl.set("#clk-b",{{opacity:0,scale:1}},0);
tl.to("#clk-a",{{scale:1.2,duration:.16,yoyo:true,repeat:1}},4.3);
tl.to("#clk-a",{{opacity:0,duration:.1}},9.6);
tl.fromTo("#clk-b",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.2)"}},9.65);
tl.to("#clk-b",{{scale:1.2,duration:.16,yoyo:true,repeat:1}},39.0);
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""

os.makedirs(os.path.join(ROOT, "compositions"), exist_ok=True)
for sid, st, du in SCENES:
    open(os.path.join(ROOT, "compositions", f"{sid}.html"), "w").write(scene_file(sid, du, S[sid]))
open(os.path.join(ROOT, "compositions", "captions.html"), "w").write(CAP)
open(os.path.join(ROOT, "index.html"), "w").write(INDEX)
print("groups:", len(groups)); print(" | ".join(gtxt(g) for g in groups))

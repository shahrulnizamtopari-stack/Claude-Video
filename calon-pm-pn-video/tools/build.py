#!/usr/bin/env python3
"""Build index.html + compositions/*.html for calon-pm-pn-video ("PILIH CALON · PN", character-select look).

All beat times are absolute VO times from assets/transcript.json; each scene converts them to local time.
Also writes assets/sfx_events.json for tools/make_sfx.py.
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO_DUR = 112.67
TOTAL = 115.0
SCENES = [  # id, start, end
    ("hook", 0.0, 16.6), ("pas", 16.6, 19.25), ("samsuri", 19.25, 33.1), ("hadi", 33.1, 46.9),
    ("tuanibrahim", 46.9, 62.6), ("hamzah", 62.6, 76.85), ("sanusi", 76.85, 92.8), ("twist", 92.8, 108.95),
    ("cta", 108.95, TOTAL),
]
START = {s: a for s, a, _ in SCENES}
SFX = []  # (kind, abs time)
def sfx(kind, t): SFX.append((kind, round(t, 3)))


GOLD, CYAN, RED, BLUE = "#ffc83d", "#4fd8ff", "#ff2d55", "#2f7bff"
PH = "assets/photos/"

BASE_CSS = r"""
#root { position:absolute; inset:0; color:#f4f6ff; font-family:"Inter",sans-serif; }
#root .hud { position:absolute; left:64px; right:64px; top:196px; height:36px; font:700 28px "JetBrains Mono",monospace; letter-spacing:3px; color:#7c86a8; }
#root .hud .l { position:absolute; left:0; top:0; }
#root .hud .r { position:absolute; right:0; top:0; color:#ffc83d; }
#root .k { font-family:"Inter",sans-serif; font-weight:900; font-style:italic; text-transform:uppercase; letter-spacing:-3px; line-height:.9; }
#root .mono { font-family:"JetBrains Mono",monospace; font-weight:700; }
#root .ph { position:absolute; left:0; right:0; bottom:830px; height:720px; }
#root .ph img { position:absolute; left:50%; bottom:0; height:100%; margin-left:-50%; width:100%; object-fit:contain; object-position:50% 100%; }
#root .num { position:absolute; right:40px; top:300px; font:900 italic 420px "Inter"; color:transparent; -webkit-text-stroke:5px rgba(255,255,255,.16); line-height:.8; letter-spacing:-10px; }
#root .plate { position:absolute; left:40px; right:120px; top:1030px; height:235px; }
#root .plate .sk { position:absolute; inset:0; background:linear-gradient(90deg,rgba(10,13,31,.97),rgba(10,13,31,.78)); border-left:14px solid #4fd8ff; transform:skewX(-8deg); }
#root .plate .in { position:absolute; left:46px; right:30px; top:22px; }
#root .plate .nm { font-size:92px; }
#root .plate .role { font:700 28px "JetBrains Mono"; letter-spacing:2px; color:#ffc83d; margin-top:12px; white-space:nowrap; }
#root .stat { position:relative; height:34px; margin-top:12px; font:700 28px "JetBrains Mono"; color:#9aa3c4; }
#root .stat .lb { position:absolute; left:0; top:0; width:250px; }
#root .stat .bar { position:absolute; left:255px; right:10px; top:6px; height:22px; background:#1b2140; }
#root .stat .bar .mk { position:absolute; top:-8px; bottom:-8px; width:5px; margin-left:-2px; background:#fff; box-shadow:0 0 10px #fff; }
#root .stat .bar i { position:absolute; left:0; top:0; bottom:0; display:block; transform-origin:0 50%; }
#root .tapi { position:absolute; left:40px; right:120px; top:1290px; }
#root .tapi .bg { position:absolute; inset:0; background:#ff2d55; transform:rotate(-3deg); box-shadow:0 20px 70px rgba(255,45,85,.5); }
#root .tapi .tx { position:relative; padding:16px 26px 24px 34px; transform:rotate(-3deg); }
#root .tapi .t { font:900 italic 32px "Inter"; letter-spacing:6px; color:#ffffff; }
#root .tapi .m { font:900 italic 52px "Inter"; text-transform:uppercase; line-height:1; margin-top:6px; letter-spacing:-1.5px; }
#root .tapi .s { font:700 28px "JetBrains Mono"; margin-top:8px; color:#fff; }
#root .stamp { position:absolute; font:900 70px "Inter"; letter-spacing:6px; color:#ff2d55; border:10px solid #ff2d55; padding:14px 30px; border-radius:16px; background:rgba(10,6,12,.55); white-space:nowrap; }
#root .chip { position:absolute; font:700 30px "JetBrains Mono"; letter-spacing:2px; padding:12px 20px; border:3px solid currentColor; background:rgba(10,13,31,.85); white-space:nowrap; }
"""

S = {}

def local(sid, t): return round(t - START[sid], 3)

# ---------------------------------------------------------------- generic candidate card
def card(sid, n, img, name, role, stats, tapi_t, tapi_m, tapi_s="", tapi_lbl="TAPI…", tapi_col=RED, tapi_fg="#ffffff", left_in=False, plate_col=CYAN, extra_html="", extra_js="", name_size=92, ph_h=720, beats=None):
    b = beats
    L = lambda t: local(sid, t)
    if b.get("tapi_shadow") is None and tapi_col == GOLD: pass
    stat_html = "".join(
        f'<div class="stat" id="{sid}-st{i}"><span class="lb">{st[0]}</span><span class="bar"><i id="{sid}-b{i}" style="width:{st[1]}%;background:{st[2]}"></i>'
        + (f'<b class="mk" style="left:{st[4]}%"></b>' if len(st) > 4 else '') + '</span></div>'
        for i, st in enumerate(stats))
    html = f"""
<div class="hud"><span class="l">CALON 0{n} · {b['hudl']}</span><span class="r" id="{sid}-hr">{b['hudr']}</span></div>
<div class="num" id="{sid}-num" data-layout-ignore>0{n}</div>
<div class="ph" id="{sid}-ph" style="height:{ph_h}px" data-layout-allow-overlap><img id="{sid}-img" src="{PH}{img}-cut.png" alt="">{b.get('ph_extra','')}</div>
<div class="plate" id="{sid}-plate" data-layout-allow-overlap><div class="sk" style="border-color:{plate_col}"></div><div class="in">
 <div class="k nm" style="font-size:{name_size}px">{name}</div><div class="role" id="{sid}-role">{role}</div>
 <div id="{sid}-stats">{stat_html}</div>{b.get('plate_extra','')}</div></div>
<div class="tapi" id="{sid}-tapi" data-layout-allow-overlap><div class="bg" style="background:{tapi_col}"></div><div class="tx" style="color:{tapi_fg}"><div class="t" style="color:{tapi_fg}">{tapi_lbl}</div><div class="m">{tapi_m}</div><div class="s" id="{sid}-ts" style="color:{tapi_fg}">{tapi_s}</div></div></div>
{extra_html}
"""
    dx = -900 if left_in else 900
    js = [
        f'tl.fromTo("#{sid}-num",{{opacity:0,x:120}},{{opacity:1,x:0,duration:.5,ease:"power3.out"}},0.05);',
        f'tl.fromTo("#{sid}-ph",{{x:{dx},opacity:0}},{{x:0,opacity:1,duration:.45,ease:"power4.out"}},0.0);',
        f'tl.fromTo("#{sid}-ph",{{scale:1}},{{scale:1.05,duration:{SCENES[[s for s,_,_ in SCENES].index(sid)][2]-START[sid]:.2f},ease:"none"}},0.45);',
        f'tl.fromTo("#{sid}-plate",{{x:-1000}},{{x:0,duration:.4,ease:"power4.out"}},{L(b["name"])-0.05});',
    ]
    sfx("whoosh", START[sid]); sfx("slam", b["name"] - 0.05)
    for i, (lb, v, c, t, *_) in enumerate(stats):
        js.append(f'tl.fromTo("#{sid}-st{i}",{{opacity:0}},{{opacity:1,duration:.15}},{L(b["name"])+0.25});')
        js.append(f'tl.fromTo("#{sid}-b{i}",{{scaleX:0}},{{scaleX:1,duration:{0.5 if v > 20 else 0.25},ease:"power2.out"}},{L(t)});')
        sfx("fill" if v > 20 else "error", t)
    js.append(f'tl.fromTo("#{sid}-tapi",{{opacity:0,scale:1.4}},{{opacity:1,scale:1,duration:.22,ease:"power4.out"}},{L(tapi_t)});')
    js.append(f'tl.to("#{sid}-tapi",{{x:12,duration:.04,yoyo:true,repeat:5,ease:"none"}},{L(tapi_t)+0.2});')
    sfx("impact", tapi_t)
    js.append(extra_js)
    return dict(css="", html=html, js="\n".join(js))


GREEN = "#2ecc71"

# ---------------------------------------------------------------- 1 HOOK (roster, then Bersatu cracks)
ROSTER = ["samsuri", "hadi", "tuanibrahim", "hamzah", "sanusi"]
slots = "".join(
    f'<div class="slot" id="hook-s{i}" style="left:{i*196}px"><div class="sk"></div><img src="{PH}{k}-sil.png" alt=""><span class="n">0{i+1}</span></div>'
    for i, k in enumerate(ROSTER))
bcard = ('<div class="bc"><div class="k bt">BERSATU</div><div class="mono bs">PENGASAS PN · 2020</div></div>')
S["hook"] = dict(css=r"""
#hook-pick { position:absolute; left:0; right:0; top:440px; text-align:center; font:700 38px "JetBrains Mono"; letter-spacing:14px; color:#4fd8ff; }
#hook-t { position:absolute; left:0; right:0; top:500px; text-align:center; font-size:250px; letter-spacing:-8px; }
#hook-sub { position:absolute; left:0; right:0; top:760px; text-align:center; font-size:68px; color:#ffc83d; letter-spacing:-1px; }
#hook-ro { position:absolute; left:60px; width:960px; top:960px; height:250px; }
#root .slot { position:absolute; top:0; width:180px; height:250px; overflow:hidden; }
#root .slot .sk { position:absolute; inset:0; border:5px solid #2b3466; background:#11163a; transform:skewX(-8deg); }
#root .slot img { position:absolute; left:-20px; top:22px; width:220px; height:300px; object-fit:cover; object-position:50% 0; }
#root .slot .n { position:absolute; left:14px; bottom:8px; font:900 italic 40px "Inter"; }
#hook-b { position:absolute; left:110px; width:860px; top:420px; height:330px; }
#hook-b .half { position:absolute; inset:0; }
#hook-bl { clip-path:polygon(0 0,52% 0,46% 30%,55% 55%,47% 78%,51% 100%,0 100%); }
#hook-br { clip-path:polygon(52% 0,100% 0,100% 100%,51% 100%,47% 78%,55% 55%,46% 30%); }
#root .bc { position:absolute; inset:0; background:#11163a; border:8px solid #ff2d55; }
#root .bc .bt { position:absolute; left:0; right:0; top:60px; text-align:center; font-size:170px; color:#ff2d55; }
#root .bc .bs { position:absolute; left:0; right:0; top:240px; text-align:center; font-size:30px; letter-spacing:4px; color:#9aa3c4; }
#hook-gone { position:absolute; left:0; right:0; top:800px; text-align:center; font-size:150px; color:#ff2d55; text-shadow:0 0 60px rgba(255,45,85,.6); }
#hook-c1 { left:60px; top:1000px; color:#ff2d55; }
#hook-c1b { left:60px; top:1090px; color:#9aa3c4; font-size:28px; }
#hook-c2 { left:60px; top:1210px; color:#4fd8ff; }
#hook-c3 { left:60px; top:1300px; color:#ffc83d; }
""", html=f"""
<div class="hud"><span class="l">PRU16 · MOD: CALON PM</span><span class="r" id="hook-hr">PN</span></div>
<div id="hook-pick">— PILIH —</div>
<div class="k" id="hook-t">CALON</div>
<div class="k" id="hook-sub">PERDANA MENTERI · PN</div>
<div id="hook-ro">{slots}</div>
<div id="hook-b" data-layout-allow-overlap><div class="half" id="hook-bl">{bcard}</div><div class="half" id="hook-br">{bcard}</div></div>
<div class="k" id="hook-gone" data-layout-allow-overlap>DAH TAK ADA</div>
<div class="chip" id="hook-c1">PAS: “TERKELUAR AUTOMATIK”</div>
<div class="chip" id="hook-c1b">BERSATU PERTIKAI</div>
<div class="chip" id="hook-c2">29.10.2026 · BERSATU TANDATANGAN CSA</div>
<div class="chip" id="hook-c3">→ SOKONG KERAJAAN ANWAR</div>
""", js="")
hj = ['tl.fromTo("#hook-t",{opacity:0,scale:1.6},{opacity:1,scale:1,duration:.3,ease:"power4.out"},0.1);',
      'tl.fromTo("#hook-pick",{opacity:0,y:-20},{opacity:1,y:0,duration:.3},0.3);',
      'tl.fromTo("#hook-sub",{opacity:0,y:30},{opacity:1,y:0,duration:.35,ease:"power3.out"},1.95);',
      # 4.69 "Tapi tunggu dulu" -> roster shakes; 5.5 title out, Bersatu card in
      'tl.to("#hook-ro",{x:14,duration:.04,yoyo:true,repeat:7,ease:"none"},4.69);',
      'tl.to(["#hook-t","#hook-pick","#hook-sub"],{opacity:0,y:-40,duration:.25},5.35);',
      'tl.to("#hook-ro",{y:-560,scale:.8,opacity:.35,duration:.4,ease:"power3.inOut"},5.35);',
      'tl.to("#hook-ro",{opacity:0,duration:.25},6.6);',
      'tl.fromTo("#hook-b",{opacity:0,scale:1.3},{opacity:1,scale:1,duration:.3,ease:"power4.out"},5.55);',
      # 9.15 "dah tak ada" -> crack and fall
      'tl.to("#hook-bl",{x:-40,rotation:-7,duration:.15,ease:"power4.out"},9.15);',
      'tl.to("#hook-br",{x:40,rotation:8,duration:.15,ease:"power4.out"},9.15);',
      'tl.to("#hook-bl",{y:1300,rotation:-28,opacity:0,duration:.8,ease:"power2.in"},9.45);',
      'tl.to("#hook-br",{y:1300,rotation:30,opacity:0,duration:.8,ease:"power2.in"},9.5);',
      'tl.fromTo("#hook-gone",{opacity:0,scale:1.6},{opacity:1,scale:1,duration:.2,ease:"power4.out"},9.2);',
            'tl.fromTo("#hook-c1",{opacity:0,x:-60},{opacity:1,x:0,duration:.2},10.71);',
      'tl.fromTo("#hook-c1b",{opacity:0,x:-60},{opacity:1,x:0,duration:.2},11.4);',
      'tl.fromTo("#hook-c2",{opacity:0,x:-60},{opacity:1,x:0,duration:.2},13.2);',
      'tl.fromTo("#hook-c3",{opacity:0,x:-60},{opacity:1,x:0,duration:.2},15.0);']
sfx("slam", 0.1); sfx("whoosh", 1.9); sfx("impact_s", 4.69); sfx("whoosh", 5.4); sfx("slam", 5.57)
sfx("glitch", 9.1); sfx("impact", 9.15); sfx("stamp", 9.2)
for t in (10.71, 11.4, 13.2, 15.0): sfx("blip", t)
for i in range(5):
    t = 3.57 + i * 0.14
    hj.append(f'tl.fromTo("#hook-s{i}",{{opacity:0,y:60}},{{opacity:.3,y:0,duration:.4,ease:"power2.out"}},{0.5+i*0.08:.2f});')
    hj.append(f'tl.to("#hook-s{i}",{{opacity:1,duration:.08}},{t:.2f});')
    hj.append(f'tl.fromTo("#hook-s{i} img",{{scale:1.15}},{{scale:1,duration:.25,ease:"back.out(2)"}},{t:.2f});')
    sfx("blip", t)
S["hook"]["js"] = "\n".join(hj)

# ---------------------------------------------------------------- 2 PAS PEGANG STERENG
spokes = "".join(f'<line x1="200" y1="200" x2="{200+150*__import__("math").cos(a):.0f}" y2="{200+150*__import__("math").sin(a):.0f}" stroke="#2ecc71" stroke-width="26" stroke-linecap="round"/>' for a in (1.5708, 3.665, 5.76))
S["pas"] = dict(css=r"""
#pas-l { position:absolute; left:0; right:0; top:420px; text-align:center; font:700 40px "JetBrains Mono"; letter-spacing:10px; color:#9aa3c4; }
#pas-n { position:absolute; left:0; right:0; top:480px; text-align:center; font-size:330px; color:#2ecc71; letter-spacing:-10px; text-shadow:0 0 80px rgba(46,204,113,.5); }
#pas-w { position:absolute; left:340px; top:840px; width:400px; height:400px; }
#pas-s { position:absolute; left:0; right:0; top:1280px; text-align:center; font-size:96px; }
""", html=f"""
<div class="hud"><span class="l">PN · HARI INI</span><span class="r">PENGERUSI: PAS</span></div>
<div id="pas-l">PENGERUSI PN</div>
<div class="k" id="pas-n">PAS</div>
<div id="pas-w"><svg width="400" height="400" viewBox="0 0 400 400"><circle cx="200" cy="200" r="170" fill="none" stroke="#2ecc71" stroke-width="34"/>{spokes}<circle cx="200" cy="200" r="46" fill="#2ecc71"/></svg></div>
<div class="k" id="pas-s">PEGANG STERENG</div>
""", js="")
L = lambda t: local("pas", t)
S["pas"]["js"] = "\n".join([
    'tl.fromTo("#pas-l",{opacity:0},{opacity:1,duration:.2},0.05);',
    f'tl.fromTo("#pas-n",{{opacity:0,scale:1.7}},{{opacity:1,scale:1,duration:.25,ease:"power4.out"}},{L(17.6)});',
    'tl.fromTo("#pas-w",{opacity:0,scale:.6},{opacity:1,scale:1,duration:.3,ease:"back.out(2)"},0.2);',
    f'tl.to("#pas-w",{{rotation:-35,duration:.35,ease:"power2.inOut"}},{L(18.16)});',
    f'tl.to("#pas-w",{{rotation:20,duration:.4,ease:"power2.inOut"}},{L(18.6)});',
    f'tl.fromTo("#pas-s",{{opacity:0,y:40}},{{opacity:1,y:0,duration:.25,ease:"power3.out"}},{L(18.16)});',
])
sfx("whoosh", 16.6); sfx("slam", 17.6); sfx("whoosh_s", 18.16)

# ---------------------------------------------------------------- 3 SAMSURI
L = lambda t: local("samsuri", t)
S["samsuri"] = card("samsuri", 1, "samsuri", "AHMAD SAMSURI", "“DR SAM” · MB TERENGGANU · PENGERUSI PN",
    [("JAWATAN", 90, CYAN, 23.64), ("POSTER BOY", 85, GOLD, 25.75)], 26.65,
    "“BELUM FIKIR PUN JADI PM”", tapi_s='<span id="samsuri-s1" style="opacity:0">PENGKRITIK: PENGALAMAN URUS NEGARA?</span>',
    name_size=86,
    beats=dict(hudl="PENGERUSI PN", hudr="▲ POSTER BOY", name=20.36),
    extra_html='<div class="k" id="samsuri-q" style="position:absolute;right:70px;top:430px;font-size:260px;color:#ffc83d;text-shadow:0 0 60px rgba(255,200,61,.6)">?</div>',
    extra_js="\n".join([
      f'tl.fromTo("#samsuri-s1",{{opacity:0}},{{opacity:1,duration:.15}},{L(29.79)});',
      f'tl.fromTo("#samsuri-q",{{opacity:0,scale:1.8}},{{opacity:1,scale:1,duration:.25,ease:"back.out(2)"}},{L(30.92)});',
      f'tl.to("#samsuri-img",{{opacity:.45,duration:.4}},{L(30.92)});',
    ]))
sfx("blip", 29.79); sfx("ping", 30.92)

# ---------------------------------------------------------------- 4 HADI
L = lambda t: local("hadi", t)
S["hadi"] = card("hadi", 2, "hadi", "ABDUL HADI AWANG", "“TOK GURU” · PRESIDEN PAS",
    [("KERUSI PAS", 100, GREEN, 37.52), ("UMUR · 79", 79, RED, 44.57, 70)], 39.17,
    "DIA SENDIRI DAH TOLAK", tapi_s='<span id="hadi-s1" style="opacity:0">“PM KENA SIHAT &amp; BAWAH 70”</span>',
    left_in=True, name_size=82,
    beats=dict(hudl="PRESIDEN PAS", hudr="▲ 49 KERUSI", name=34.07),
    extra_html='<div id="hadi-79" style="position:absolute;left:60px;top:400px;font:900 italic 300px Inter;color:#ff2d55;text-shadow:0 0 70px rgba(255,45,85,.7);letter-spacing:-10px;line-height:1">79</div>'
               '<div class="chip" id="hadi-70" style="left:60px;top:720px;color:#fff">HAD: BAWAH 70</div>',
    extra_js="\n".join([
      f'tl.fromTo("#hadi-s1",{{opacity:0}},{{opacity:1,duration:.15}},{L(40.85)});',
      f'tl.fromTo("#hadi-70",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:.2}},{L(43.17)});',
      f'tl.fromTo("#hadi-79",{{opacity:0,scale:1.5}},{{opacity:1,scale:1,duration:.25,ease:"power4.out"}},{L(46.18)});',
      f'tl.to("#hadi-img",{{opacity:.35,duration:.3}},{L(46.1)});',
    ]))
sfx("blip", 40.85); sfx("blip", 43.17); sfx("count", 46.18)

# ---------------------------------------------------------------- 5 TUAN IBRAHIM (+ dua-dua tolak)
L = lambda t: local("tuanibrahim", t)
duo = "".join(
    f'<div class="du" id="ti-d{i}" style="left:{x}px"><div class="sk"></div><img src="{PH}{k}-cut.png" alt=""><span class="n">{lb}</span>'
    f'<div class="stamp" id="ti-x{i}" style="left:70px;top:200px;font-size:64px">TOLAK</div></div>'
    for i, (k, lb, x) in enumerate((("hadi", "PRESIDEN", 60), ("tuanibrahim", "TIMBALAN", 560))))
S["tuanibrahim"] = card("tuanibrahim", 3, "tuanibrahim", "TUAN IBRAHIM", "TIMB. PRESIDEN PAS",
    [("JAWATAN", 75, CYAN, 49.05), ("PEMUDA PAS", 100, GOLD, 52.77)], 55.01,
    "DIA PUN TOLAK", tapi_s='<span id="tuanibrahim-s1" style="opacity:0">“RAMAI LAGI TOKOH HEBAT”</span>',
    beats=dict(hudl="TIMB. PRESIDEN", hudr="★ PILIHAN #1 PEMUDA", name=47.88),
    extra_html='<div class="chip" id="ti-c1" style="left:60px;top:760px;color:#4fd8ff">BEKAS MENTERI ALAM SEKITAR &amp; AIR</div>'
      f'<div id="ti-duo" data-layout-allow-overlap><div class="mono" id="ti-dt">DUA ORANG PALING ATAS PAS</div>{duo}'
      '<div class="k" id="ti-pk">PELIK KAN?</div></div>',
    extra_js="\n".join([
      f'tl.fromTo("#ti-c1",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:.2}},{L(50.44)});',
      f'tl.fromTo("#tuanibrahim-s1",{{opacity:0}},{{opacity:1,duration:.15}},{L(56.08)});',
      f'tl.to(["#tuanibrahim-ph","#tuanibrahim-plate","#tuanibrahim-tapi","#tuanibrahim-num","#ti-c1"],{{opacity:0,duration:.25}},{L(58.45)});',
      f'tl.fromTo("#ti-duo",{{opacity:0}},{{opacity:1,duration:.2}},{L(58.5)});',
      f'tl.fromTo("#ti-d0",{{x:-500}},{{x:0,duration:.35,ease:"power4.out"}},{L(58.5)});',
      f'tl.fromTo("#ti-d1",{{x:500}},{{x:0,duration:.35,ease:"power4.out"}},{L(58.6)});',
      f'tl.fromTo("#ti-x0",{{opacity:0,scale:1.8,rotation:-12}},{{opacity:1,scale:1,rotation:-12,duration:.2,ease:"power4.out"}},{L(60.35)});',
      f'tl.fromTo("#ti-x1",{{opacity:0,scale:1.8,rotation:-12}},{{opacity:1,scale:1,rotation:-12,duration:.2,ease:"power4.out"}},{L(60.92)});',
      f'tl.fromTo("#ti-pk",{{opacity:0,scale:1.5}},{{opacity:1,scale:1,duration:.25,ease:"back.out(2)"}},{L(61.65)});',
    ]))
S["tuanibrahim"]["css"] = r"""
#ti-duo { position:absolute; inset:0; }
#ti-dt { position:absolute; left:0; right:0; top:420px; text-align:center; font-size:36px; letter-spacing:4px; color:#2ecc71; }
#root .du { position:absolute; top:500px; width:460px; height:620px; overflow:hidden; }
#root .du .sk { position:absolute; inset:0; border:6px solid #2b3466; background:#11163a; transform:skewX(-6deg); }
#root .du img { position:absolute; left:0; top:20px; width:100%; height:700px; object-fit:cover; object-position:50% 0; }
#root .du .n { position:absolute; left:24px; bottom:14px; font:900 italic 48px "Inter"; text-shadow:0 0 12px #000,0 2px 0 #000; }
#ti-pk { position:absolute; left:0; right:0; top:1190px; text-align:center; font-size:140px; color:#ffc83d; text-shadow:0 0 50px rgba(255,200,61,.5); }
"""
sfx("blip", 50.44); sfx("blip", 56.08); sfx("whoosh", 58.5); sfx("stamp", 60.35); sfx("stamp", 60.92); sfx("pop", 61.65)

# ---------------------------------------------------------------- 6 HAMZAH
L = lambda t: local("hamzah", t)
HZ_CSS = "#hamzah-ph { bottom:1140px !important; }"
S["hamzah"] = card("hamzah", 4, "hamzah", "HAMZAH ZAINUDIN", "KETUA PEMBANGKANG",
    [("JAWATAN", 70, CYAN, 65.21)], 74.49,
    "YANG KENA BUANG, DIA YANG BERTAHAN", tapi_lbl="PLOT TWIST…", tapi_col=GOLD, tapi_fg="#0a0d1f",
    name_size=82,
    beats=dict(hudl="KETUA PEMBANGKANG", hudr="", name=63.64),
    ph_h=450,
    extra_html='<div class="chip" id="hz-c1" style="left:60px;top:800px;color:#ff2d55">✕ DIPECAT BERSATU · 02.2026</div>'
               '<div class="chip" id="hz-c2" style="left:60px;top:872px;color:#9aa3c4">⇄ BERSATU KINI DI LUAR PN</div>'
               '<div class="chip" id="hz-c3" style="left:60px;top:944px;color:#2ecc71">+ PARTI WAWASAN NEGARA · DALAM PN</div>'
               '<div class="mono" id="hz-sv" style="position:absolute;right:64px;top:196px;font-size:28px;letter-spacing:3px;color:#ffc83d">↺ SURVIVOR</div>',
    extra_js="\n".join([
      f'tl.fromTo("#hz-c1",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:.2}},{L(67.67)});',
      f'tl.to("#hamzah-ph",{{x:14,duration:.04,yoyo:true,repeat:5,ease:"none"}},{L(67.7)});',
      f'tl.fromTo("#hz-c2",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:.2}},{L(69.83)});',
      f'tl.fromTo("#hz-c3",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:.2}},{L(73.45)});',
      f'tl.fromTo("#hz-sv",{{opacity:0}},{{opacity:1,duration:.15}},{L(75.8)});',
    ]))
S["hamzah"]["css"] = HZ_CSS
sfx("impact_s", 67.67); sfx("blip", 69.83); sfx("unlock", 73.45); sfx("chime", 75.8)

# ---------------------------------------------------------------- 7 SANUSI
L = lambda t: local("sanusi", t)
S["sanusi"] = card("sanusi", 5, "sanusi", "SANUSI MD NOR", "MB KEDAH · PENGARAH PILIHAN RAYA PN",
    [("LANTANG", 100, RED, 83.90), ("PEMINAT", 90, GOLD, 85.25)], 86.61,
    "MULUT LANTANG → MAHKAMAH",
    tapi_s='<span id="sanusi-s1" style="opacity:0">2 PERTUDUHAN HASUTAN</span><span id="sanusi-s2" style="opacity:0"> → KEDUA-DUANYA GUGUR</span>',
    left_in=True, name_size=86,
    beats=dict(hudl="MB KEDAH", hudr="", name=78.21),
    extra_html='<div class="chip" id="sn-c1" style="left:60px;top:760px;color:#2ecc71">DISEBUT PEMUDA PAS</div>'
               '<div class="mono" id="sn-vr" style="position:absolute;right:64px;top:196px;font-size:28px;letter-spacing:3px;color:#ffc83d">🔥 VIRAL</div>'
               '<div id="sn-2" style="position:absolute;left:60px;top:400px;font:900 italic 300px Inter;color:#ff2d55;text-shadow:0 0 70px rgba(255,45,85,.7);letter-spacing:-10px;line-height:1">2</div>'
               '<div class="stamp" id="sn-st" style="left:300px;top:480px;color:#2ecc71;border-color:#2ecc71" data-layout-allow-overlap>GUGUR</div>',
    extra_js="\n".join([
      f'tl.fromTo("#sn-c1",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:.2}},{L(81.85)});',
      f'tl.fromTo("#sn-vr",{{opacity:0,scale:1.5}},{{opacity:1,scale:1,duration:.2}},{L(84.59)});',
      f'tl.to("#sn-c1",{{opacity:0,duration:.2}},{L(88.9)});',
      f'tl.fromTo("#sanusi-s1",{{opacity:0}},{{opacity:1,duration:.15}},{L(89.13)});',
      f'tl.fromTo("#sn-2",{{opacity:0,scale:1.5}},{{opacity:1,scale:1,duration:.25,ease:"power4.out"}},{L(89.13)});',
      f'tl.to("#sanusi-img",{{opacity:.35,duration:.3}},{L(89.1)});',
      f'tl.fromTo("#sanusi-s2",{{opacity:0}},{{opacity:1,duration:.15}},{L(90.81)});',
      f'tl.fromTo("#sn-st",{{opacity:0,scale:1.8,rotation:-10}},{{opacity:1,scale:1,rotation:-10,duration:.2,ease:"power4.out"}},{L(91.74)});',
    ]))
sfx("blip", 81.85); sfx("pop", 84.59); sfx("count", 89.13); sfx("blip", 90.81); sfx("stamp", 91.74)

# ---------------------------------------------------------------- 8 TWIST (court + UMNO)
S["twist"] = dict(css=r"""
#tw-t { position:absolute; left:0; right:0; top:410px; text-align:center; font-size:120px; color:#ff2d55; }
#tw-doc { position:absolute; left:150px; width:780px; top:560px; height:640px; }
#tw-doc .pp { position:absolute; inset:0; background:#eef0f8; border-radius:10px; box-shadow:0 30px 80px rgba(0,0,0,.6); }
#tw-doc .h1 { position:absolute; left:50px; top:50px; font:700 30px "JetBrains Mono"; color:#5a6494; letter-spacing:3px; }
#tw-doc .h2 { position:absolute; left:50px; top:100px; font:900 italic 68px "Inter"; color:#0a0d1f; letter-spacing:-2px; }
#tw-doc .ln { position:absolute; left:50px; right:50px; height:16px; background:#cdd2e4; border-radius:8px; }
#tw-s1 { left:70px; top:230px; font-size:54px; }
#tw-s2 { left:90px; top:410px; font-size:54px; color:#2f7bff; border-color:#2f7bff; }
#tw-kes { left:150px; top:1240px; color:#ffc83d; }
#tw-pu { position:absolute; left:0; right:0; top:430px; text-align:center; font-size:170px; letter-spacing:-6px; }
#tw-pu .p { color:#2ecc71; } #tw-pu .u { color:#ff2d55; } #tw-pu .x { color:#fff; }
#tw-card { position:absolute; left:290px; width:500px; top:680px; height:560px; overflow:hidden; }
#tw-card .sk { position:absolute; inset:0; border:8px dashed #ffc83d; background:rgba(255,200,61,.08); transform:skewX(-6deg); }
#tw-card .q { position:absolute; left:0; right:0; top:60px; text-align:center; font:900 italic 340px "Inter"; color:#ffc83d; line-height:1; }
#tw-card .n { position:absolute; left:0; right:0; bottom:40px; text-align:center; font:900 italic 56px "Inter"; }
#tw-not { position:absolute; left:0; right:0; top:1280px; text-align:center; font-size:72px; color:#ffc83d; }
""", html="""
<div class="hud"><span class="l">PLOT TWIST</span><span class="r" id="tw-hr">⚖ MAHKAMAH</span></div>
<div class="k" id="tw-t">PN DI MAHKAMAH</div>
<div id="tw-doc" data-layout-allow-overlap><div class="pp"></div><div class="h1">PENDAFTARAN PERTUBUHAN</div><div class="h2">PERIKATAN NASIONAL</div>
<div class="ln" style="top:220px"></div><div class="ln" style="top:260px;right:180px"></div><div class="ln" style="top:300px"></div><div class="ln" style="top:340px;right:260px"></div>
<div class="ln" style="top:400px"></div><div class="ln" style="top:440px;right:120px"></div><div class="ln" style="top:480px;right:300px"></div>
<div class="stamp" id="tw-s1">BATAL · 20.10</div><div class="stamp" id="tw-s2">DITANGGUH · 22.10</div></div>
<div class="chip" id="tw-kes">⚖ KES MASIH BERJALAN</div>
<div class="k" id="tw-pu"><span class="p" id="tw-p">PAS</span><span class="x" id="tw-x"> + </span><span class="u" id="tw-u">UMNO</span></div>
<div id="tw-card"><div class="sk"></div><div class="q">?</div><div class="n">CALON PM</div></div>
<div class="k" id="tw-not">BUKAN DARI 5 NAMA?</div>
""", js="")
L = lambda t: local("twist", t)
S["twist"]["js"] = "\n".join([
    f'tl.fromTo("#tw-t",{{opacity:0,scale:1.5}},{{opacity:1,scale:1,duration:.25,ease:"power4.out"}},{L(94.08)});',
    f'tl.fromTo("#tw-doc",{{opacity:0,y:200}},{{opacity:1,y:0,duration:.4,ease:"power3.out"}},{L(96.45)});',
    f'tl.fromTo("#tw-s1",{{opacity:0,scale:1.8,rotation:-12}},{{opacity:1,scale:1,rotation:-12,duration:.2,ease:"power4.out"}},{L(97.66)});',
    f'tl.fromTo("#tw-s2",{{opacity:0,scale:1.8,rotation:8}},{{opacity:1,scale:1,rotation:8,duration:.2,ease:"power4.out"}},{L(100.45)});',
    f'tl.fromTo("#tw-kes",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:.2}},{L(101.28)});',
    f'tl.to(["#tw-t","#tw-doc","#tw-kes"],{{opacity:0,y:-60,duration:.3}},{L(102.6)});',
    f'tl.fromTo("#tw-p",{{opacity:0}},{{opacity:1,duration:.15}},{L(103.24)});',
    f'tl.fromTo("#tw-x",{{opacity:0}},{{opacity:1,duration:.15}},{L(104.12)});',
    f'tl.fromTo("#tw-u",{{opacity:0}},{{opacity:1,duration:.15}},{L(105.40)});',
    f'tl.fromTo("#tw-card",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2)"}},{L(105.85)});',
    f'tl.fromTo("#tw-not",{{opacity:0,y:30}},{{opacity:1,y:0,duration:.25}},{L(106.79)});',
    f'tl.to("#tw-card",{{x:12,duration:.04,yoyo:true,repeat:5,ease:"none"}},{L(107.98)});',
])
sfx("siren", 94.08); sfx("whoosh", 96.45); sfx("stamp", 97.66); sfx("stamp", 100.45); sfx("blip", 101.28)
sfx("whoosh", 102.6); sfx("slam", 103.24); sfx("blip", 104.12); sfx("slam", 105.40); sfx("unlock", 105.85); sfx("impact_s", 107.98)

# ---------------------------------------------------------------- 9 CTA
NAMES = ["SAMSURI", "HADI", "TUAN IBRAHIM", "HAMZAH", "SANUSI"]
pos = [(60, 720, 306, 330), (387, 720, 306, 330), (714, 720, 306, 330), (60, 1075, 470, 300), (550, 1075, 470, 300)]
cells = []
HZS = ' style="top:6px;left:24%;right:auto;width:52%;height:auto"'
for i, (k, (x, y, w, h)) in enumerate(zip(ROSTER, pos)):
    cells.append(f'<div class="cs" id="cta-s{i}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><div class="sk"></div>'
                 f'<img src="{PH}{k}-cut.png" alt=""{HZS if k == "hamzah" else ""}><span class="n"><b>0{i+1}</b><br>{NAMES[i]}</span></div>')
S["cta"] = dict(css=r"""
#cta-a { position:absolute; left:0; right:0; top:400px; text-align:center; font-size:80px; color:#4fd8ff; }
#cta-b { position:absolute; left:0; right:0; top:480px; text-align:center; font-size:210px; letter-spacing:-8px; }
#root .cs { position:absolute; overflow:hidden; }
#root .cs .sk { position:absolute; inset:0; border:6px solid #2b3466; background:#11163a; transform:skewX(-6deg); }
#root .cs img { position:absolute; left:0; right:0; top:14px; width:100%; height:560px; object-fit:cover; object-position:50% 0; }
#root .cs .n { position:absolute; left:18px; bottom:10px; font:900 italic 36px "Inter"; line-height:1; text-shadow:0 0 12px #000,0 2px 0 #000; }
#root .cs .n b { font-size:44px; color:#ffc83d; }
#cta-cur { position:absolute; border:10px solid #ffc83d; box-shadow:0 0 40px rgba(255,200,61,.8); }
#root .bub { position:absolute; background:#fff; color:#0a0d1f; font:900 46px "Inter"; padding:14px 30px; border-radius:40px; }
#cta-tm { position:absolute; right:64px; top:196px; font:700 28px "JetBrains Mono"; color:#ffc83d; letter-spacing:3px; }
""", html=f"""
<div class="hud"><span class="l">PRU16 · MOD: CALON PM · PN</span></div>
<div id="cta-tm">⏱ <span id="cta-tv">10</span></div>
<div class="k" id="cta-a">KAU PILIH</div>
<div class="k" id="cta-b">SIAPA?</div>
{''.join(cells)}
<div id="cta-cur" data-layout-allow-overlap style="left:60px;top:720px;width:306px;height:330px"></div>
<div class="bub" id="cta-u1" style="left:640px;top:1400px">1!!</div>
<div class="bub" id="cta-u2" style="left:90px;top:1400px">5 je 🔥</div>
<div class="bub" id="cta-u3" style="left:380px;top:1400px">4</div>
""", js="")
L = lambda t: local("cta", t)
cj = [f'tl.fromTo("#cta-a",{{opacity:0,y:-30}},{{opacity:1,y:0,duration:.25}},{L(109.36)});',
      f'tl.fromTo("#cta-b",{{opacity:0,scale:1.5}},{{opacity:1,scale:1,duration:.25,ease:"power4.out"}},{L(109.91)});',
      'tl.fromTo("#cta-cur",{opacity:0},{opacity:1,duration:.1},0.6);',
      f'const C={{v:10}};const ce=document.getElementById("cta-tv");tl.fromTo(C,{{v:10}},{{v:4,duration:5.5,ease:"none",onUpdate:()=>{{ce.textContent=Math.ceil(C.v);}}}},0.4);']
sfx("slam", 109.91)
for i in range(5):
    t = 109.05 + i * 0.12
    cj.append(f'tl.fromTo("#cta-s{i}",{{opacity:0,scale:.7}},{{opacity:1,scale:1,duration:.25,ease:"back.out(2)"}},{L(t):.3f});'); sfx("blip", t)
seq = [0, 1, 2, 3, 4, 0, 1, 2, 3]
for j, i in enumerate(seq):
    t = 110.53 + j * 0.3
    x, y, w, h = pos[i]
    cj.append(f'tl.to("#cta-cur",{{x:{x-60},y:{y-720},width:{w},height:{h},duration:.12,ease:"power2.out"}},{L(t):.3f});'); sfx("tick", t)
for k, t in (("u1", 112.0), ("u2", 112.4), ("u3", 112.8)):
    cj.append(f'tl.fromTo("#cta-{k}",{{opacity:0,scale:.4,y:40}},{{opacity:1,scale:1,y:0,duration:.25,ease:"back.out(2.5)"}},{L(t)});'); sfx("pop", t)
S["cta"]["js"] = "\n".join(cj)

def scene_file(sid, dur, d):
    return f"""<template>
<style>{BASE_CSS}{d['css']}</style>
<div id="root" data-composition-id="{sid}" data-width="1080" data-height="1920" data-start="0" data-duration="{dur:.3f}">
{d['html']}
</div>
<script>
(function(){{
const tl = gsap.timeline({{ paused: true }});
{d['js']}
window.__timelines["{sid}"] = tl;
}})();
</script>
</template>
"""

# ---------------------------------------------------------------- CAPTIONS (top band, punchy word-by-word)
FIX = {"Pas": "PAS", "Pas,": "PAS,", "bersatu": "Bersatu", "bersatu.": "Bersatu.", "otomatik.": "automatik.", "Doktor": "Dr",
       "krusi": "kerusi", "sehat": "sihat", "Zainuddin.": "Zainudin.", "Amno,": "UMNO,", "nilangsung.": "ni langsung.", "Comment": "Komen",
       "oktober": "Oktober", "Lantang": "lantang"}
MERGE = [("PRU", "16,", "PRU16,"), ("dia", "lah", "dialah"), ("Kedua,", "duanya", "Kedua-duanya"), ("tanda", "tangan", "tandatangan")]
raw = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
AT = {3.57: "Lima", 29.41: "PM.", 106.15: "PM", 83.9: "Lantang.", 84.59: "Viral.", 85.25: "Peminat"}
for w in raw:
    k = round(w["start"], 2)
    if k in AT: w["text"] = AT[k]
W_ = []
i = 0
while i < len(raw):
    w = raw[i]; t = w["text"].strip()
    m = next((r for a, bb, r in MERGE if t == a and i + 1 < len(raw) and raw[i+1]["text"].strip() == bb), None)
    if m:
        W_.append(dict(text=m, start=w["start"], end=raw[i+1]["end"])); i += 2; continue
    W_.append(dict(text=FIX.get(t, t), start=w["start"], end=w["end"])); i += 1
HOT = {"tapi", "tak", "ada.", "terkeluar", "tolak.", "79.", "dipecat", "mahkamah.", "hasutan.", "batalkan", "tangguhkan,", "70", "ke?", "pelik", "keluar,"}
MAXC = 19
def Lw(ws): return len(" ".join(x["text"] for x in ws))
def split_bal(ws):
    if Lw(ws) <= MAXC or len(ws) == 1: return [ws]
    best = min(range(1, len(ws)), key=lambda k: max(Lw(ws[:k]), Lw(ws[k:])) + (8 if ws[k-1]["text"].lower() in ("di", "ke", "dan", "yang", "untuk", "dalam") else 0))
    return split_bal(ws[:best]) + split_bal(ws[best:])
sents, cur = [], []
for i, w in enumerate(W_):
    cur.append(w); nxt = W_[i+1] if i + 1 < len(W_) else None
    if nxt is None or re.search(r"[.?:]$", w["text"]) or nxt["start"] - w["end"] > 0.35:
        sents.append(cur); cur = []
groups = []
for snt in sents:
    clauses, c = [], []
    for w in snt:
        c.append(w)
        if w["text"].endswith(","): clauses.append(c); c = []
    if c: clauses.append(c)
    pack = []
    for cl in clauses:
        if pack and Lw(pack + cl) <= MAXC: pack = pack + cl
        else:
            if pack: groups.extend(split_bal(pack))
            pack = cl
    if pack: groups.extend(split_bal(pack))
cap_html, cap_js = [], []
for gi, g in enumerate(groups):
    g0 = max(0.05, g[0]["start"] - 0.06)
    nxt0 = groups[gi+1][0]["start"] - 0.06 if gi + 1 < len(groups) else VO_DUR + 0.3
    g1 = min(g[-1]["end"] + 0.5, nxt0)
    spans = "".join(f'<span class="w" id="cap-{gi}-{wi}">{w["text"]}{" " if wi + 1 < len(g) else ""}</span>' for wi, w in enumerate(g))
    cap_html.append(f'<div class="grp" id="cap-{gi}">{spans}</div>')
    js = [f'tl.set("#cap-{gi}",{{opacity:1,visibility:"visible"}},{g0:.3f});']
    for wi, w in enumerate(g):
        hot = w["text"].lower() in HOT
        ts = max(g0, w["start"] - 0.03)
        js.append(f'tl.fromTo("#cap-{gi}-{wi}",{{opacity:0,scale:1.35,color:"{GOLD}"}},{{opacity:1,scale:1,duration:.12,ease:"power3.out"}},{ts:.3f});')
        nt = g[wi+1]["start"] - 0.03 if wi + 1 < len(g) else g1 - 0.12
        js.append(f'tl.set("#cap-{gi}-{wi}",{{color:"{RED if hot else "#ffffff"}"}},{max(ts + 0.12, nt):.3f});')
    js.append(f'tl.to("#cap-{gi}",{{opacity:0,duration:.08}},{g1-0.08:.3f});tl.set("#cap-{gi}",{{visibility:"hidden"}},{g1:.3f});')
    cap_js.append("".join(js))
CAP = f"""<template>
<style>
#root {{ position:absolute; inset:0; }}
#root .grp {{ position:absolute; left:60px; right:60px; top:262px; text-align:center; opacity:0; visibility:hidden; }}
#root .w {{ display:inline-block; white-space:pre; font:900 italic 74px "Inter",sans-serif; text-transform:uppercase; letter-spacing:-2px; color:#fff;
  text-shadow:0 5px 0 #000,0 0 22px rgba(0,0,0,.9); -webkit-text-stroke:2px #000; paint-order:stroke fill; }}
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

# ---------------------------------------------------------------- INDEX
hosts = "\n".join(
    f'  <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{st}" data-duration="{en-st:.3f}" '
    f'data-track-index="2" data-track-kind="graphics" data-width="1080" data-height="1920"></div>' for sid, st, en in SCENES)
CUTS = [s for _, s, _ in SCENES[1:]]
for t in CUTS: sfx("glitch", t - 0.04)
HOTS = [(9.15, 16.6), (39.17, 46.9), (55.01, 62.6), (86.61, 92.8), (94.08, 102.6)]   # red mood
GOLDS = [(16.6, 19.25), (74.49, 76.85), (102.65, 108.95)]
INDEX = f"""<!doctype html>
<html lang="ms">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="assets/lib/gsap.min.js"></script>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:#0a0d1f; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; }}
#bg {{ position:absolute; inset:0; background:#0a0d1f; }}
.glow {{ position:absolute; inset:0; }}
#g-blue {{ background:radial-gradient(ellipse 85% 48% at 50% 40%,#22348a 0,rgba(10,13,31,0) 75%); }}
#g-red {{ background:radial-gradient(ellipse 85% 48% at 50% 40%,#6a0b24 0,rgba(10,13,31,0) 75%); opacity:0; }}
#g-gold {{ background:radial-gradient(ellipse 85% 48% at 50% 40%,#6a4a08 0,rgba(10,13,31,0) 75%); opacity:0; }}
#stripes {{ position:absolute; left:-600px; top:-600px; width:2400px; height:3200px; }}
#stripes i {{ position:absolute; inset:0; display:block; background:repeating-linear-gradient(115deg,rgba(255,255,255,.04) 0 36px,transparent 36px 120px); }}
#vig {{ position:absolute; inset:0; background:radial-gradient(ellipse 80% 62% at 50% 45%,transparent 55%,rgba(0,0,0,.7)); z-index:21; }}
#flash {{ position:absolute; inset:0; z-index:22; background:#ff2d55; opacity:0; }}
#glitch {{ position:absolute; inset:0; z-index:23; opacity:0; }}
#glitch i {{ position:absolute; left:0; right:0; display:block; }}
#captions {{ z-index:30; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920" data-fps="30">
  <div id="bg" data-layout-ignore></div>
  <div class="glow" id="g-blue" data-layout-ignore></div>
  <div class="glow" id="g-red" data-layout-ignore></div>
  <div class="glow" id="g-gold" data-layout-ignore></div>
  <div id="stripes" data-layout-ignore><i></i></div>
{hosts}
  <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}" data-track-index="3" data-track-kind="captions" data-width="1080" data-height="1920"></div>
  <div id="vig" data-layout-ignore></div>
  <div id="flash" data-layout-ignore></div>
  <div id="glitch" data-layout-ignore><i style="top:420px;height:26px;background:rgba(255,45,85,.55)"></i><i style="top:760px;height:12px;background:rgba(79,216,255,.5)"></i><i style="top:1010px;height:40px;background:rgba(255,255,255,.16)"></i><i style="top:1240px;height:8px;background:rgba(255,200,61,.6)"></i></div>
  <audio id="vo" class="clip" src="assets/voiceover.mp3" data-start="0" data-duration="{VO_DUR}" data-track-index="4" data-volume="1"></audio>
  <audio id="sfx" class="clip" src="assets/sfx.wav" data-start="0" data-duration="{TOTAL}" data-track-index="5" data-volume="0.5"></audio>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#stripes",{{x:0}},{{x:-480,duration:{TOTAL},ease:"none"}},0);
tl.set("#glitch",{{opacity:0,x:0}},0);
tl.set("#flash",{{opacity:0}},0);
{json.dumps(HOTS)}.forEach(([a,b]) => {{
  tl.to("#g-red",{{opacity:1,duration:.3}},a); tl.to("#g-blue",{{opacity:0,duration:.3}},a);
  tl.to("#flash",{{opacity:.45,duration:.04}},a); tl.to("#flash",{{opacity:0,duration:.35}},a+.05);
  tl.to("#g-red",{{opacity:0,duration:.3}},b); tl.to("#g-blue",{{opacity:1,duration:.3}},b);
}});
{json.dumps(GOLDS)}.forEach(([a,b]) => {{
  tl.to("#g-gold",{{opacity:1,duration:.3}},a); tl.to("#g-blue",{{opacity:0,duration:.3}},a);
  tl.to("#g-gold",{{opacity:0,duration:.4}},b); tl.to("#g-blue",{{opacity:1,duration:.4}},b);
}});
{json.dumps(CUTS + [9.15])}.forEach(t => {{
  tl.to("#glitch",{{opacity:1,duration:.03}},t-0.05);
  tl.to("#glitch",{{x:18,duration:.03}},t-0.02);
  tl.set("#glitch",{{x:0}},t+0.12);
  tl.to("#glitch",{{opacity:0,duration:.05}},t+0.07);
}});
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""

os.makedirs(os.path.join(ROOT, "compositions"), exist_ok=True)
for sid, st, en in SCENES:
    open(os.path.join(ROOT, "compositions", f"{sid}.html"), "w").write(scene_file(sid, en - st, S[sid]))
open(os.path.join(ROOT, "compositions", "captions.html"), "w").write(CAP)
open(os.path.join(ROOT, "index.html"), "w").write(INDEX)
json.dump({"dur": TOTAL, "events": sorted(SFX, key=lambda e: e[1])}, open(os.path.join(ROOT, "assets", "sfx_events.json"), "w"))
print("groups:", len(groups)); print(" | ".join(" ".join(w["text"] for w in g) for g in groups))

#!/usr/bin/env python3
"""Build index.html + compositions/*.html for calon-pm-video ("PILIH CALON", character-select look).

All beat times are absolute VO times from assets/transcript.json; each scene converts them to local time.
Also writes assets/sfx_events.json for tools/make_sfx.py.
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO_DUR = 92.72
TOTAL = 95.2
SCENES = [  # id, start, end
    ("hook", 0.0, 7.1), ("johor", 7.1, 14.95), ("zahid", 14.95, 32.9), ("tokmat", 32.9, 44.0),
    ("johari", 44.0, 53.15), ("khairy", 53.15, 66.2), ("najib", 66.2, 82.1), ("boss", 82.1, 88.95),
    ("cta", 88.95, TOTAL),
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
def card(sid, n, img, name, role, stats, tapi_t, tapi_m, tapi_s="", left_in=False, plate_col=CYAN, extra_html="", extra_js="", name_size=92, ph_h=720, beats=None):
    b = beats
    L = lambda t: local(sid, t)
    stat_html = "".join(
        f'<div class="stat" id="{sid}-st{i}"><span class="lb">{lb}</span><span class="bar"><i id="{sid}-b{i}" style="width:{v}%;background:{c}"></i></span></div>'
        for i, (lb, v, c, _) in enumerate(stats))
    html = f"""
<div class="hud"><span class="l">CALON 0{n} · {b['hudl']}</span><span class="r" id="{sid}-hr">{b['hudr']}</span></div>
<div class="num" id="{sid}-num" data-layout-ignore>0{n}</div>
<div class="ph" id="{sid}-ph" style="height:{ph_h}px" data-layout-allow-overlap><img id="{sid}-img" src="{PH}{img}-cut.png" alt="">{b.get('ph_extra','')}</div>
<div class="plate" id="{sid}-plate" data-layout-allow-overlap><div class="sk" style="border-color:{plate_col}"></div><div class="in">
 <div class="k nm" style="font-size:{name_size}px">{name}</div><div class="role" id="{sid}-role">{role}</div>
 <div id="{sid}-stats">{stat_html}</div>{b.get('plate_extra','')}</div></div>
<div class="tapi" id="{sid}-tapi" data-layout-allow-overlap><div class="bg"></div><div class="tx"><div class="t">TAPI…</div><div class="m">{tapi_m}</div><div class="s" id="{sid}-ts">{tapi_s}</div></div></div>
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
    for i, (lb, v, c, t) in enumerate(stats):
        js.append(f'tl.fromTo("#{sid}-st{i}",{{opacity:0}},{{opacity:1,duration:.15}},{L(b["name"])+0.25});')
        js.append(f'tl.fromTo("#{sid}-b{i}",{{scaleX:0}},{{scaleX:1,duration:{0.5 if v > 20 else 0.25},ease:"power2.out"}},{L(t)});')
        sfx("fill" if v > 20 else "error", t)
    js.append(f'tl.fromTo("#{sid}-tapi",{{opacity:0,scale:1.4}},{{opacity:1,scale:1,duration:.22,ease:"power4.out"}},{L(tapi_t)});')
    js.append(f'tl.to("#{sid}-tapi",{{x:12,duration:.04,yoyo:true,repeat:5,ease:"none"}},{L(tapi_t)+0.2});')
    sfx("impact", tapi_t)
    js.append(extra_js)
    return dict(css="", html=html, js="\n".join(js))

# ---------------------------------------------------------------- 1 HOOK
ROSTER = ["zahid", "tokmat", "johari", "khairy", "najib"]
slots = "".join(
    f'<div class="slot" id="hook-s{i}" style="left:{i*196}px"><div class="sk"></div><img src="{PH}{k}-sil.png" alt=""><span class="n">0{i+1}</span></div>'
    for i, k in enumerate(ROSTER))
S["hook"] = dict(css=r"""
#hook-pick { position:absolute; left:0; right:0; top:440px; text-align:center; font:700 38px "JetBrains Mono"; letter-spacing:14px; color:#4fd8ff; }
#hook-t { position:absolute; left:0; right:0; top:500px; text-align:center; font-size:250px; letter-spacing:-8px; }
#hook-sub { position:absolute; left:0; right:0; top:760px; text-align:center; font-size:68px; color:#ffc83d; letter-spacing:-1px; }
#hook-ro { position:absolute; left:60px; width:960px; top:960px; height:250px; }
#root .slot { position:absolute; top:0; width:180px; height:250px; overflow:hidden; }
#root .slot .sk { position:absolute; inset:0; border:5px solid #2b3466; background:#11163a; transform:skewX(-8deg); }
#root .slot img { position:absolute; left:-20px; top:22px; width:220px; height:300px; object-fit:cover; object-position:50% 0; }
#root .slot .n { position:absolute; left:14px; bottom:8px; font:900 italic 40px "Inter"; }
#hook-x { position:absolute; left:784px; top:0; width:180px; height:250px; }
#hook-x .sk { position:absolute; inset:0; border:6px solid #ff2d55; background:rgba(255,45,85,.22); transform:skewX(-8deg); }
#hook-x .c { position:absolute; left:0; right:0; top:40px; text-align:center; font:900 150px "Inter"; color:#ff2d55; line-height:1; }
""", html=f"""
<div class="hud"><span class="l">PRU16 · MOD: CALON PM</span><span class="r">BN</span></div>
<div id="hook-pick">— PILIH —</div>
<div class="k" id="hook-t">CALON</div>
<div class="k" id="hook-sub">PERDANA MENTERI · BN</div>
<div id="hook-ro">{slots}<div id="hook-x" data-layout-allow-overlap><div class="sk"></div><div class="c">✕</div></div></div>
""", js="")
hj = ['tl.fromTo("#hook-t",{opacity:0,scale:1.6},{opacity:1,scale:1,duration:.3,ease:"power4.out"},0.1);',
      'tl.fromTo("#hook-pick",{opacity:0,y:-20},{opacity:1,y:0,duration:.3},0.3);',
      'tl.fromTo("#hook-sub",{opacity:0,y:30},{opacity:1,y:0,duration:.35,ease:"power3.out"},1.95);',
      'tl.fromTo("#hook-x",{opacity:0,scale:1.5},{opacity:1,scale:1,duration:.2,ease:"power4.out"},5.76);',
      'tl.fromTo("#hook-ro",{x:0},{x:14,duration:.04,yoyo:true,repeat:7,ease:"none"},5.8);']
sfx("slam", 0.1); sfx("whoosh", 1.9)
for i in range(5):
    t = 3.55 + i * 0.16
    hj.append(f'tl.fromTo("#hook-s{i}",{{opacity:0,y:60}},{{opacity:.3,y:0,duration:.4,ease:"power2.out"}},{0.5+i*0.08:.2f});')
    hj.append(f'tl.to("#hook-s{i}",{{opacity:1,duration:.08}},{t:.2f});')
    hj.append(f'tl.fromTo("#hook-s{i} img",{{scale:1.15}},{{scale:1,duration:.25,ease:"back.out(2)"}},{t:.2f});')
    sfx("blip", t)
sfx("impact", 5.76); sfx("glitch", 5.74)
S["hook"]["js"] = "\n".join(hj)

# ---------------------------------------------------------------- 2 JOHOR
S["johor"] = dict(css=r"""
#johor-tag { position:absolute; left:0; right:0; top:420px; text-align:center; }
#johor-tag span { font:700 34px "JetBrains Mono"; letter-spacing:4px; color:#ff2d55; border:4px solid #ff2d55; padding:14px 24px; }
#johor-n { position:absolute; left:0; right:0; top:540px; text-align:center; font:900 italic 380px "Inter"; letter-spacing:-14px; line-height:1; text-shadow:0 0 80px rgba(79,216,255,.55); }
#johor-n .of { font-size:130px; color:#7c86a8; letter-spacing:-4px; }
#johor-up { position:absolute; right:70px; top:600px; font:900 120px "Inter"; color:#4fd8ff; }
#johor-stars { position:absolute; left:0; right:0; top:930px; text-align:center; font:900 110px "Inter"; color:#ffc83d; letter-spacing:40px; }
#johor-stars span { display:inline-block; }
#johor-bar { position:absolute; left:140px; right:140px; top:1090px; height:36px; background:#1b2140; }
#johor-fill { position:absolute; left:0; top:0; bottom:0; width:86%; background:#2f7bff; transform-origin:0 50%; }
#johor-leg { position:absolute; left:0; right:0; top:1150px; text-align:center; font:700 30px "JetBrains Mono"; color:#7c86a8; letter-spacing:3px; }
#johor-clear { position:absolute; left:0; right:0; top:1230px; text-align:center; font-size:130px; color:#4fd8ff; }
""", html="""
<div class="hud"><span class="l">STAGE 1 · PRN JOHOR</span><span class="r">11.07.2026</span></div>
<div id="johor-tag"><span>CALON PM RASMI: BELUM DIPILIH</span></div>
<div id="johor-n"><span id="johor-v">0</span><span class="of" id="johor-of">/56</span></div>
<div id="johor-up">▲</div>
<div id="johor-stars"><span id="johor-s0">★</span><span id="johor-s1">★</span><span id="johor-s2">★</span></div>
<div id="johor-bar"><div id="johor-fill"></div></div>
<div id="johor-leg">BN 48 · PH 8 · PN 0</div>
<div class="k" id="johor-clear">STAGE CLEAR!</div>
""", js="")
L = lambda t: local("johor", t)
jj = [f'tl.fromTo("#johor-tag",{{opacity:0,scale:1.3}},{{opacity:1,scale:1,duration:.22,ease:"power4.out"}},{L(7.8)});',
      'tl.fromTo("#johor-n",{opacity:0},{opacity:1,duration:.2},0.0);',
      'tl.fromTo("#johor-of",{opacity:0},{opacity:1,duration:.2},0.0);',
      f'const V={{v:0}};const el=document.getElementById("johor-v");tl.fromTo(V,{{v:0}},{{v:48,duration:1.1,ease:"power2.out",onUpdate:()=>{{el.textContent=Math.round(V.v);}}}},{L(10.08)});',
      f'tl.fromTo("#johor-fill",{{scaleX:0}},{{scaleX:1,duration:.8,ease:"power2.out"}},{L(10.08)});',
      f'tl.fromTo("#johor-leg",{{opacity:0}},{{opacity:1,duration:.3}},{L(11.76)});',
      f'tl.fromTo("#johor-up",{{opacity:0,y:60}},{{opacity:1,y:0,duration:.3,ease:"back.out(2)"}},{L(13.51)});',
      f'tl.fromTo("#johor-clear",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:.25,ease:"power4.out"}},{L(12.27)});']
for i in range(3):
    t = 12.45 + i * 0.18
    jj.append(f'tl.fromTo("#johor-s{i}",{{opacity:0,scale:2.2}},{{opacity:1,scale:1,duration:.25,ease:"back.out(2.5)"}},{L(t):.3f});'); sfx("star", t)
sfx("slam", 7.8); sfx("count", 10.08); sfx("slam", 12.27); sfx("blip", 13.51)
S["johor"]["js"] = "\n".join(jj)

# ---------------------------------------------------------------- 3 ZAHID
L = lambda t: local("zahid", t)
S["zahid"] = card("zahid", 1, "zahid", "ZAHID HAMIDI", "PRESIDEN UMNO · PENGERUSI BN",
    [("JAWATAN", 100, CYAN, 17.19), ("KATA ANALIS", 85, GOLD, 19.39)], 23.23, "47 PERTUDUHAN · DNAA",
    tapi_s="",
    beats=dict(hudl="PRESIDEN UMNO", hudr="", name=15.96,
      plate_extra='<div id="zahid-vs" style="position:absolute;left:0;right:0;top:100px;height:100px;opacity:0">'
        '<div class="chip" style="left:0;top:0;color:#4fd8ff;font-size:28px">PEGUAM NEGARA: KES DITUTUP</div>'
        '<div class="chip" id="zahid-c2" style="left:0;top:66px;color:#ff2d55;font-size:28px">BADAN PEGUAM: MASIH CABAR</div></div>'),
    extra_html='<div class="stamp" id="zahid-stamp" style="left:560px;top:430px" data-layout-allow-overlap>DNAA</div>'
      '<div id="zahid-47" style="position:absolute;left:60px;top:400px;font:900 italic 300px Inter;color:#ff2d55;text-shadow:0 0 70px rgba(255,45,85,.7);letter-spacing:-10px;line-height:1">47</div>'
      '<div class="mono" id="zahid-hr2" style="position:absolute;right:64px;top:196px;font-size:28px;letter-spacing:3px;color:#ffc83d">▲ PELUANG TINGGI</div>'
      '<div class="mono" id="zahid-def" style="position:absolute;left:60px;top:710px;font-size:28px;color:#fff;background:#0a0d1f;padding:10px 16px">DNAA = DILEPAS TANPA DIBEBASKAN (2023)</div>',
    extra_js="\n".join([
      f'tl.fromTo("#zahid-hr2",{{opacity:0}},{{opacity:1,duration:.2}},{L(22.22)});',
      f'tl.fromTo("#zahid-47",{{opacity:0,scale:1.5}},{{opacity:1,scale:1,duration:.25,ease:"power4.out"}},{L(24.08)});',
      f'tl.fromTo("#zahid-stamp",{{opacity:0,scale:1.8,rotation:-10}},{{opacity:1,scale:1,rotation:-10,duration:.2,ease:"power4.out"}},{L(26.71)});',
      f'tl.fromTo("#zahid-def",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.25}},{L(27.23)});',
      f'tl.to(["#zahid-stats","#zahid-role"],{{opacity:0,duration:.15}},{L(28.5)});',
      f'tl.fromTo("#zahid-vs",{{opacity:0}},{{opacity:1,duration:.15}},{L(28.59)});',
      f'tl.fromTo("#zahid-c2",{{opacity:0,x:-40}},{{opacity:1,x:0,duration:.2}},{L(30.36)});',
      f'tl.to("#zahid-img",{{opacity:.35,duration:.4}},{L(24.0)});',
    ]))
for t in (22.22, 28.59, 30.36): sfx("blip", t)
sfx("count", 24.08); sfx("stamp", 26.71)

# ---------------------------------------------------------------- 4 TOK MAT
L = lambda t: local("tokmat", t)
qwords = ["ERA", "KERAJAAN", "SATU", "PARTI", "DAH", "TAMAT.”"]
qtimes = [39.53, 39.71, 40.36, 40.69, 41.11, 41.43]
S["tokmat"] = card("tokmat", 2, "tokmat", "MOHAMAD HASAN", "“TOK MAT” · TIMB. PRESIDEN · MENTERI LUAR",
    [("JAWATAN", 80, CYAN, 34.32), ("DIPLOMASI", 90, GOLD, 36.39)], 37.95,
    "“" + "".join(f'<span id="tokmat-q{i}" style="opacity:0">{w} </span>' for i, w in enumerate(qwords)),
    left_in=True,
    beats=dict(hudl="TIMB. PRESIDEN", hudr="▲ STABIL", name=33.74),
    extra_html='<div class="k" id="tokmat-b1" style="position:absolute;left:60px;top:820px;font-size:66px;padding:14px 26px;border:5px solid #f4f6ff;background:rgba(10,13,31,.85)">MEMIMPIN?</div>'
               '<div class="k" id="tokmat-b2" style="position:absolute;left:520px;top:820px;font-size:66px;padding:14px 26px;border:5px solid #ffc83d;color:#ffc83d;background:rgba(10,13,31,.85)">BERKONGSI?</div>',
    extra_js="\n".join(
      [f'tl.fromTo("#tokmat-q{i}",{{opacity:0}},{{opacity:1,duration:.05}},{L(t)});' for i, t in enumerate(qtimes)] + [
      f'tl.fromTo("#tokmat-b1",{{opacity:0,scale:1.3}},{{opacity:1,scale:1,duration:.2,ease:"back.out(2)"}},{L(42.01)});',
      f'tl.fromTo("#tokmat-b2",{{opacity:0,scale:1.3}},{{opacity:1,scale:1,duration:.2,ease:"back.out(2)"}},{L(43.06)});',
      f'tl.to("#tokmat-b1",{{opacity:.35,duration:.1}},{L(43.06)});',
    ]))
for t in qtimes: sfx("key", t)
sfx("blip", 42.01); sfx("blip", 43.06)

# ---------------------------------------------------------------- 5 JOHARI
L = lambda t: local("johari", t)
S["johari"] = card("johari", 3, "johari", "JOHARI ABDUL GHANI", "NAIB PRESIDEN UMNO",
    [("JAWATAN", 60, CYAN, 44.98 + 0.4), ("DIKENALI", 25, GOLD, 46.51)], 47.68,
    '<span id="johari-p1">KALAU ZAHID BERUNDUR</span><span id="johari-p2" style="opacity:0"> → JOHARI</span>',
    tapi_s='<span id="johari-p4" style="opacity:0">SATU ANALISIS</span><span id="johari-p3" style="opacity:0"> · BUKAN TOK MAT</span>', name_size=78, ph_h=600,
    beats=dict(hudl="KUDA HITAM", hudr="", name=44.98,
      ph_extra=f'<img id="johari-sil" src="{PH}johari-sil.png" alt="">'),
    extra_html='<div class="mono" id="johari-un" style="position:absolute;right:64px;top:196px;font-size:28px;letter-spacing:3px;color:#ffc83d">🔓 UNLOCKED</div>'
               '<div class="k" id="johari-q" style="position:absolute;left:0;right:0;top:420px;text-align:center;font-size:420px;color:rgba(79,216,255,.5)">?</div>',
    extra_js="\n".join([
      f'tl.fromTo("#johari-img",{{opacity:0}},{{opacity:1,duration:.25}},{L(44.98)});',
      f'tl.fromTo("#johari-sil",{{opacity:1}},{{opacity:0,duration:.25}},{L(44.98)});',
      f'tl.fromTo("#johari-q",{{opacity:1,scale:1}},{{opacity:0,scale:1.6,duration:.3}},{L(44.98)});',
      f'tl.fromTo("#johari-un",{{opacity:0}},{{opacity:1,duration:.15}},{L(44.98)});',
      f'tl.fromTo("#johari-p2",{{opacity:0}},{{opacity:1,duration:.15}},{L(50.84)});',
      f'tl.fromTo("#johari-p3",{{opacity:0}},{{opacity:1,duration:.15}},{L(52.11)});',
      f'tl.fromTo("#johari-p4",{{opacity:0}},{{opacity:1,duration:.15}},{L(48.19)});',
    ]))
sfx("unlock", 44.98); sfx("blip", 50.84); sfx("blip", 52.11)

# ---------------------------------------------------------------- 6 KHAIRY
L = lambda t: local("khairy", t)
S["khairy"] = card("khairy", 4, "khairy", "KHAIRY JAMALUDDIN", "KEMBALI KE UMNO · TANPA SYARAT",
    [("POPULAR", 95, CYAN, 58.68), ("JAWATAN", 7, RED, 61.65)], 60.07, "TIADA JAWATAN TERTINGGI PARTI",
    left_in=True, name_size=80,
    beats=dict(hudl="KEMBALI 04.2026", hudr="", name=54.11),
    extra_html='<div class="chip" id="khairy-c1" style="left:60px;top:760px;color:#ff2d55">✕ DIPECAT 2023</div>'
               '<div class="chip" id="khairy-c2" style="left:60px;top:850px;color:#4fd8ff">↺ KEMBALI 04.2026</div>'
               '<div class="mono" id="khairy-rs" style="position:absolute;right:64px;top:196px;font-size:28px;letter-spacing:3px;color:#ffc83d">↺ RESPAWN</div>',
    extra_js="\n".join([
      f'tl.fromTo("#khairy-c1",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:.2}},{L(54.75)});',
      f'tl.fromTo("#khairy-c2",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:.2}},{L(56.33)});',
      f'tl.fromTo("#khairy-rs",{{opacity:0}},{{opacity:1,duration:.15}},{L(56.33)});',
      f'tl.to("#khairy-st1",{{x:10,duration:.04,yoyo:true,repeat:5,ease:"none"}},{L(61.9)});',
    ]))
sfx("impact_s", 54.75); sfx("blip", 56.33)

# ---------------------------------------------------------------- 7 NAJIB
L = lambda t: local("najib", t)
S["najib"] = card("najib", 5, "najib", "NAJIB RAZAK", "“BOSSKU” · BEKAS PERDANA MENTERI",
    [("PENYOKONG", 80, GOLD, 68.56), ("KELAYAKAN", 3, RED, 79.08)], 70.59,
    "DIA MASIH MENJALANI HUKUMAN",
    tapi_s='<span id="najib-s1" style="opacity:0">SRC: DI RUMAH</span><span id="najib-s2" style="opacity:0"> · 1MDB: 15 TAHUN, DALAM RAYUAN</span>',
    plate_col=RED,
    beats=dict(hudl="KAD LIAR", hudr="", name=66.3,
      ph_extra=f'<img id="najib-gray" src="{PH}najib-gray.png" alt="" style="opacity:0">'),
    extra_html='<div class="k" id="najib-boss" style="position:absolute;left:60px;top:400px;font-size:120px;color:#ffc83d;text-shadow:0 0 50px rgba(255,200,61,.6)">“BOSSKU!”</div>'
               '<div id="najib-15" style="position:absolute;left:60px;top:420px;font:900 italic 260px Inter;color:#ff2d55;letter-spacing:-8px;line-height:1;text-shadow:0 0 70px rgba(255,45,85,.7)">15<span style="font-size:90px;letter-spacing:0"> TAHUN</span></div>'
               '<div class="stamp" id="najib-stamp" style="left:50px;top:720px;font-size:50px" data-layout-allow-overlap>TIDAK LAYAK BERTANDING</div>'
               '<div class="mono" id="najib-lk" style="position:absolute;right:64px;top:196px;font-size:28px;letter-spacing:3px;color:#ff2d55">🔒 LOCKED</div>',
    extra_js="\n".join([
      f'tl.fromTo("#najib-boss",{{opacity:0,scale:1.5}},{{opacity:1,scale:1,duration:.25,ease:"back.out(2)"}},{L(67.51)});',
      f'tl.to("#najib-boss",{{opacity:0,duration:.2}},{L(70.5)});',
      f'tl.fromTo("#najib-gray",{{opacity:0}},{{opacity:1,duration:.5}},{L(70.59)});',
      f'tl.fromTo("#najib-s1",{{opacity:0}},{{opacity:1,duration:.15}},{L(73.55)});',
      f'tl.fromTo("#najib-s2",{{opacity:0}},{{opacity:1,duration:.15}},{L(74.95)});',
      f'tl.fromTo("#najib-15",{{opacity:0,scale:1.5}},{{opacity:1,scale:1,duration:.25,ease:"power4.out"}},{L(76.43)});',
      f'tl.to("#najib-img",{{opacity:.3,duration:.3}},{L(76.3)});',
      f'tl.to("#najib-gray",{{opacity:.3,duration:.3}},{L(76.3)});',
      f'tl.fromTo("#najib-stamp",{{opacity:0,scale:1.8,rotation:-9}},{{opacity:1,scale:1,rotation:-9,duration:.2,ease:"power4.out"}},{L(80.72)});',
      f'tl.fromTo("#najib-lk",{{opacity:0}},{{opacity:1,duration:.15}},{L(80.72)});',
      f'tl.to("#najib-ph",{{x:14,duration:.04,yoyo:true,repeat:7,ease:"none"}},{L(80.75)});',
    ]))
sfx("chime", 67.51); sfx("glitch", 70.55); sfx("blip", 73.55); sfx("blip", 74.95); sfx("count", 76.43); sfx("stamp", 80.72)

# ---------------------------------------------------------------- 8 BOSS
M = json.load(open(os.path.join(ROOT, "assets", "map.json")))
LON0, LAT1, SC = M["proj"]
def PJ(lon, lat): return ((lon - LON0) * SC, (LAT1 - lat) * SC)
dim_paths, my_pen, my_bor = [], [], []
for nm, parts in M["c"].items():
    for p in parts:
        if nm == "Malaysia":
            (my_bor if p["lon"] > 109 else my_pen).append(p["d"])
        else:
            dim_paths.append(p["d"])
# Sabah / Sarawak split: Sabah lies east of a line (115.35,5.15)-(116.05,4.0) roughly, extended
a = PJ(115.35, 5.6); b = PJ(116.15, 3.8)
sab_clip = f"M{a[0]:.0f},0 L1000,0 L1000,{M['h']} L{b[0]:.0f},{M['h']} L{b[0]:.0f},{b[1]:.0f} L{a[0]:.0f},{a[1]:.0f}Z"
sar_clip = f"M0,0 L{a[0]:.0f},0 L{a[0]:.0f},{a[1]:.0f} L{b[0]:.0f},{b[1]:.0f} L{b[0]:.0f},{M['h']} L0,{M['h']}Z"
pj = PJ(101.69, 2.93); sw = PJ(113.3, 2.6); sb = PJ(117.0, 5.4)
svg = f"""<svg id="boss-map" width="1000" height="{M['h']}" viewBox="0 0 1000 {M['h']}">
<defs><clipPath id="cl-sab"><path d="{sab_clip}"/></clipPath><clipPath id="cl-sar"><path d="{sar_clip}"/></clipPath></defs>
<g fill="#1b2140" stroke="#2b3466" stroke-width="1.5">{''.join(f'<path d="{d}"/>' for d in dim_paths)}</g>
<g fill="#3a4370" stroke="#5a6494" stroke-width="1.5">{''.join(f'<path d="{d}"/>' for d in my_pen + my_bor)}</g>
<g id="boss-sar" clip-path="url(#cl-sar)" fill="#ffc83d">{''.join(f'<path d="{d}"/>' for d in my_bor)}</g>
<g id="boss-sab" clip-path="url(#cl-sab)" fill="#ffb000">{''.join(f'<path d="{d}"/>' for d in my_bor)}</g>
<path id="boss-line" d="M{sw[0]:.0f},{sw[1]:.0f} C{sw[0]-120:.0f},{sw[1]-170:.0f} {pj[0]+160:.0f},{pj[1]-170:.0f} {pj[0]:.0f},{pj[1]:.0f}" fill="none" stroke="#ffc83d" stroke-width="6" stroke-dasharray="18 12" pathLength="1"/>
<circle id="boss-pj" cx="{pj[0]:.0f}" cy="{pj[1]:.0f}" r="14" fill="#4fd8ff"/>
</svg>"""
MX, MY = 40, 850
S["boss"] = dict(css=f"""
#boss-t {{ position:absolute; left:0; right:0; top:380px; text-align:center; font-size:190px; color:#ffc83d; text-shadow:0 0 60px rgba(255,200,61,.5); }}
#boss-warn {{ position:absolute; left:0; right:0; top:770px; text-align:center; font:700 34px "JetBrains Mono"; letter-spacing:8px; color:#ff2d55; }}
#boss-wrap {{ position:absolute; left:{MX}px; top:{MY}px; width:1000px; height:{M['h']}px; }}
#root .lab {{ position:absolute; font:700 32px "JetBrains Mono"; letter-spacing:2px; white-space:nowrap; text-shadow:0 2px 8px #000; }}
""", html=f"""
<div class="hud"><span class="l">PERINGKAT AKHIR</span><span class="r">⚠ BOSS LEVEL</span></div>
<div class="k" id="boss-t">BOSS LEVEL</div>
<div id="boss-warn">KUNCI SEBENAR</div>
<div id="boss-wrap" data-layout-allow-overlap>{svg}
<div class="lab" id="boss-lpj" style="left:{pj[0]-60:.0f}px;top:{pj[1]+24:.0f}px;color:#4fd8ff">PUTRAJAYA</div>
<div class="lab" id="boss-lsab" style="left:{sb[0]-150:.0f}px;top:{sb[1]-120:.0f}px;color:#ffc83d">SABAH · GRS</div>
<div class="lab" id="boss-lsar" style="left:{sw[0]-160:.0f}px;top:{sw[1]+60:.0f}px;color:#ffc83d">SARAWAK · GPS</div>
</div>
""", js="")
L = lambda t: local("boss", t)
S["boss"]["js"] = "\n".join([
    'tl.fromTo("#boss-t",{opacity:0,scale:1.6},{opacity:1,scale:1,duration:.25,ease:"power4.out"},0.05);',
    'tl.to("#boss-t",{opacity:.55,duration:.12,yoyo:true,repeat:5,ease:"none"},0.4);',
    'tl.fromTo("#boss-wrap",{opacity:0,y:60},{opacity:1,y:0,duration:.5,ease:"power3.out"},0.2);',
    f'tl.fromTo("#boss-warn",{{opacity:0}},{{opacity:1,duration:.2}},{L(83.22)});',
    f'tl.fromTo("#boss-sab",{{opacity:0}},{{opacity:1,duration:.3}},{L(85.32)});',
    f'tl.fromTo("#boss-lsab",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.25}},{L(85.32)});',
    f'tl.fromTo("#boss-sar",{{opacity:0}},{{opacity:1,duration:.3}},{L(85.84)});',
    f'tl.fromTo("#boss-lsar",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.25}},{L(85.84)});',
    f'tl.fromTo("#boss-line",{{strokeDashoffset:1,strokeDasharray:"1 1"}},{{strokeDashoffset:0,duration:.9,ease:"power2.inOut"}},{L(86.62)});',
    f'tl.fromTo("#boss-lpj",{{opacity:0}},{{opacity:1,duration:.2}},{L(88.04)});',
    f'tl.fromTo("#boss-pj",{{scale:0,transformOrigin:"50% 50%"}},{{scale:1,duration:.3,ease:"back.out(3)"}},{L(88.04)});',
])
sfx("siren", 82.15); sfx("ping", 85.32); sfx("ping", 85.84); sfx("whoosh_s", 86.62); sfx("ping", 88.04)

# ---------------------------------------------------------------- 9 CTA
NAMES = ["ZAHID", "TOK MAT", "JOHARI", "KHAIRY", "NAJIB"]
pos = [(60, 720, 306, 330), (387, 720, 306, 330), (714, 720, 306, 330), (60, 1075, 470, 300), (550, 1075, 470, 300)]
cells = []
for i, (k, (x, y, w, h)) in enumerate(zip(ROSTER, pos)):
    img = "najib-gray" if k == "najib" else f"{k}-cut"
    cells.append(f'<div class="cs" id="cta-s{i}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><div class="sk" style="{"border-color:rgba(255,45,85,.8)" if i==4 else ""}"></div>'
                 f'<img src="{PH}{img}.png" alt=""><span class="n">0{i+1} {NAMES[i]}</span></div>')
S["cta"] = dict(css=r"""
#cta-a { position:absolute; left:0; right:0; top:400px; text-align:center; font-size:80px; color:#4fd8ff; }
#cta-b { position:absolute; left:0; right:0; top:480px; text-align:center; font-size:210px; letter-spacing:-8px; }
#root .cs { position:absolute; overflow:hidden; }
#root .cs .sk { position:absolute; inset:0; border:6px solid #2b3466; background:#11163a; transform:skewX(-6deg); }
#root .cs img { position:absolute; left:0; right:0; top:14px; width:100%; height:560px; object-fit:cover; object-position:50% 0; }
#root .cs .n { position:absolute; left:18px; bottom:10px; font:900 italic 44px "Inter"; text-shadow:0 0 12px #000,0 2px 0 #000; }
#cta-cur { position:absolute; border:10px solid #ffc83d; box-shadow:0 0 40px rgba(255,200,61,.8); }
#root .bub { position:absolute; background:#fff; color:#0a0d1f; font:900 46px "Inter"; padding:14px 30px; border-radius:40px; }
#cta-tm { position:absolute; right:64px; top:196px; font:700 28px "JetBrains Mono"; color:#ffc83d; letter-spacing:3px; }
""", html=f"""
<div class="hud"><span class="l">PRU16 · MOD: CALON PM</span></div>
<div id="cta-tm">⏱ <span id="cta-tv">10</span></div>
<div class="k" id="cta-a">KAU PILIH</div>
<div class="k" id="cta-b">SIAPA?</div>
{''.join(cells)}
<div id="cta-cur" data-layout-allow-overlap style="left:60px;top:720px;width:306px;height:330px"></div>
<div class="bub" id="cta-u1" style="left:640px;top:1400px">1!!</div>
<div class="bub" id="cta-u2" style="left:90px;top:1400px">4 je 🔥</div>
<div class="bub" id="cta-u3" style="left:380px;top:1400px">2</div>
""", js="")
L = lambda t: local("cta", t)
cj = [f'tl.fromTo("#cta-a",{{opacity:0,y:-30}},{{opacity:1,y:0,duration:.25}},{L(89.03)});',
      f'tl.fromTo("#cta-b",{{opacity:0,scale:1.5}},{{opacity:1,scale:1,duration:.25,ease:"power4.out"}},{L(89.61)});',
      'tl.fromTo("#cta-cur",{opacity:0},{opacity:1,duration:.1},0.6);',
      f'const C={{v:10}};const ce=document.getElementById("cta-tv");tl.fromTo(C,{{v:10}},{{v:4,duration:5.5,ease:"none",onUpdate:()=>{{ce.textContent=Math.ceil(C.v);}}}},0.4);']
sfx("slam", 89.61)
for i in range(5):
    t = 89.15 + i * 0.12
    cj.append(f'tl.fromTo("#cta-s{i}",{{opacity:0,scale:.7}},{{opacity:1,scale:1,duration:.25,ease:"back.out(2)"}},{L(t):.3f});'); sfx("blip", t)
seq = [0, 1, 2, 3, 4, 0, 1, 2, 3]
for j, i in enumerate(seq):
    t = 90.67 + j * 0.3
    x, y, w, h = pos[i]
    cj.append(f'tl.to("#cta-cur",{{x:{x-60},y:{y-720},width:{w},height:{h},duration:.12,ease:"power2.out"}},{L(t):.3f});'); sfx("tick", t)
for k, t in (("u1", 92.0), ("u2", 92.4), ("u3", 92.8)):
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
FIX = {"Nomor": "Nombor", "Amno,": "UMNO,", "Penanalisis": "Penganalisis", "Perguam": "Peguam", "perguam": "Peguam",
       "negara": "Negara", "Tokmat.": "Tok Mat.", "Khairi.": "Khairy.", "Budak-mudak": "Budak muda", "Bosku.": "Bossku.",
       "Case": "Kes", "Semenanjong.": "Semenanjung.", "serawak": "Sarawak", "1-5.": "Satu sampai lima.", "Comment": "Komen",
       "1.": "satu.", "2.": "dua.", "3.": "tiga.", "4.": "empat.", "5.": "lima.", "1.48": "48", "yayasan": "Yayasan", "pengerusi": "Pengerusi"}
MERGE = [("PRU", "16", "PRU16"), ("dia", "lah", "dialah"), ("akal", "budi", "Akalbudi"), ("Putra", "Jaya.", "Putrajaya."), ("Putra", "Jaya?", "Putrajaya?"), ("1", "MDB.", "1MDB:")]
raw = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
AT = {3.55: "Lima", 3.84: "nama.", 30.67: "Peguam?", 65.57: "Jaya?"}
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
HOT = {"tapi", "tak", "boleh", "bertanding.", "dibebaskan.", "cabar", "mahkamah.", "47", "hukuman,", "tamat.", "berundur,", "dipecat", "tertinggi.", "15", "rayuan."}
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
HOTS = [(23.23, 32.9), (70.59, 82.1)]   # red mood
GOLDS = [(82.1, 88.95)]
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
{json.dumps(CUTS + [5.76, 70.59])}.forEach(t => {{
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
sfx("glitch", 70.55)

os.makedirs(os.path.join(ROOT, "compositions"), exist_ok=True)
for sid, st, en in SCENES:
    open(os.path.join(ROOT, "compositions", f"{sid}.html"), "w").write(scene_file(sid, en - st, S[sid]))
open(os.path.join(ROOT, "compositions", "captions.html"), "w").write(CAP)
open(os.path.join(ROOT, "index.html"), "w").write(INDEX)
json.dump({"dur": TOTAL, "events": sorted(SFX, key=lambda e: e[1])}, open(os.path.join(ROOT, "assets", "sfx_events.json"), "w"))
print("groups:", len(groups)); print(" | ".join(" ".join(w["text"] for w in g) for g in groups))

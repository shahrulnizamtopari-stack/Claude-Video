#!/usr/bin/env python3
"""Build index.html + compositions/*.html for calon-pm-ph-video ("PILIH CALON · PH", character-select look).

All beat times are absolute VO times from assets/transcript.json; each scene converts them to local time.
Captions use the user's script text (assets/script.txt), timed by aligning it to the transcript.
Also writes assets/sfx_events.json for tools/make_sfx.py.
"""
import json, os, re, difflib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO_DUR = 57.97
TOTAL = 60.5
SCENES = [  # id, start, end
    ("hook", 0.0, 11.45), ("amirudin", 11.45, 18.2), ("akmal", 18.2, 24.95), ("matsabu", 24.95, 29.7),
    ("loke", 29.7, 38.6), ("nurul", 38.6, 55.25), ("cta", 55.25, TOTAL),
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


GREEN = "#2ecc71"

# ---------------------------------------------------------------- 1 HOOK
ROSTER = ["amirudin", "akmal", "matsabu", "loke", "nurul"]
slots = "".join(
    f'<div class="slot" id="hook-s{i}" style="left:{i*196}px"><div class="sk"></div><img src="{PH}{k}-sil.png" alt=""><span class="n">0{i+1}</span></div>'
    for i, k in enumerate(ROSTER))
S["hook"] = dict(css=r"""
#hook-pick { position:absolute; left:0; right:0; top:440px; text-align:center; font:700 38px "JetBrains Mono"; letter-spacing:14px; color:#4fd8ff; }
#hook-t { position:absolute; left:0; right:0; top:500px; text-align:center; font-size:250px; letter-spacing:-8px; }
#hook-sub { position:absolute; left:0; right:0; top:760px; text-align:center; font-size:68px; color:#ffc83d; letter-spacing:-1px; }
#hook-c { left:50%; top:1250px; color:#fff; margin-left:-260px; }
#hook-ro { position:absolute; left:60px; width:960px; top:960px; height:250px; }
#root .slot { position:absolute; top:0; width:180px; height:250px; overflow:hidden; }
#root .slot .sk { position:absolute; inset:0; border:5px solid #2b3466; background:#11163a; transform:skewX(-8deg); }
#root .slot img { position:absolute; left:-20px; top:22px; width:220px; height:300px; object-fit:cover; object-position:50% 0; }
#root .slot .n { position:absolute; left:14px; bottom:8px; font:900 italic 40px "Inter"; }
#hook-x { position:absolute; left:784px; top:0; width:180px; height:250px; }
#hook-x .sk { position:absolute; inset:0; border:6px solid #ff2d55; background:rgba(255,45,85,.22); transform:skewX(-8deg); }
#hook-x .c { position:absolute; left:0; right:0; top:50px; text-align:center; font:900 140px "Inter"; color:#ff2d55; line-height:1; }
#hook-w { position:absolute; left:0; right:0; top:1250px; text-align:center; font-size:80px; color:#ff2d55; }
""", html=f"""
<div class="hud"><span class="l">PRU16 · MOD: CALON PM</span><span class="r">PH</span></div>
<div id="hook-pick">— PILIH —</div>
<div class="k" id="hook-t">CALON</div>
<div class="k" id="hook-sub">PERDANA MENTERI · PH</div>
<div class="chip" id="hook-c">JIKA BUKAN ANWAR…</div>
<div id="hook-ro">{slots}<div id="hook-x" data-layout-allow-overlap><div class="sk"></div><div class="c">!</div></div></div>
<div class="k" id="hook-w">⚠ PALING KONTROVERSI</div>
""", js="")
hj = ['tl.fromTo("#hook-t",{opacity:0,scale:1.6},{opacity:1,scale:1,duration:.3,ease:"power4.out"},0.1);',
      'tl.fromTo("#hook-pick",{opacity:0,y:-20},{opacity:1,y:0,duration:.3},0.3);',
      'tl.fromTo("#hook-c",{opacity:0,y:20},{opacity:1,y:0,duration:.25},0.32);',
      'tl.to("#hook-c",{opacity:0,duration:.2},5.9);',
      'tl.fromTo("#hook-sub",{opacity:0,y:30},{opacity:1,y:0,duration:.35,ease:"power3.out"},2.0);',
      'tl.fromTo("#hook-x",{opacity:0,scale:1.5},{opacity:1,scale:1,duration:.2,ease:"power4.out"},9.23);',
      'tl.fromTo("#hook-w",{opacity:0,scale:1.4},{opacity:1,scale:1,duration:.22,ease:"power4.out"},10.67);',
      'tl.to("#hook-ro",{x:14,duration:.04,yoyo:true,repeat:7,ease:"none"},10.7);']
sfx("slam", 0.1); sfx("blip", 0.32); sfx("whoosh", 2.0); sfx("glitch", 9.2); sfx("impact_s", 9.23); sfx("impact", 10.67)
for i in range(5):
    t = 6.19 + i * 0.14
    hj.append(f'tl.fromTo("#hook-s{i}",{{opacity:0,y:60}},{{opacity:.3,y:0,duration:.4,ease:"power2.out"}},{0.5+i*0.08:.2f});')
    hj.append(f'tl.to("#hook-s{i}",{{opacity:1,duration:.08}},{t:.2f});')
    hj.append(f'tl.fromTo("#hook-s{i} img",{{scale:1.15}},{{scale:1,duration:.25,ease:"back.out(2)"}},{t:.2f});')
    sfx("blip", t)
S["hook"]["js"] = "\n".join(hj)

# ---------------------------------------------------------------- 2 AMIRUDIN
L = lambda t: local("amirudin", t)
S["amirudin"] = card("amirudin", 1, "amirudin", "AMIRUDIN SHARI", "MENTERI BESAR SELANGOR",
    [("PENGALAMAN MB", 85, CYAN, 13.47), ("PENTAS PUSAT", 30, GOLD, 16.54)], 15.68,
    "MAMPU TADBIR SELURUH MALAYSIA?", name_size=86,
    beats=dict(hudl="MB SELANGOR", hudr="▲ 2 PENGGAL", name=12.16),
    extra_html='<div class="chip" id="am-c1" style="left:60px;top:760px;color:#4fd8ff">2 PENGGAL · SELANGOR</div>',
    extra_js=f'tl.fromTo("#am-c1",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:.2}},{L(13.47)});')
sfx("blip", 13.47)

# ---------------------------------------------------------------- 3 AKMAL
L = lambda t: local("akmal", t)
S["akmal"] = card("akmal", 2, "akmal", "AKMAL NASRULLAH", "MENTERI EKONOMI · PKR",
    [("GENERASI MUDA", 95, GOLD, 21.56), ("JAM TERBANG", 35, CYAN, 23.97)], 22.88,
    "SUDAH BERSEDIA PIMPIN NEGARA?", tapi_lbl="SOALNYA…", left_in=True, name_size=84,
    beats=dict(hudl="MENTERI EKONOMI", hudr="★ MUKA BARU", name=18.79))

# ---------------------------------------------------------------- 4 MAT SABU
L = lambda t: local("matsabu", t)
S["matsabu"] = card("matsabu", 3, "matsabu", "MAT SABU", "PRESIDEN AMANAH",
    [("PENGALAMAN", 100, GOLD, 27.89)], 27.46,
    "BERPULUH TAHUN DALAM POLITIK", tapi_lbl="VETERAN…", tapi_col=GOLD, tapi_fg="#0a0d1f",
    beats=dict(hudl="PRESIDEN AMANAH", hudr="▲ VETERAN", name=25.68))

# ---------------------------------------------------------------- 5 LOKE
L = lambda t: local("loke", t)
S["loke"] = card("loke", 4, "loke", "ANTHONY LOKE", "SETIAUSAHA AGUNG DAP",
    [("JAWATAN", 85, CYAN, 31.45)], 36.72,
    "RAKYAT DAH BERSEDIA?", left_in=True,
    beats=dict(hudl="SU AGUNG DAP", hudr="", name=30.32),
    extra_html='<div class="chip" id="lk-c1" style="left:60px;top:760px;color:#ffc83d">⚖ PERLEMBAGAAN: TIADA SYARAT BANGSA</div>',
    extra_js=f'tl.fromTo("#lk-c1",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:.2}},{L(33.24)});')
sfx("blip", 33.24)

# ---------------------------------------------------------------- 6 NURUL IZZAH (twist)
L = lambda t: local("nurul", t)
S["nurul"] = card("nurul", 5, "nurul", "NURUL IZZAH ANWAR", "TIMB. PRESIDEN PKR · ANAK ANWAR",
    [("JAWATAN PARTI", 90, CYAN, 41.06), ("KERUSI DEWAN", 4, RED, 46.47)], 44.44,
    "PERLU MENANG KERUSI DULU", tapi_lbl="NAMUN…", name_size=74,
    beats=dict(hudl="NAMA TERAKHIR", hudr="", name=39.61,
      ph_extra=f'<img id="nurul-sil" src="{PH}nurul-sil.png" alt="">'),
    extra_html='<div class="k" id="nu-q" style="position:absolute;left:0;right:0;top:420px;text-align:center;font-size:420px;color:rgba(255,45,85,.55)">?</div>'
               '<div class="mono" id="nu-un" style="position:absolute;right:64px;top:196px;font-size:28px;letter-spacing:3px;color:#ff2d55">⚠ KONTROVERSI</div>'
               '<div class="chip" id="nu-c1" style="left:60px;top:420px;color:#ffc83d">AYAH → ANAK?</div>'
               '<div class="k" id="nu-b1" style="position:absolute;left:60px;top:820px;font-size:62px;padding:14px 24px;border:5px solid #4fd8ff;color:#4fd8ff;background:rgba(10,13,31,.88)">REFORMASI?</div>'
               '<div class="k" id="nu-b2" style="position:absolute;left:600px;top:820px;font-size:62px;padding:14px 24px;border:5px solid #ff2d55;color:#ff2d55;background:rgba(10,13,31,.88)">DINASTI?</div>',
    extra_js="\n".join([
      f'tl.fromTo("#nurul-img",{{opacity:0}},{{opacity:1,duration:.25}},{L(39.61)});',
      f'tl.fromTo("#nurul-sil",{{opacity:1}},{{opacity:0,duration:.25}},{L(39.61)});',
      f'tl.fromTo("#nu-q",{{opacity:1,scale:1}},{{opacity:0,scale:1.6,duration:.3}},{L(39.61)});',
      f'tl.fromTo("#nu-un",{{opacity:0}},{{opacity:1,duration:.15}},{L(39.61)});',
      f'tl.fromTo("#nu-c1",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:.2}},{L(48.9)});',
      f'tl.to("#nurul-img",{{opacity:.55,duration:.3}},{L(51.9)});',
      f'tl.fromTo("#nu-b1",{{opacity:0,scale:1.3}},{{opacity:1,scale:1,duration:.2,ease:"back.out(2)"}},{L(52.82)});',
      f'tl.fromTo("#nu-b2",{{opacity:0,scale:1.3}},{{opacity:1,scale:1,duration:.2,ease:"back.out(2)"}},{L(54.4)});',
      f'tl.to("#nu-b2",{{x:10,duration:.04,yoyo:true,repeat:5,ease:"none"}},{L(54.6)});',
    ]))
sfx("unlock", 39.61); sfx("pop", 48.9); sfx("blip", 52.82); sfx("impact_s", 54.4)

# ---------------------------------------------------------------- 7 CTA
NAMES = ["AMIRUDIN", "AKMAL", "MAT SABU", "LOKE", "NURUL IZZAH"]
pos = [(60, 720, 306, 330), (387, 720, 306, 330), (714, 720, 306, 330), (60, 1075, 470, 300), (550, 1075, 470, 300)]
cells = []
for i, (k, (x, y, w, h)) in enumerate(zip(ROSTER, pos)):
    cells.append(f'<div class="cs" id="cta-s{i}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><div class="sk"></div>'
                 f'<img src="{PH}{k}-cut.png" alt=""><span class="n"><b>0{i+1}</b><br>{NAMES[i]}</span></div>')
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
<div class="hud"><span class="l">PRU16 · MOD: CALON PM · PH</span></div>
<div id="cta-tm">⏱ <span id="cta-tv">10</span></div>
<div class="k" id="cta-a">KAU PILIH</div>
<div class="k" id="cta-b">SIAPA?</div>
{''.join(cells)}
<div id="cta-cur" data-layout-allow-overlap style="left:60px;top:720px;width:306px;height:330px"></div>
<div class="bub" id="cta-u1" style="left:640px;top:1400px">5!!</div>
<div class="bub" id="cta-u2" style="left:90px;top:1400px">1 je 🔥</div>
<div class="bub" id="cta-u3" style="left:380px;top:1400px">4</div>
""", js="")
L = lambda t: local("cta", t)
cj = [f'tl.fromTo("#cta-a",{{opacity:0,y:-30}},{{opacity:1,y:0,duration:.25}},{L(55.32)});',
      f'tl.fromTo("#cta-b",{{opacity:0,scale:1.5}},{{opacity:1,scale:1,duration:.25,ease:"power4.out"}},{L(56.72)});',
      'tl.fromTo("#cta-cur",{opacity:0},{opacity:1,duration:.1},0.6);',
      f'const C={{v:10}};const ce=document.getElementById("cta-tv");tl.fromTo(C,{{v:10}},{{v:5,duration:5.0,ease:"none",onUpdate:()=>{{ce.textContent=Math.ceil(C.v);}}}},0.2);']
sfx("slam", 56.72)
for i in range(5):
    t = 55.35 + i * 0.12
    cj.append(f'tl.fromTo("#cta-s{i}",{{opacity:0,scale:.7}},{{opacity:1,scale:1,duration:.25,ease:"back.out(2)"}},{L(t):.3f});'); sfx("blip", t)
seq = [0, 1, 2, 3, 4, 0, 1, 2, 3, 4]
for j, i in enumerate(seq):
    t = 56.0 + j * 0.28
    x, y, w, h = pos[i]
    cj.append(f'tl.to("#cta-cur",{{x:{x-60},y:{y-720},width:{w},height:{h},duration:.12,ease:"power2.out"}},{L(t):.3f});'); sfx("tick", t)
for k, t in (("u1", 57.7), ("u2", 58.0), ("u3", 58.3)):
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
# Text comes from the user's script; times from the transcript, matched word by word.
raw = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
script = open(os.path.join(ROOT, "assets", "script.txt")).read().split()
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
sm = difflib.SequenceMatcher(None, [norm(w) for w in script], [norm(w["text"]) for w in raw], autojunk=False)
tm = {}
for tag, a0, a1, b0, b1 in sm.get_opcodes():
    if tag == "equal" or (tag == "replace" and a1 - a0 == b1 - b0):
        for k in range(a1 - a0): tm[a0 + k] = (raw[b0 + k]["start"], raw[b0 + k]["end"])
    elif tag == "replace":   # spread the script words over the matched transcript span
        s0, s1 = raw[b0]["start"], raw[b1 - 1]["end"]; n = a1 - a0
        for k in range(n): tm[a0 + k] = (s0 + (s1 - s0) * k / n, s0 + (s1 - s0) * (k + 1) / n)
missing = [i for i in range(len(script)) if i not in tm]
for i in missing:   # interpolate between neighbours
    p = max([j for j in tm if j < i], default=None); q = min([j for j in tm if j > i], default=None)
    a = tm[p][1] if p is not None else 0.05; b = tm[q][0] if q is not None else a + 0.3
    tm[i] = (a, max(a + 0.1, b))
W_ = [dict(text=w, start=tm[i][0], end=tm[i][1]) for i, w in enumerate(script)]
if missing: print("interpolated:", [script[i] for i in missing])
HOT = {"tapi", "kontroversi!", "mampukah", "bersediakah", "bersedia?", "dinasti?", "namun,", "terlebih", "dahulu.", "politik"}
MAXC = 19
def Lw(ws): return len(" ".join(x["text"] for x in ws))
def split_bal(ws):
    if Lw(ws) <= MAXC or len(ws) == 1: return [ws]
    best = min(range(1, len(ws)), key=lambda k: max(Lw(ws[:k]), Lw(ws[k:])) + (8 if ws[k-1]["text"].lower() in ("di", "ke", "dan", "yang", "untuk", "dalam") else 0))
    return split_bal(ws[:best]) + split_bal(ws[best:])
sents, cur = [], []
for i, w in enumerate(W_):
    cur.append(w); nxt = W_[i+1] if i + 1 < len(W_) else None
    if nxt is None or re.search(r"[.?:!…]$", w["text"]) or nxt["start"] - w["end"] > 0.35:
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
HOTS = [(9.23, 11.45), (36.72, 38.6), (44.44, 55.25)]   # red mood
GOLDS = [(27.46, 29.7)]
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
{json.dumps(CUTS + [39.61])}.forEach(t => {{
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

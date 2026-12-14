#!/usr/bin/env python3
"""Build index.html + compositions/*.html for sara-video ("SARA Bulanan Hangus 31.12").

Look: the PRU16 video (dark navy-black, faint grid, spaced small labels, blue/red/white pills, glass cards,
one centred caption line), restricted to blue, red, black and white.
All times come from the voiceover transcript (assets/transcript.json). Inside a scene, beats are local
seconds (absolute word time - scene start).
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO_LEN = 50.72
TOTAL = 53.5
DAYS = 19
SCENES = [  # id, start, duration
    ("hook", 0.0, 4.62),
    ("tanya", 4.62, 2.18),
    ("siapa", 6.80, 4.65),
    ("berapa", 11.45, 5.65),
    ("timbun", 17.10, 6.65),
    ("luput", 23.75, 5.95),
    ("guna", 29.70, 5.70),
    ("beli", 35.40, 5.70),
    ("cara", 41.10, 6.15),
    ("share", 47.25, TOTAL - 47.25),
]
ST = {sid: st for sid, st, _ in SCENES}
def L(sid, t):  # absolute VO time -> local scene time
    return round(t - ST[sid], 3)

BLUE, BLUE2, RED, INK, DIM, DIM2 = "#2f6bff", "#5b8cff", "#e5484d", "#eef0ff", "#8a93ad", "#5b6582"

BASE_CSS = r"""
#root { position:absolute; inset:0; color:#eef0ff; font-family:"Inter",sans-serif; }
#root .cam { position:absolute; inset:0; }
#root .kick { position:absolute; left:0; right:0; top:318px; text-align:center; font:900 28px "Inter"; letter-spacing:9px; color:#8a93ad; }
#root .c { position:absolute; left:0; right:0; text-align:center; }
#root .pill { display:inline-block; font:900 30px "Inter"; letter-spacing:2px; color:#fff; padding:18px 38px; border-radius:60px; white-space:nowrap; }
#root .pb { background:#2f6bff; box-shadow:0 0 48px rgba(47,107,255,.55); }
#root .pr { background:#e5484d; box-shadow:0 0 48px rgba(229,72,77,.5); }
#root .pw { background:#fff; color:#0a0f1f; box-shadow:0 0 40px rgba(255,255,255,.36); }
#root .glass { position:absolute; background:rgba(14,18,32,.82); border:2px solid rgba(255,255,255,.09); border-radius:32px; box-shadow:0 24px 70px rgba(0,0,0,.45); }
#root .check { display:inline-block; width:46px; height:46px; text-align:center; border-radius:50%; background:#2f6bff; font:900 24px "Inter"; line-height:46px; color:#fff; box-shadow:0 0 0 5px rgba(255,255,255,.85); }
#root .note { position:absolute; left:0; right:0; text-align:center; font:700 28px "Inter"; color:#5b6582; letter-spacing:1px; }
"""

def card(cid, x, y, w, bal="RM0.00"):
    k = w / 260
    p = lambda v: f"{v*k:.0f}px"
    return f"""<div class="glass mycard" id="{cid}" style="left:{x}px;top:{y}px;width:{w}px;height:{w*.63:.0f}px;border-radius:{p(14)};border-color:rgba(91,140,255,.6);
 background:linear-gradient(135deg,rgba(32,46,86,.95),rgba(12,17,34,.95));box-shadow:0 0 110px rgba(47,107,255,.35),0 40px 100px rgba(0,0,0,.55)">
 <div style="position:absolute;left:{p(14)};top:{p(12)};font:900 {p(7.5)} Inter;letter-spacing:{p(2)};color:#8a93ad">KAD PENGENALAN</div>
 <div style="position:absolute;left:{p(16)};top:{p(36)};width:{p(34)};height:{p(26)};border-radius:{p(5)};background:linear-gradient(135deg,#e9edf7,#8a93ad)"></div>
 <div style="position:absolute;right:{p(16)};top:{p(30)};width:{p(50)};height:{p(60)};border-radius:{p(6)};background:#1d2948;overflow:hidden"><svg width="100%" height="100%" viewBox="0 0 50 60"><circle cx="25" cy="22" r="10" fill="#33456f"/><path d="M6 60c2-14 9-19 19-19s17 5 19 19" fill="#33456f"/></svg></div>
 <div style="position:absolute;left:{p(16)};top:{p(74)};width:{p(100)};height:{p(5)};border-radius:{p(3)};background:#2a3863"></div>
 <div style="position:absolute;left:{p(16)};top:{p(84)};width:{p(70)};height:{p(5)};border-radius:{p(3)};background:#2a3863"></div>
 <div style="position:absolute;left:{p(16)};bottom:{p(12)};font:700 {p(8.5)} 'JetBrains Mono';color:#3e4d77">XXXXXX-XX-XXXX</div>
 <div style="position:absolute;right:{p(12)};bottom:{p(8)};text-align:right"><div style="font:900 {p(7)} Inter;letter-spacing:{p(2)};color:#8a93ad">BAKI SARA</div>
  <div class="bal" id="{cid}-bal" style="font:900 {p(20)} Inter;letter-spacing:-1px;color:#fff">{bal}</div></div>
</div>"""

def count_js(sel, a, b, t, d, fmt, ease="power2.out"):
    """Tween a number into textContent. fmt is a JS expression of v."""
    return (f'{{const el=document.querySelector("{sel}");const o={{v:{a}}};'
            f'tl.fromTo(o,{{v:{a}}},{{v:{b},duration:{d},ease:"{ease}",onUpdate:()=>{{const v=o.v;el.textContent={fmt};}}}},{t});}}\n')

def pop(sel, t, s=1.35, d=.32):
    return f'tl.fromTo("{sel}",{{opacity:0,scale:{s}}},{{opacity:1,scale:1,duration:{d},ease:"back.out(2.2)"}},{t});\n'
def rise(sel, t, y=60, d=.45):
    return f'tl.fromTo("{sel}",{{opacity:0,y:{y}}},{{opacity:1,y:0,duration:{d},ease:"power3.out"}},{t});\n'

S = {}

# ------------------------------------------------------------------ 01 HOOK
S["hook"] = dict(css=r"""
#hook-sub { top:372px; font:900 26px "Inter"; letter-spacing:4px; color:#5b8cff; }
#hook-p { top:1030px; }
#hook-glow { position:absolute; left:140px; top:380px; width:800px; height:700px; background:radial-gradient(ellipse at center,rgba(47,107,255,.35),transparent 65%); }
""", html=f"""
<div id="hook-glow"></div>
<div class="kick" id="hook-k">BAKI SARA BULANAN</div>
<div class="c" id="hook-sub">PENERIMA STR 2026</div>
{card("hook-card", 160, 480, 760, "RM0.00")}
<div class="c" id="hook-p"><span class="pill pr" style="font-size:40px;padding:22px 50px">HANGUS 31.12</span></div>
""", js=
    'tl.set("#hook-card",{x:0,y:0,rotationX:0,rotationY:-6,transformPerspective:1400},0);\n'
    'tl.to("#hook-card",{scale:1.04,duration:3.9,ease:"none"},0);\n'
    'tl.to("#hook-card",{rotationY:6,duration:3.8,ease:"sine.inOut"},0.8);\n'
    + count_js("#hook-card-bal", 0, 600, 0.45, 1.6, '"RM"+v.toFixed(2)')
    + 'tl.fromTo("#hook-glow",{opacity:.4},{opacity:1,duration:1.6},0.45);\n'
    + pop("#hook-p", L("hook", 3.6), 1.6, .3)
    + 'tl.to("#hook-card-bal",{color:"#e5484d",duration:.2},3.98);\n'
    + 'tl.to("#hook-card",{x:12,duration:.04,yoyo:true,repeat:7,ease:"none"},4.0);\n'
)

# ------------------------------------------------------------------ 02 RAMAI TANYA
comments = [("SARA bulanan tu kena habiskan ke?", 100, 430, 0.0),
            ("Tak habis, bawa ke tahun depan kot?", 190, 640, 0.4),
            ("Simpan dulu la, tahun depan guna.", 120, 850, 0.85)]
S["tanya"] = dict(css=r"""
#root .cm { position:absolute; width:800px; padding:30px 36px; }
#root .cm .h { display:flex; gap:20px; align-items:center; }
#root .cm .av { width:58px; height:58px; border-radius:50%; background:#2a3557; }
#root .cm .n { font:700 28px "Inter"; color:#c9cfe2; } #root .cm .s { font:400 24px "Inter"; color:#5b6582; margin-top:2px; }
#root .cm .t { font:700 40px "Inter"; margin-top:18px; line-height:1.25; }
#tanya-note { top:1080px; }
""", html='<div class="kick" id="tanya-k">KAT THREADS, RAMAI INGAT…</div>\n' + "\n".join(
    f'<div class="glass cm" id="tanya-c{i}" style="left:{x}px;top:{y}px"><div class="h"><div class="av"></div><div><div class="n">netizen</div><div class="s">baru sahaja</div></div></div><div class="t">{t}</div></div>'
    for i, (t, x, y, _) in enumerate(comments)) + '\n<div class="note" id="tanya-note">*ilustrasi berdasarkan komen netizen</div>',
js='tl.fromTo("#tanya-k",{opacity:0},{opacity:1,duration:.25},0);\n' + "".join(
    f'tl.fromTo("#tanya-c{i}",{{opacity:0,x:{-90 if i % 2 == 0 else 90},scale:.96}},{{opacity:1,x:0,scale:1,duration:.4,ease:"power3.out"}},{t});\n'
    for i, (_, _, _, t) in enumerate(comments)) + 'tl.fromTo("#tanya-note",{opacity:0},{opacity:1,duration:.3},0.5);\n')

# ------------------------------------------------------------------ 03 SIAPA DAPAT
MON = ["JAN", "FEB", "MAC", "APR", "MEI", "JUN", "JUL", "OGO", "SEP", "OKT", "NOV", "DIS"]
mon_t = [round(L("siapa", 9.65) + i * (L("siapa", 11.0) - L("siapa", 9.65)) / 11, 3) for i in range(12)]
S["siapa"] = dict(css=r"""
#siapa-n { top:390px; font:900 200px "Inter"; letter-spacing:-8px; line-height:1; }
#siapa-s { top:610px; font:900 28px "Inter"; letter-spacing:5px; color:#8a93ad; }
#siapa-grid { position:absolute; left:100px; top:700px; width:880px; height:330px; }
#root .mp { position:absolute; width:202px; height:92px; border-radius:60px; border:3px solid rgba(91,140,255,.35); background:rgba(47,107,255,.06);
  text-align:center; font:900 30px "Inter"; line-height:86px; letter-spacing:3px; color:#5b6582; }
#root .mp .on { position:absolute; inset:-3px; border-radius:60px; border:3px solid #5b8cff; background:rgba(47,107,255,.28); color:#fff; opacity:0; }
""", html='<div class="kick" id="siapa-k">SARA BULANAN 2026</div>\n<div class="c" id="siapa-n">~0 JUTA</div>\n<div class="c" id="siapa-s">PENERIMA STR · KEMENTERIAN KEWANGAN</div>\n<div id="siapa-grid">'
    + "".join(f'<div class="mp" id="siapa-m{i}" style="left:{(i%4)*226}px;top:{(i//4)*118}px">{m}<div class="on" id="siapa-o{i}">{m}</div></div>' for i, m in enumerate(MON)) + '</div>',
js='tl.fromTo("#siapa-k",{opacity:0},{opacity:1,duration:.25},0);\n'
   + rise("#siapa-n", 0.05, 40, .4) + rise("#siapa-s", 0.25, 20, .35)
   + 'tl.fromTo("#siapa-grid",{opacity:0,y:40},{opacity:1,y:0,duration:.45,ease:"power3.out"},0.3);\n'
   + count_js("#siapa-n", 0, 9, L("siapa", 8.6), 0.7, '"~"+Math.round(v)+" JUTA"')
   + 'tl.fromTo("#siapa-n",{scale:1},{scale:1.06,duration:.14,yoyo:true,repeat:1},' + str(L("siapa", 9.3)) + ');\n'
   + "".join(f'tl.fromTo("#siapa-o{i}",{{opacity:0}},{{opacity:1,duration:.12}},{t});tl.fromTo("#siapa-m{i}",{{scale:1.12}},{{scale:1,duration:.3,ease:"power2.out"}},{t});\n' for i, t in enumerate(mon_t))
   + f'tl.to("#siapa-o11",{{boxShadow:"0 0 60px rgba(47,107,255,.9)",background:"#2f6bff",duration:.25}},{mon_t[-1]+.1});\n')

# ------------------------------------------------------------------ 04 BERAPA SEBULAN
R = [("ISI RUMAH", 100, "RM200", 11.53), ("BUJANG 21–59", 50, "RM100", 13.49), ("WARGA EMAS*", 50, "RM150", 14.24)]
S["berapa"] = dict(css=r"""
#root .row { position:absolute; left:90px; width:900px; height:176px; }
#root .row .lb { position:absolute; left:44px; top:34px; font:900 24px "Inter"; letter-spacing:6px; color:#8a93ad; }
#root .row .am { position:absolute; left:44px; top:68px; font:900 78px "Inter"; letter-spacing:-3px; }
#root .row .pm { font:700 28px "Inter"; letter-spacing:0; color:#8a93ad; }
#root .row .ek { position:absolute; right:40px; top:30px; text-align:center; width:220px; }
#root .row .ek .pill { font-size:36px; padding:16px 34px; }
#root .row .ek .el { font:900 28px "Inter"; letter-spacing:5px; color:#fff; margin-top:14px; }
#berapa-note { top:1060px; }
""", html='<div class="kick" id="berapa-k">BERAPA SEBULAN?</div>\n' + "\n".join(
    f'<div class="glass row" id="berapa-r{i}" style="top:{420+i*206}px"><div class="lb">{lb}</div><div class="am"><span id="berapa-a{i}">RM0</span><span class="pm"> /bulan</span></div>'
    f'<div class="ek" id="berapa-e{i}"><span class="pill pw">{ek}</span><div class="el">eKASIH</div></div></div>'
    for i, (lb, a, ek, _) in enumerate(R)) + '\n<div class="note" id="berapa-note">*warga emas tiada pasangan · sumber: FAQ SARA 2026, LHDN</div>',
js='tl.fromTo("#berapa-k",{opacity:0},{opacity:1,duration:.25},0);\n' + "".join(
    f'tl.fromTo("#berapa-r{i}",{{opacity:0,x:-120}},{{opacity:1,x:0,duration:.45,ease:"power3.out"}},{max(0.05, L("berapa", t) - .1)});\n'
    + count_js(f"#berapa-a{i}", 0, a, max(0.1, L("berapa", t)), .6, '"RM"+Math.round(v)')
    + f'tl.set("#berapa-e{i}",{{opacity:0}},0);' + pop(f"#berapa-e{i}", round(L("berapa", 15.85) + i * .14, 3), 1.5, .35)
    for i, (_, a, _, t) in enumerate(R)) + 'tl.fromTo("#berapa-note",{opacity:0},{opacity:1,duration:.3},3.0);\n')

# ------------------------------------------------------------------ 05 BAKI BERTIMBUN
b0, b1 = L("timbun", 19.6), L("timbun", 22.75)
bt = [round(b0 + i * (b1 - b0) / 11, 3) for i in range(12)]
S["timbun"] = dict(css=r"""
#timbun-p { top:400px; }
#timbun-n { top:500px; font:900 190px "Inter"; letter-spacing:-8px; line-height:1; color:#5b8cff; }
#timbun-bars { position:absolute; left:100px; top:730px; width:880px; height:360px; }
#root .bar { position:absolute; bottom:0; width:58px; border-radius:12px 12px 3px 3px; transform-origin:50% 100%; }
#timbun-ax { position:absolute; left:100px; width:880px; top:1108px; font:900 28px "Inter"; letter-spacing:4px; color:#8a93ad; }
#timbun-ax span { position:absolute; top:0; }
""", html='<div class="kick" id="timbun-k">CONTOH: BUJANG · RM50 SEBULAN</div>\n'
    '<div class="c" id="timbun-p"><span class="pill pw">✓ BAKI DIBAWA KE BULAN DEPAN</span></div>\n<div class="c" id="timbun-n">RM50</div>\n<div id="timbun-bars">'
    + "".join(f'<div class="bar" id="timbun-b{i}" style="left:{i*74}px;height:{30*(i+1)}px;background:{BLUE if i < 6 else RED};opacity:{.6+i*.033:.2f}"></div>' for i in range(12))
    + '</div>\n<div id="timbun-ax"><span style="left:4px">JAN</span><span style="left:372px">JUN</span><span style="left:818px">DIS</span></div>',
js='tl.fromTo("#timbun-k",{opacity:0},{opacity:1,duration:.25},0);\n'
   + pop("#timbun-p", L("timbun", 18.25), 1.4, .35) + rise("#timbun-n", 0.1, 30, .4)
   + 'tl.fromTo("#timbun-ax",{opacity:0},{opacity:1,duration:.3},0.3);\n'
   + "".join(f'tl.fromTo("#timbun-b{i}",{{scaleY:0}},{{scaleY:1,duration:.32,ease:"back.out(1.6)"}},{t});\n' for i, t in enumerate(bt))
   + count_js("#timbun-n", 50, 600, bt[0], b1 - bt[0] + .3, '"RM"+(Math.round(v/50)*50)', "none")
   + f'tl.to("#timbun-n",{{color:"#e5484d",textShadow:"0 0 80px rgba(229,72,77,.55)",duration:1.2}},{bt[5]});\n'
   + f'tl.fromTo("#timbun-n",{{scale:1}},{{scale:1.12,duration:.16,yoyo:true,repeat:1}},{b1+.05});\n')

# ------------------------------------------------------------------ 06 LUPUT (jawapan rasmi)
S["luput"] = dict(css=r"""
#luput-p { top:812px; }
#luput-q { left:90px; width:900px; top:910px; padding:40px 50px 36px; }
#luput-q .qm { font:900 90px "Inter"; color:#5b8cff; line-height:.6; height:44px; }
#luput-q .qt { font:700 36px "Inter"; line-height:1.38; text-align:center; }
#luput-q .qs { font:700 22px "Inter"; color:#8a93ad; text-align:center; margin-top:18px; letter-spacing:1px; }
#luput-hl { color:#fff; }
#luput-red { position:absolute; left:0; top:200px; width:1080px; height:900px; background:radial-gradient(ellipse at center,rgba(229,72,77,.4),transparent 62%); }
""", html=f"""
<div id="luput-red"></div>
<div class="kick" id="luput-k">JAWAPAN RASMI</div>
{card("luput-card", 230, 400, 620, "RM600.00")}
<div class="c" id="luput-p"><span class="pill pr">LUPUT 31.12.2026</span></div>
<div class="glass" id="luput-q"><div class="qm">“</div><div class="qt">…sebarang baki elaun yang tidak digunakan sepenuhnya pada akhir tempoh program iaitu 31 Disember 2026 <span id="luput-hl">akan luput secara automatik.</span></div>
<div class="qs">— FAQ SARA 2026, LHDN (HASiL)</div></div>
""", js='tl.fromTo("#luput-k",{opacity:0},{opacity:1,duration:.25},0);\n'
    'tl.set("#luput-red",{opacity:0},0);\n'
    + rise("#luput-card", 0.0, 60, .5) + rise("#luput-q", L("luput", 24.4), 120, .55)
    + count_js("#luput-card-bal", 600, 0, L("luput", 27.68), .68, '"RM"+v.toFixed(2)', "power2.in")
    + f'tl.to("#luput-card-bal",{{color:"#e5484d",duration:.2}},{L("luput", 27.68)});\n'
    + f'tl.to("#luput-card",{{borderColor:"rgba(229,72,77,.85)",boxShadow:"0 0 120px rgba(229,72,77,.5),0 40px 100px rgba(0,0,0,.55)",duration:.3}},{L("luput", 27.7)});\n'
    + f'tl.to("#luput-red",{{opacity:1,duration:.4}},{L("luput", 28.3)});\n'
    + f'tl.fromTo("#luput-card",{{x:0}},{{x:14,duration:.04,yoyo:true,repeat:7,ease:"none"}},{L("luput", 28.36)});\n'
    + 'tl.set("#luput-p",{opacity:0},0);' + pop("#luput-p", L("luput", 28.36), 1.6, .3)
    + f'tl.to("#luput-hl",{{color:"#e5484d",duration:.25}},{L("luput", 28.36)});\n')

# ------------------------------------------------------------------ 07 JANGAN TERTINGGAL
CIRC = 2 * 3.14159265 * 240
S["guna"] = dict(css=r"""
#guna-svg { position:absolute; left:240px; top:410px; overflow:visible; }
#guna-n { position:absolute; left:240px; width:600px; top:655px; text-align:center; font:900 108px "Inter"; letter-spacing:-5px; line-height:1; }
#guna-kau { position:absolute; left:600px; top:368px; }
#guna-note { top:1090px; }
""", html=f"""
<div class="kick" id="guna-k">KADAR PENGGUNAAN · SEPT 2026</div>
<svg id="guna-svg" width="600" height="600" viewBox="0 0 600 600">
 <circle cx="300" cy="300" r="240" stroke="#1a2240" stroke-width="40" fill="none"/>
 <circle id="guna-gap" cx="300" cy="300" r="240" stroke="#e5484d" stroke-width="40" fill="none" opacity="0"/>
 <circle id="guna-arc" cx="300" cy="300" r="240" stroke="#2f6bff" stroke-width="40" fill="none" stroke-dasharray="{CIRC:.1f} {CIRC:.1f}" stroke-dashoffset="{CIRC:.1f}" transform="rotate(-90 300 300)"/>
</svg>
<div id="guna-n">0.0%</div>
<div id="guna-kau"><span class="pill pr">KAU?</span></div>
<div class="note" id="guna-note">RM5.2 BILION DIBELANJA · KEMENTERIAN KEWANGAN</div>
""", js='tl.fromTo("#guna-k",{opacity:0},{opacity:1,duration:.25},0);\n'
    + rise("#guna-svg", 0, 40, .45) + rise("#guna-n", 0.1, 30, .4)
    + f'tl.fromTo("#guna-arc",{{strokeDashoffset:{CIRC:.1f}}},{{strokeDashoffset:{CIRC*0.003+CIRC*0.012:.1f},duration:1.4,ease:"power2.out"}},{L("guna", 31.2)});\n'
    + count_js("#guna-n", 0, 99.7, L("guna", 31.2), 1.4, 'v.toFixed(1)+"%"')
    + f'tl.to("#guna-gap",{{opacity:1,duration:.2}},{L("guna", 32.6)});\n'
    + f'tl.to("#guna-gap",{{opacity:.35,duration:.25,yoyo:true,repeat:5,ease:"sine.inOut"}},{L("guna", 33.0)});\n'
    + 'tl.set("#guna-kau",{opacity:0},0);' + pop("#guna-kau", L("guna", 33.95), 1.7, .32)
    + 'tl.fromTo("#guna-note",{opacity:0},{opacity:1,duration:.3},2.6);\n')

# ------------------------------------------------------------------ 08 BOLEH BELI APA
IC = {"beras": '<path d="M12 22h28l-3 32a4 4 0 0 1-4 4H19a4 4 0 0 1-4-4z"/><path d="M16 22c0-8 20-8 20 0"/>',
      "telur": '<path d="M26 8c9 0 15 16 15 27a15 15 0 0 1-30 0C11 24 17 8 26 8z"/>',
      "minyak": '<rect x="21" y="6" width="10" height="8" rx="2"/><path d="M18 14h16l3 8v32a4 4 0 0 1-4 4H19a4 4 0 0 1-4-4V22z"/>',
      "sabun": '<rect x="10" y="26" width="32" height="26" rx="6"/><circle cx="20" cy="16" r="4"/><circle cx="32" cy="12" r="3"/>',
      "beku": '<path d="M26 8v44M8 30h36M13 17l26 26M39 17L13 43"/>',
      "sekolah": '<path d="M10 24l16-10 16 10-16 10z"/><path d="M16 28v14c6 5 14 5 20 0V28"/><path d="M42 24v14"/>'}
ITEMS = [("beras", "BERAS", 37.35), ("telur", "TELUR", 37.7), ("minyak", "MINYAK", 38.03),
         ("sabun", "MANDI & CUCI", 38.45), ("beku", "SEJUK BEKU", 38.9), ("sekolah", "BARANG SEKOLAH", 39.83)]
S["beli"] = dict(css=r"""
#root .tile { position:absolute; width:280px; height:280px; padding:34px 28px; }
#root .tile .nm { font:900 26px "Inter"; letter-spacing:1px; margin-top:26px; }
#root .tile .ck { position:absolute; right:22px; top:22px; }
#beli-t5 { border-color:rgba(91,140,255,.9); box-shadow:0 0 70px rgba(47,107,255,.5),0 24px 70px rgba(0,0,0,.45); }
#beli-tip { top:1070px; }
""", html='<div class="kick" id="beli-k">15 KATEGORI BARANG ASAS</div>\n' + "\n".join(
    f'<div class="glass tile" id="beli-t{i}" style="left:{90+(i%3)*310}px;top:{410+(i//3)*310}px"><svg width="110" height="130" viewBox="0 0 52 62" fill="none" stroke="{BLUE2 if i == 5 else INK}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round">{IC[k]}</svg>'
    f'<div class="nm">{n}</div><div class="ck" id="beli-c{i}"><span class="check">✓</span></div></div>'
    for i, (k, n, _) in enumerate(ITEMS)) + '\n<div class="c" id="beli-tip"><span class="pill pb">TIP: STOK SEKOLAH 2027</span></div>',
js='tl.fromTo("#beli-k",{opacity:0},{opacity:1,duration:.25},0);\n' + "".join(
    f'tl.set("#beli-t{i}",{{opacity:0}},0);' + pop(f"#beli-t{i}", L("beli", t) - .05, 1.25 if i < 5 else 1.4, .35)
    + f'tl.set("#beli-c{i}",{{opacity:0}},0);' + pop(f"#beli-c{i}", L("beli", t) + .18, 2, .25)
    for i, (_, _, t) in enumerate(ITEMS))
    + f'tl.to("#beli-t5",{{scale:1.07,duration:.3,ease:"power2.out"}},{L("beli", 40.1)});\n'
    + 'tl.set("#beli-tip",{opacity:0},0);' + pop("#beli-tip", L("beli", 39.85), 1.4, .32))

# ------------------------------------------------------------------ 09 CARA (3 langkah)
STEPS = [("01", "Semak baki", "sara.gov.my · resit terakhir", 41.21, 43.44),
         ("02", "Cari label MyKasih", "15,000+ kedai & pasar raya", 43.77, 45.12),
         ("03", "Tunjuk IC sendiri", "di kaunter · lebih baki, bayar sendiri", 45.61, 46.5)]
S["cara"] = dict(css=r"""
#root .st { position:absolute; left:90px; width:900px; height:172px; }
#root .st .no { position:absolute; left:40px; top:48px; width:76px; height:76px; text-align:center; border-radius:50%; border:3px solid #5b8cff; background:rgba(47,107,255,.22); font:900 28px "Inter"; line-height:70px; }
#root .st .tt { position:absolute; left:150px; top:38px; font:900 46px "Inter"; letter-spacing:-1px; }
#root .st .ss { position:absolute; left:150px; top:100px; font:700 26px "Inter"; color:#8a93ad; }
#root .st .ck { position:absolute; right:44px; top:63px; }
#root .ln { position:absolute; left:166px; width:4px; height:48px; background:#2a3863; transform-origin:50% 0; }
""", html='<div class="kick" id="cara-k">SEMPAT LAGI · 3 LANGKAH</div>\n' + "\n".join(
    f'<div class="glass st" id="cara-s{i}" style="top:{420+i*220}px"><div class="no">{n}</div><div class="tt">{t}</div><div class="ss">{s}</div><div class="ck" id="cara-c{i}"><span class="check">✓</span></div></div>'
    + (f'<div class="ln" id="cara-l{i}" style="top:{592+i*220}px"></div>' if i < 2 else "")
    for i, (n, t, s, _, _) in enumerate(STEPS)),
js='tl.fromTo("#cara-k",{opacity:0},{opacity:1,duration:.25},0);\n' + "".join(
    f'tl.set("#cara-s{i}",{{opacity:0}},0);' + rise(f"#cara-s{i}", max(0.05, L("cara", a) - .08), 70, .45)
    + f'tl.set("#cara-c{i}",{{opacity:0}},0);' + pop(f"#cara-c{i}", L("cara", b), 2, .28)
    + (f'tl.fromTo("#cara-l{i}",{{scaleY:0}},{{scaleY:1,duration:.3}},{L("cara", b) + .1});\n' if i < 2 else "")
    for i, (_, _, _, a, b) in enumerate(STEPS)))

# ------------------------------------------------------------------ 10 SHARE (ending baru)
MSG = "Mak, abah, baki SARA dalam IC tu dah guna? Lepas 31 Dis hangus."
S["share"] = dict(css=r"""
#share-h { top:392px; font:900 66px "Inter"; letter-spacing:-2px; }
#share-chat { left:100px; width:880px; top:520px; height:470px; }
#share-chat .hd { position:absolute; left:34px; right:34px; top:26px; height:90px; border-bottom:2px solid rgba(255,255,255,.09); }
#share-chat .av { position:absolute; left:0; top:4px; width:68px; height:68px; border-radius:50%; background:#2f6bff; font:900 22px "Inter"; line-height:68px; text-align:center; }
#share-chat .gn { position:absolute; left:90px; top:6px; font:900 32px "Inter"; }
#share-chat .gm { position:absolute; left:90px; top:46px; font:700 26px "Inter"; color:#8a93ad; }
#share-out { position:absolute; right:34px; top:146px; width:560px; background:#2f6bff; border-radius:30px 30px 6px 30px; padding:24px 30px; font:700 32px "Inter"; line-height:1.35; }
#share-in { position:absolute; left:34px; top:350px; background:#253055; border-radius:30px 30px 30px 6px; padding:22px 30px; font:700 32px "Inter"; }
#share-p1 { top:1050px; } #share-p2 { top:1170px; }
#share-glow { position:absolute; left:100px; top:400px; width:880px; height:800px; background:radial-gradient(ellipse at center,rgba(47,107,255,.32),transparent 65%); }
""", html=f"""
<div id="share-glow"></div>
<div class="kick" id="share-k">SEBELUM 31.12</div>
<div class="c" id="share-h">Mak ayah kau dah guna?</div>
<div class="glass" id="share-chat"><div class="hd"><div class="av">FAM</div><div class="gn">Group Family</div><div class="gm">Mak, Abah, Along +4</div></div>
 <div id="share-out"><span id="share-msg">{MSG}</span></div>
 <div id="share-in">Ye ke? Esok mak pergi.</div></div>
<div class="c" id="share-p1"><span class="pill pb" style="font-size:40px;padding:24px 54px">SHARE KAT FAMILY ↓</span></div>
<div class="c" id="share-p2"><span class="pill pr">● {DAYS} HARI LAGI</span></div>
""", js='tl.fromTo("#share-k",{opacity:0},{opacity:1,duration:.25},0);\n'
    + rise("#share-h", L("share", 47.3), 30, .4) + rise("#share-chat", L("share", 47.9), 100, .5)
    + 'tl.set("#share-out",{opacity:0},0);' + pop("#share-out", L("share", 48.35), 1.15, .3)
    + f'{{const el=document.querySelector("#share-msg");const full={json.dumps(MSG)};const o={{v:0}};'
      f'tl.fromTo(o,{{v:0}},{{v:full.length,duration:.9,ease:"none",onUpdate:()=>{{el.textContent=full.slice(0,Math.round(o.v));}}}},{L("share", 48.35)});}}\n'
    + 'tl.set("#share-in",{opacity:0},0);' + pop("#share-in", L("share", 49.75), 1.2, .3)
    + 'tl.set("#share-p1",{opacity:0},0);' + pop("#share-p1", L("share", 48.95), 1.5, .35)
    + 'tl.set("#share-p2",{opacity:0},0);' + pop("#share-p2", L("share", 50.5), 1.5, .35)
    + 'tl.fromTo("#share-p1",{scale:1},{scale:1.06,duration:.5,yoyo:true,repeat:3,ease:"sine.inOut"},3.7);\n')

# ------------------------------------------------------------------ scene wrapper: entrance, push-in, exit
def scene_file(sid, dur, d):
    last = sid == SCENES[-1][0]
    first = sid == SCENES[0][0]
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

# ------------------------------------------------------------------ CAPTIONS (one centred line, PRU16 style)
words = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
words = words.get("words", words) if isinstance(words, dict) else words
raw = [dict(text=w["text"].strip(), start=w["start"], end=w["end"]) for w in words]
FIX = {"Sara": "SARA", "Mycat": "MyKad", "Ekasi": "eKasih", "dibawak": "dibawa", "Desember,": "Disember,",
       "kementerian": "Kementerian", "keuangan": "Kewangan", "Automatik,": "Automatik.", "Kategori": "kategori",
       "grup": "group", "100": "RM100", "50.": "RM50.", "600": "600", "19": "19", "frozen.": "frozen…"}
W_ = []
i = 0
while i < len(raw):
    t = raw[i]["text"]
    seq = [x["text"] for x in raw[i:i+5]]
    if seq[:5] == ["Sara", "titik", "golf", "titik", "Mai."]:
        W_.append(dict(text="sara.gov.my.", start=raw[i]["start"], end=raw[i+4]["end"])); i += 5; continue
    if seq[:2] == ["Mai", "Kaseh."]:
        W_.append(dict(text="MyKasih.", start=raw[i]["start"], end=raw[i+1]["end"])); i += 2; continue
    W_.append(dict(text=FIX.get(t, t), start=raw[i]["start"], end=raw[i]["end"])); i += 1
KEY_RED = {"hangus.", "19", "bertimbun.", "luput.", "Automatik.", "tertinggal.", "600"}
KEY_BLUE = {"MyKad", "9", "juta", "eKasih", "99.7%", "frozen…", "Barang", "sekolah", "sara.gov.my.", "MyKasih.", "Siap.", "group", "family.",
            "tahun", "depan.", "LHDN"}
def color(t):
    return RED if t in KEY_RED else BLUE2 if t in KEY_BLUE else None
MAXC = 30
def ln(ws): return len(" ".join(x["text"] for x in ws))
def split_bal(ws):
    if ln(ws) <= MAXC or len(ws) == 1: return [ws]
    best = min(range(1, len(ws)), key=lambda k: max(ln(ws[:k]), ln(ws[k:])) + (8 if ws[k-1]["text"].lower() in ("di", "ke", "dan", "yang", "kat") else 0))
    return split_bal(ws[:best]) + split_bal(ws[best:])
sents, cur = [], []
for j, w in enumerate(W_):
    cur.append(w); nxt = W_[j+1] if j + 1 < len(W_) else None
    if nxt is None or re.search(r"[.?…]$", w["text"]) or nxt["start"] - w["end"] > 0.35:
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

# ------------------------------------------------------------------ INDEX (root: background, blobs, top bar, clock pill)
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
#topbar {{ position:absolute; left:64px; top:236px; font:900 28px "Inter"; letter-spacing:5px; color:#8a93ad; z-index:12; }}
#topbar i {{ display:inline-block; width:14px; height:14px; border-radius:50%; background:#e5484d; margin-right:14px; vertical-align:2px; }}
#clock {{ position:absolute; right:56px; top:220px; font:900 28px "Inter"; letter-spacing:2px; color:#fff; background:rgba(229,72,77,.18); border:2px solid rgba(229,72,77,.75); padding:12px 22px; border-radius:60px; z-index:12; }}
#clock i {{ display:inline-block; width:12px; height:12px; border-radius:50%; background:#e5484d; margin-right:10px; vertical-align:1px; }}
#captions {{ z-index:15; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920" data-fps="30">
  <div id="bg" data-layout-ignore></div>
  <div id="grid" data-layout-ignore></div>
  <div class="blob" id="b-blue" data-layout-ignore></div>
  <div class="blob" id="b-red" data-layout-ignore></div>
  <div id="topbar"><i></i>SARA 2026 · ISU SEMASA</div>
  <div id="clock"><i></i>{DAYS} HARI LAGI</div>
{hosts}
  <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}" data-track-index="3" data-track-kind="captions" data-width="1080" data-height="1920"></div>
  <div id="vig" data-layout-ignore></div>
  <audio id="vo" class="clip" src="assets/voiceover.mp3" data-start="0" data-duration="{VO_LEN}" data-track-index="4" data-volume="1"></audio>
  <audio id="sfx" class="clip" src="assets/sfx.wav" data-start="0" data-duration="{TOTAL}" data-track-index="5" data-volume="0.5"></audio>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
// slow drift of the blobs (finite yoyo)
tl.fromTo("#b-blue",{{x:0,y:0}},{{x:260,y:-120,duration:{TOTAL/4:.2f},yoyo:true,repeat:3,ease:"sine.inOut"}},0);
tl.fromTo("#b-red",{{x:0,y:0}},{{x:-220,y:160,duration:{TOTAL/4:.2f},yoyo:true,repeat:3,ease:"sine.inOut"}},0);
// red follows the story: threads doubt, pile-up, the expiry
tl.to("#b-red",{{opacity:.7,duration:.4}},4.6);
tl.to("#b-red",{{opacity:0,duration:.5}},6.8);
tl.to("#b-red",{{opacity:.5,duration:1.2}},20.5);
tl.to("#b-red",{{opacity:0,duration:.4}},23.75);
tl.to("#b-red",{{opacity:1,duration:.4}},28.2);
tl.to("#b-blue",{{opacity:.25,duration:.4}},28.2);
tl.to("#b-red",{{opacity:0,duration:.6}},29.7);
tl.to("#b-blue",{{opacity:1,duration:.6}},29.7);
// clock pill: in, pulse on "sembilan belas hari", flare on "luput"
tl.set("#clock",{{opacity:1,scale:1,backgroundColor:"rgba(229,72,77,.18)"}},0);
tl.to("#clock",{{scale:1.25,duration:.18,yoyo:true,repeat:1,ease:"power2.out"}},3.05);
tl.to("#clock",{{backgroundColor:"rgba(229,72,77,.9)",duration:.25}},3.05);
tl.to("#clock",{{backgroundColor:"rgba(229,72,77,.18)",duration:.6}},3.6);
tl.to("#clock",{{scale:1.2,duration:.16,yoyo:true,repeat:1}},28.36);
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
print("groups:", len(groups)); print(" | ".join(" ".join(w["text"] for w in g) for g in groups))

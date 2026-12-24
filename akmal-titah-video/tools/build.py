#!/usr/bin/env python3
"""Build index.html + compositions/*.html for akmal-titah-video ("Titah Dijunjung?"), MERAH BIRU look.
Builder pattern from sara-video/tools/build.py. Beats are absolute VO seconds converted to local scene time with L().
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO_LEN = 51.68
TOTAL = 54.0
SCENES = [  # id, start, duration
    ("ayat", 0.0, 8.68),
    ("dedah", 8.68, 5.26),
    ("nov", 13.94, 7.61),
    ("titah", 21.55, 8.20),
    ("umno", 29.75, 6.40),
    ("hujah", 36.15, 6.28),
    ("soalan", 42.43, 4.00),
    ("prinsip", 46.43, 2.15),
    ("hayati", 48.58, TOTAL - 48.58),
]
ST = {sid: st for sid, st, _ in SCENES}
def L(sid, t): return round(max(0.02, t - ST[sid]), 3)

BLUE, BLUE2, RED, INK, DIM, DIM2 = "#2f6bff", "#5b8cff", "#e5484d", "#eef0ff", "#8a93ad", "#5b6582"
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
#root .nm { position:absolute; font:900 44px "Inter"; line-height:1.1; white-space:nowrap; }
#root .src { position:absolute; font:700 28px "Inter"; line-height:1.3; color:#8a93ad; white-space:nowrap; }
#root .q { position:absolute; font:900 66px "Inter"; line-height:1.24; letter-spacing:-2px; white-space:nowrap; }
#root .hl { padding:0 14px; background-repeat:no-repeat; background-size:0% 100%; }
"""

def pop(sel, t, s=1.35, d=.32):
    return f'tl.fromTo("{sel}",{{opacity:0,scale:{s}}},{{opacity:1,scale:1,duration:{d},ease:"back.out(2.2)"}},{t});\n'
def rise(sel, t, y=60, d=.45):
    return f'tl.fromTo("{sel}",{{opacity:0,y:{y}}},{{opacity:1,y:0,duration:{d},ease:"power3.out"}},{t});\n'
def hide(sel): return f'tl.set("{sel}",{{opacity:0}},0);'

# ------------------------------------------------------------------ parts
def por(pid, f, x, y, size, ring=BLUE, glow=True):
    sh = f"box-shadow:0 0 0 {max(5, size // 50)}px {ring}" + (f",0 0 {size // 4}px {ring}88" if glow else "")
    return (f'<div class="por" id="{pid}" style="left:{x}px;top:{y}px;width:{size}px;height:{size}px;{sh}">'
            f'<img src="../assets/photos/{f}.jpg"></div>')
PERSON = '<circle cx="50" cy="38" r="18" fill="{c}"/><path d="M14 100c3-26 17-37 36-37s33 11 36 37" fill="{c}"/>'
def hl(hid, txt, col, start=False):
    """highlight box that sweeps open; one span per line so the sweep runs line by line"""
    return (f'<span id="{hid}" class="hl" style="background-image:linear-gradient({col},{col});'
            f'{"margin-left:-14px;" if start else ""}">{txt}</span>')
def sweep(sel, t, d=.3): return f'tl.fromTo("{sel}",{{backgroundSize:"0% 100%"}},{{backgroundSize:"100% 100%",duration:{d},ease:"power2.inOut"}},{t});\n'
def bump(sel, t, s=1.08): return f'tl.fromTo("{sel}",{{scale:1}},{{scale:{s},duration:.14,yoyo:true,repeat:1}},{t});\n'
def shake(sid, t): return f'tl.fromTo("#{sid}-cam",{{x:0}},{{x:14,duration:.035,yoyo:true,repeat:7,ease:"none"}},{t});\n'

def quote_card(p, known):
    """Same card opens (speaker hidden) and closes (speaker shown) the film, so it loops."""
    if known:
        head = por(f"{p}-por", "akmal-sq", 108, 448, 140)
        nm, sub = "AKMAL SALEH", "Ucapan Dasar, 10 Sept 2026"
    else:
        head = (f'<div class="por" id="{p}-por" style="left:108px;top:448px;width:140px;height:140px;box-shadow:0 0 0 5px {DIM2}">'
                f'<svg width="140" height="140" viewBox="0 0 100 100">{PERSON.format(c="#33456f")}</svg></div>')
        nm, sub = "SIAPA?", "Satu ucapan politik, 2026"
    return (f'<div class="glass" id="{p}-card" style="left:60px;top:400px;width:960px;height:780px"></div>{head}'
            f'<div id="{p}-nm" class="nm" style="left:286px;top:470px">{nm}</div><div id="{p}-sub" class="src" style="left:286px;top:532px">{sub}</div>'
            f'<div class="q" id="{p}-q" style="left:112px;top:650px">Apabila memerlukan Raja,<br>{hl(p+"-h1", "titah dijunjung.", BLUE, True)}'
            f'<div style="height:48px"></div>Apabila titah menghalang<br>kepentingan mereka,<br>{hl(p+"-h2", "Raja pula mahu diajar!", RED, True)}</div>')

S = {}
# ------------------------------------------------------------------ 01 AYAT (frame 0 = thumbnail)
S["ayat"] = dict(css="#ayat-p { top:1236px; }", html='<div class="kick">CUBA DENGAR AYAT NI</div>' + quote_card("ayat", False) +
    '<div class="c" id="ayat-p"><span class="pill pw" style="font-size:46px;padding:24px 50px">SIAPA CAKAP?</span></div>',
js=bump("#ayat-nm", 0.35, 1.06) + sweep("#ayat-h1", L("ayat", 2.73), .55) + sweep("#ayat-h2", L("ayat", 6.36), .7) + shake("ayat", L("ayat", 7.32))
   + hide("#ayat-p") + pop("#ayat-p", L("ayat", 7.9), 1.6))

# ------------------------------------------------------------------ 02 DEDAH
S["dedah"] = dict(css="#dedah-p1{top:1036px}#dedah-p2{top:1168px}#dedah-t{top:1290px;position:absolute;left:0;right:0;text-align:center}",
html='<div class="kick">YANG CAKAP</div>' + por("dedah-por", "akmal-wide", 250, 400, 580) +
    '<div class="c" id="dedah-p1"><span class="pill pw" style="font-size:56px;padding:22px 52px">AKMAL SALEH</span></div>'
    '<div class="c" id="dedah-p2"><span class="pill pb">KETUA PEMUDA UMNO</span></div>'
    '<div class="src" id="dedah-t">Ucapan Dasar Pemuda UMNO, 10 Sept 2026 · UMNO Online</div>',
js='tl.fromTo("#dedah-por",{scale:1.35},{scale:1,duration:.4,ease:"back.out(1.8)"},0);\n'
   + 'tl.fromTo("#dedah-por img",{scale:1},{scale:1.1,duration:5,ease:"none"},0);\n'
   + hide("#dedah-p1") + pop("#dedah-p1", L("dedah", 9.13), 1.5) + hide("#dedah-p2") + pop("#dedah-p2", L("dedah", 9.83), 1.5)
   + hide("#dedah-t") + rise("#dedah-t", L("dedah", 11.11), 20, .35))

# ------------------------------------------------------------------ 03 NOVEMBER
S["nov"] = dict(css=r"""
#nov-st { left:0; right:0; top:1130px; text-align:center; position:absolute; }
#nov-st span { display:inline-block; font:900 72px "Inter"; line-height:1; letter-spacing:2px; color:#e5484d; border:8px solid #e5484d; border-radius:20px; padding:22px 40px; background:rgba(8,10,20,.9); }
""", html='<div class="kick">ISU NAJIB</div><div id="nov-b" style="position:absolute;inset:0">'
    '<div class="glass" style="left:60px;top:410px;width:960px;height:640px"></div>' + por("nov-por", "akmal-sq", 108, 458, 140) +
    '<div class="nm" style="left:286px;top:480px">AKMAL SALEH</div><div class="src" style="left:286px;top:542px">Dilaporkan UMNO Online, 7 Nov 2026</div>'
    f'<div class="q" style="left:112px;top:662px;font-size:62px;line-height:1.3">Rujukan ke mahkamah<br>{hl("nov-h1","tidak wajar dijadikan alasan",RED,True)}<br>untuk menangguhkan<br>pelaksanaan titah.</div></div>'
    '<div id="nov-st"><span id="nov-sp">LAPORAN POLIS</span></div>',
js=rise("#nov-b", 0.05, 80, .5) + sweep("#nov-h1", L("nov", 17.65), .75) + hide("#nov-sp")
   + f'tl.fromTo("#nov-sp",{{opacity:0,scale:2.4,rotation:-12}},{{opacity:1,scale:1,rotation:-4,duration:.24,ease:"power4.in"}},{L("nov", 20.22)});\n' + shake("nov", L("nov", 20.46)))

# ------------------------------------------------------------------ 04 TITAH (respectful: no red, no shake)
S["titah"] = dict(css=r"""
#titah-ph { left:60px; top:400px; width:960px; height:400px; overflow:hidden; }
#titah-ph img { width:100%; height:100%; object-fit:cover; filter:grayscale(1) brightness(1.45); }
#titah-d { top:930px; font:900 124px "Inter"; line-height:1; letter-spacing:-4px; }
#titah-a { top:856px; font:900 46px "Inter"; line-height:1.1; } #titah-k { top:926px; font:900 210px "Inter"; line-height:1; letter-spacing:-6px; color:#5b8cff; }
#titah-p { top:1176px; } #titah-s { position:absolute; left:0; right:0; top:1296px; text-align:center; }
""", html='<div class="kick">TITAH AGONG</div><div class="glass" id="titah-ph"><img id="titah-img" src="../assets/photos/istana-crop.jpg"></div>'
    '<div class="c" id="titah-d">24 DISEMBER</div><div class="c" id="titah-a">SEMUA MENTERI &amp; TIMBALAN MENTERI</div><div class="c" id="titah-k">KEKAL</div>'
    '<div class="c" id="titah-p"><span class="pill pw">DEMI KESTABILAN NEGARA</span></div>'
    '<div class="src" id="titah-s">Kenyataan Istana Negara · Bernama, 24 Dis 2026</div>',
js='tl.fromTo("#titah-img",{scale:1},{scale:1.12,duration:8,ease:"none"},0);\n' + pop("#titah-d", 0.06, 1.25) + f'tl.to("#titah-d",{{opacity:0,y:-40,duration:.2}},{L("titah", 24.05)});\n' + hide("#titah-a") + rise("#titah-a", L("titah", 24.25), 40, .4)
   + hide("#titah-k") + pop("#titah-k", L("titah", 26.32), 1.35, .4) + hide("#titah-p") + pop("#titah-p", L("titah", 28.07))
   + 'tl.fromTo("#titah-s",{opacity:0},{opacity:1,duration:.3},.5);\n')

# ------------------------------------------------------------------ 05 UMNO JAWAB
tl_t = [32.05 + i * .16 for i in range(7)] + [33.24 + i * .2 for i in range(5)]
tiles = "".join(f'<div id="umno-t{i}" class="tile" style="left:{110+(i%6)*146}px;top:{876+(i//6)*146}px;background:{RED if i<7 else "#8c2f38"}">'
                f'<svg width="126" height="126" viewBox="0 0 100 100">{PERSON.format(c="#fff")}</svg></div>' for i in range(12))
S["umno"] = dict(css=r"""
#umno-p { top:388px; } #umno-ta { top:502px; font:900 50px "Inter"; line-height:1; color:#8a93ad; }
#umno-n { top:580px; font:900 250px "Inter"; line-height:1; letter-spacing:-8px; color:#e5484d; text-shadow:0 0 80px rgba(229,72,77,.45); }
#root .tile { position:absolute; width:126px; height:126px; border-radius:24px; overflow:hidden; }
#umno-l { top:1196px; font:900 42px "Inter"; line-height:1.1; } #umno-s { position:absolute; left:0; right:0; top:1290px; text-align:center; }
""", html='<div class="kick">JAWAPAN UMNO</div><div class="c" id="umno-p"><span class="pill pb" style="font-size:40px">“JUNJUNG KASIH”</span></div>'
    '<div class="c" id="umno-ta">TAPI…</div><div class="c" id="umno-n">0</div>' + tiles +
    '<div class="c" id="umno-l"><span id="umno-l1">7 MENTERI</span><span id="umno-l2"> + 5 TIMBALAN</span></div>'
    '<div class="src" id="umno-s">Asyraf Wajdi Dusuki, Setiausaha Agung · 24 Dis 2026</div>',
js=hide("#umno-p") + f'tl.set("#umno-p",{{y:330}},0);tl.fromTo("#umno-p",{{opacity:0,scale:2.3}},{{opacity:1,scale:1.6,duration:.34,ease:"back.out(2.2)"}},{L("umno", 30.74)});tl.to("#umno-p",{{y:0,scale:1,duration:.3,ease:"power3.inOut"}},{L("umno", 31.5)});\n' + hide("#umno-ta") + pop("#umno-ta", L("umno", 31.79), 1.6, .25)
   + hide("#umno-n") + 'tl.to("#umno-n",{opacity:1,duration:.12},%s);\n' % L("umno", 31.98)
   + '{const el=document.querySelector("#umno-n");const T=%s;const o={v:0};tl.fromTo(o,{v:0},{v:%s,duration:%s,ease:"none",onUpdate:()=>{el.textContent=T.filter(t=>t<=o.v+1e-6).length;}},0);}\n'
     % (json.dumps([L("umno", t) for t in tl_t]), 6.2, 6.2)
   + "".join(hide(f"#umno-t{i}") + pop(f"#umno-t{i}", L("umno", t), 1.6, .24) for i, t in enumerate(tl_t))
   + hide("#umno-l1") + hide("#umno-l2") + f'tl.to("#umno-l1",{{opacity:1,duration:.2}},{L("umno", 32.45)});tl.to("#umno-l2",{{opacity:1,duration:.2}},{L("umno", 33.53)});\n'
   + 'tl.fromTo("#umno-s",{opacity:0},{opacity:1,duration:.3},.6);\n'
   + bump("#umno-n", L("umno", 35.03), 1.16) + shake("umno", L("umno", 35.03)))

# ------------------------------------------------------------------ 06 HUJAH
ROWS = [("1", "SURAT DAH HANTAR", "Surat rasmi kepada Perdana Menteri", 36.88), ("2", "IKUT PERLEMBAGAAN", "Perkara 43(5) dan 43A(3)", 38.2),
        ("3", "TUNGGU 9 JANUARI", "Perhimpunan Agung UMNO Khas", 40.32)]
S["hujah"] = dict(css='#root .num{position:absolute;left:104px;width:116px;height:116px;border-radius:50%;background:#2f6bff;font:900 56px "Inter";line-height:116px;text-align:center}',
html='<div class="kick">HUJAH UMNO</div>' + "".join(
    f'<div id="hujah-r{i}" style="position:absolute;inset:0"><div class="glass" style="left:60px;top:{420+i*275}px;width:960px;height:240px"></div>'
    f'<div class="num" style="top:{482+i*275}px">{n}</div><div class="nm" id="hujah-a{i}" style="left:262px;top:{480+i*275}px;font-size:56px;letter-spacing:-1px;transform-origin:0 50%">{a}</div>'
    f'<div class="src" style="left:264px;top:{560+i*275}px;font-size:34px">{b}</div></div>' for i, (n, a, b, t) in enumerate(ROWS)),
js="".join(hide(f"#hujah-r{i}") + f'tl.fromTo("#hujah-r{i}",{{opacity:0,x:-120}},{{opacity:1,x:0,duration:.42,ease:"power3.out"}},{L("hujah", t - .1)});\n' for i, (_, _, _, t) in enumerate(ROWS))
   + bump("#hujah-a2", L("hujah", 41.47), 1.07))

# ------------------------------------------------------------------ 07 SOALAN
def half(i, x, pl, k, who):
    return (f'<div id="soal-c{i}" style="position:absolute;inset:0"><div class="glass" style="left:{x}px;top:410px;width:470px;height:350px;border-color:{"rgba(91,140,255,.55)" if k=="pb" else "rgba(229,72,77,.65)"}"></div>'
            f'<div style="position:absolute;left:{x+38}px;top:450px"><span class="pill {k}" style="font-size:28px;padding:18px 30px">{pl}</span></div>'
            f'<div style="position:absolute;left:{x+40}px;top:552px;font:900 44px Inter;line-height:1.15;letter-spacing:-.5px;white-space:nowrap">Titah kena pada<span style="font-size:88px;line-height:1.15;display:block">{who}</span></div></div>')
S["soalan"] = dict(css=r"""
#soal-b { position:absolute; left:590px; top:900px; width:340px; height:200px; border-radius:64px 64px 64px 14px; background:#fff; box-shadow:0 0 50px rgba(255,255,255,.25); transform-origin:0 100%; }
#root .dot { position:absolute; top:84px; width:34px; height:34px; border-radius:50%; background:#0a0f1f; }
""", html='<div class="kick">DULU LAWAN SEKARANG</div>' + half(0, 60, "DULU", "pb", "PH") + half(1, 550, "SEKARANG", "pr", "UMNO")
    + por("soal-por", "akmal-sq", 120, 850, 420, ring="#fff", glow=False)
    + '<div id="soal-b">' + "".join(f'<div class="dot" id="soal-d{i}" style="left:{87+i*66}px"></div>' for i in range(3)) + '</div>',
js=hide("#soal-c0") + rise("#soal-c0", 0.08, 50, .35) + hide("#soal-c1") + rise("#soal-c1", L("soalan", 43.65), 50, .35)
   + bump("#soal-c1", L("soalan", 44.26), 1.03) + hide("#soal-por") + pop("#soal-por", L("soalan", 45.05), 1.3)
   + hide("#soal-b") + pop("#soal-b", L("soalan", 45.5), .4, .28)
   + "".join(f'tl.fromTo("#soal-d{i}",{{y:0}},{{y:-22,duration:.16,yoyo:true,repeat:3,ease:"sine.inOut"}},{L("soalan", 45.66) + i * .07:.3f});\n' for i in range(3)))

# ------------------------------------------------------------------ 08 PRINSIP
S["prinsip"] = dict(css=r"""
#prin-a { top:450px; font:900 168px "Inter"; line-height:1; letter-spacing:-6px; } #prin-b { top:625px; font:900 168px "Inter"; line-height:1; letter-spacing:-6px; color:#5b8cff; }
#prin-q { top:830px; font:900 420px "Inter"; line-height:1; color:#e5484d; text-shadow:0 0 90px rgba(229,72,77,.5); }
""", html='<div class="kick">SATU SOALAN JE</div><div class="c" id="prin-a">PRINSIP</div><div class="c" id="prin-b">SAMA</div><div class="c" id="prin-q">?</div>',
js=pop("#prin-a", 0.03, 1.25, .25) + hide("#prin-b") + pop("#prin-b", L("prinsip", 47.1), 1.5, .28)
   + f'tl.to("#prin-b",{{color:"{RED}",duration:.2}},{L("prinsip", 47.82)});\n'
   + hide("#prin-q") + f'tl.fromTo("#prin-q",{{opacity:0,scale:2.2}},{{opacity:1,scale:1,duration:.22,ease:"power4.in"}},{L("prinsip", 47.66)});\n' + shake("prinsip", L("prinsip", 47.88)))

# ------------------------------------------------------------------ 09 ENDING (same card, speaker shown)
S["hayati"] = dict(css="#hay-p { top:1236px; }", html='<div class="kick">AYAT DIA SENDIRI</div>' + quote_card("hay", True) +
    '<div class="c" id="hay-p"><span class="pill pw" style="font-size:42px;padding:24px 48px">KAU RASA? KOMEN ↓</span></div>',
js=sweep("#hay-h1", L("hayati", 50.62), .4) + sweep("#hay-h2", L("hayati", 51.15), .5) + bump("#hay-por", L("hayati", 50.95), 1.1)
   + hide("#hay-p") + pop("#hay-p", L("hayati", 51.85), 1.5, .35) + bump("#hay-p", L("hayati", 52.6), 1.06))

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
FIX = {"Coba": "Cuba", "ni,": "ni.", "raja,": "Raja,", "raja": "Raja", "dijunjong.": "dijunjung.", "diajar.": "diajar!", "ketua": "Ketua", "pemuda": "Pemuda",
       "Amno.": "UMNO.", "Amno": "UMNO", "pH.": "PH.", "makamah": "mahkamah", "Dezember,": "Disember,", "agong": "Agong", "junjong": "junjung", "kaseh.": "kasih.",
       "Hujahnya,": "Hujahnya?", "surat": "Surat", "perlembagaan.": "Perlembagaan."}
raw[4]["text"] = "Apabila"  # the quote starts here
W_ = [dict(text=FIX.get(w["text"], w["text"]), start=w["start"], end=w["end"]) for w in raw]
KEY_RED = {"diajar!", "alasan", "laporan", "polis.", "Tapi", "letak", "jawatan.", "terpakai?"}
KEY_BLUE = {"dijunjung.", "Akmal", "Saleh,", "Agong", "kekal", "junjung", "kasih.", "Perlembagaan.", "Januari.", "Akmal?", "sama,", "sendiri."}
def color(t): return RED if t in KEY_RED else BLUE2 if t in KEY_BLUE else None
MAXC = 30
def ln(ws): return len(" ".join(x["text"] for x in ws))
NOBREAK = {("letak", "jawatan."), ("laporan", "polis."), ("9", "Januari."), ("Akmal", "Saleh,"), ("mahu", "diajar!"), ("timbalan", "menteri,"), ("timbalan", "menteri")}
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
OVERRIDE = {}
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
RED_JS = "\n".join(f'tl.to("#b-red",{{opacity:{r},duration:.35}},{t});tl.to("#b-blue",{{opacity:{b},duration:.35}},{t});'
                   for t, r, b in [(6.4, .8, .5), (8.68, 0, 1), (18.2, .6, .6), (21.5, 0, 1), (31.8, .9, .35), (36.15, 0, 1), (43.5, .6, .8), (47.75, .9, .4), (48.6, 0, 1), (51.2, .5, .8)])
CLK = [0.0, 8.75, 13.98, 21.6, 35.03, 48.62]
CLK_JS = "".join(f'tl.set("#clk-{i}",{{opacity:{int(i == 0)},scale:1}},0);' for i in range(len(CLK))) + "\n" + "\n".join(
    f'tl.to("#clk-{i-1}",{{opacity:0,duration:.08}},{t - .08:.2f});tl.fromTo("#clk-{i}",{{opacity:0,scale:1.5}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.2)",immediateRender:false}},{t});'
    for i, t in enumerate(CLK) if i)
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
.clk-a {{ background:rgba(47,107,255,.16); border:2px solid rgba(91,140,255,.65); }} .clk-a i {{ background:#5b8cff; }}
.clk-b {{ background:rgba(229,72,77,.18); border:2px solid rgba(229,72,77,.75); }} .clk-b i {{ background:#e5484d; }}
#captions {{ z-index:15; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920" data-fps="30">
  <div id="bg" data-layout-ignore></div>
  <div id="grid" data-layout-ignore></div>
  <div class="blob" id="b-blue" data-layout-ignore></div>
  <div class="blob" id="b-red" data-layout-ignore></div>
  <div id="topbar"><i></i>TOPIK 2026 · ISU SEMASA</div>
  <div class="clk clk-a" id="clk-0"><i></i>SIAPA CAKAP?</div>
  <div class="clk clk-a" id="clk-1"><i></i>10 SEPT</div>
  <div class="clk clk-a" id="clk-2"><i></i>7 NOV</div>
  <div class="clk clk-a" id="clk-3"><i></i>24 DIS</div>
  <div class="clk clk-b" id="clk-4"><i></i>12 LETAK JAWATAN</div>
  <div class="clk clk-a" id="clk-5"><i></i>10 SEPT</div>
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
// red follows the story: "mahu diajar", "alasan", "Tapi", "terpakai?"
{RED_JS}
// top-right pill: the date we are in, then "12 LETAK JAWATAN" until the closing quote
{CLK_JS}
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

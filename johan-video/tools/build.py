#!/usr/bin/env python3
"""Build index.html + compositions/*.html for johan-video ("Orang Baru Pegang Duit Negara"), MERAH BIRU look over graded photo
backgrounds (tools/bake_bg.cjs). Builder pattern from bersatu-video. Beats are absolute VO seconds, converted with L()."""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO_LEN = 60.0
TOTAL = 62.0
CUTS = [("hook", 0.0), ("duit", 6.42), ("siapa", 13.62), ("dalam", 21.70), ("twist", 31.05), ("janji", 39.86), ("masa", 46.70), ("undi", 53.0)]
SCENES = [(s, t, round((CUTS[i + 1][1] if i + 1 < len(CUTS) else TOTAL) - t, 2)) for i, (s, t) in enumerate(CUTS)]
ST = {sid: st for sid, st, _ in SCENES}
def L(sid, t): return round(max(0.02, t - ST[sid]), 3)
BLUE, BLUE2, RED, INK, DIM, DIM2 = "#2f6bff", "#5b8cff", "#e5484d", "#eef0ff", "#8a93ad", "#5b6582"

BASE_CSS = r"""
#root { position:absolute; inset:0; color:#eef0ff; font-family:"Inter",sans-serif; }
#root .bgi { position:absolute; left:-54px; top:-96px; width:1188px; height:2112px; }
#root .cam { position:absolute; inset:0; }
#root .kick { position:absolute; left:0; right:0; top:318px; text-align:center; font:900 28px "Inter"; line-height:1; letter-spacing:9px; color:#c3cbe0; }
#root .c { position:absolute; left:0; right:0; text-align:center; }
#root .pill { display:inline-block; font:900 30px "Inter"; line-height:1; letter-spacing:2px; color:#fff; padding:20px 38px; border-radius:60px; white-space:nowrap; }
#root .pb { background:#2f6bff; box-shadow:0 0 48px rgba(47,107,255,.55); }
#root .pr { background:#e5484d; box-shadow:0 0 48px rgba(229,72,77,.5); }
#root .pw { background:#fff; color:#0a0f1f; box-shadow:0 0 40px rgba(255,255,255,.36); }
#root .glass { position:absolute; background:rgba(14,18,32,.82); border:2px solid rgba(255,255,255,.09); border-radius:32px; box-shadow:0 24px 70px rgba(0,0,0,.45); }
#root .note { position:absolute; left:0; right:0; text-align:center; font:700 26px "Inter"; color:#aab3c9; letter-spacing:1px; }
#root .por { position:absolute; border-radius:50%; overflow:hidden; background:#1d2948; }
#root .por img { width:100%; height:100%; object-fit:cover; filter:grayscale(1) contrast(1.08) brightness(1.05); }
#root .tag { position:absolute; width:48px; height:48px; border-radius:50%; background:#2f6bff; box-shadow:0 0 0 4px #fff,0 0 24px #2f6bff; font:900 24px "Inter"; line-height:48px; text-align:center; }
"""

def portrait(pid, name, x, y, size, ring=BLUE, glow=True):
    sh = f"box-shadow:0 0 0 {max(5, size // 40)}px {ring}" + (f",0 0 {size // 3}px {ring}88" if glow else "")
    return (f'<div class="por" id="{pid}" style="left:{x}px;top:{y}px;width:{size}px;height:{size}px;{sh}">'
            f'<img src="../assets/people/{name}.jpg"></div>')

def count_js(sel, a, b, t, d, fmt, ease="power2.out"):
    return (f'{{const el=document.querySelector("{sel}");const o={{v:{a}}};'
            f'tl.fromTo(o,{{v:{a}}},{{v:{b},duration:{d},ease:"{ease}",onUpdate:()=>{{const v=o.v;el.textContent={fmt};}}}},{t});}}\n')
def pop(sel, t, s=1.35, d=.32):
    return f'tl.fromTo("{sel}",{{opacity:0,scale:{s}}},{{opacity:1,scale:1,duration:{d},ease:"back.out(2.2)"}},{t});\n'
def rise(sel, t, y=60, d=.45):
    return f'tl.fromTo("{sel}",{{opacity:0,y:{y}}},{{opacity:1,y:0,duration:{d},ease:"power3.out"}},{t});\n'
def hide(sel): return f'tl.set("{sel}",{{opacity:0}},0);'

S = {}

def row(rid, y, left, right, k="pw", h=134, fs=44):
    """Glass row: {rid} slides in, pill {rid}-p pops on its own beat."""
    return (f'<div id="{rid}" style="position:absolute;left:0;top:0;width:1080px;height:1920px"><div class="glass" style="left:80px;top:{y}px;width:920px;height:{h}px"></div>'
            f'<div style="position:absolute;left:124px;top:{y}px;height:{h}px;line-height:{h}px;font:700 {fs}px Inter;line-height:{h}px">{left}</div>'
            f'<div id="{rid}-p" style="position:absolute;right:110px;top:{y + h // 2 - 35}px"><span class="pill {k}">{right}</span></div></div>')
def slide(sel, t): return hide(sel) + f'tl.fromTo("{sel}",{{opacity:0,x:-120}},{{opacity:1,x:0,duration:.4,ease:"power3.out"}},{t});\n'
def ppop(sel, t, s=1.6): return hide(sel) + pop(sel, t, s, .3)
def bump(sel, t, s=1.08): return f'tl.to("{sel}",{{scale:{s},duration:.15,yoyo:true,repeat:1,ease:"sine.inOut"}},{t});\n'
def slam(sel, t): return hide(sel) + f'tl.fromTo("{sel}",{{opacity:0,scale:2.2}},{{opacity:1,scale:1,duration:.2,ease:"power4.in"}},{t});\n'
def pc(pid, y, text, k="pb", fs=34): return f'<div class="c" id="{pid}" style="top:{y}px"><span class="pill {k}" style="font-size:{fs}px">{text}</span></div>'
def name(nid, x, y, w, t, fs=38): return f'<div id="{nid}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;text-align:center;font:900 {fs}px Inter;line-height:1.1;letter-spacing:1px;text-shadow:0 4px 24px #000">{t}</div>'
T = lambda s: (lambda t: L(s, t))

# 01 HOOK: dark face + "?" until "Menteri Kewangan"
t = T("hook")
S["hook"] = dict(css="#hook-q{position:absolute;left:310px;top:400px;width:460px;height:460px;border-radius:50%;background:rgba(5,9,22,.84);text-align:center;font:900 250px Inter;line-height:460px;color:#5b8cff}",
  html='<div class="kick">22 DIS 2026</div>' + portrait("hook-por", "johan", 310, 400, 460) + '<div id="hook-q">?</div>'
    + row("hook-r1", 940, "8.30 pagi", "SENATOR") + row("hook-r2", 1100, "Pagi yang sama", "MENTERI KEWANGAN", "pb"),
  js=slide("#hook-r1", t(.25)) + ppop("#hook-r1-p", t(2.91)) + slide("#hook-r2", t(3.5)) + ppop("#hook-r2-p", t(4.83), 1.8)
    + f'tl.to("#hook-q",{{opacity:0,scale:1.25,duration:.3,ease:"power2.out"}},{t(4.83)});\n' + bump("#hook-por", t(4.88)))

# 02 DUIT
t = T("duit")
S["duit"] = dict(css="#duit-n{top:500px;font:900 206px Inter;line-height:1;letter-spacing:-8px;color:#5b8cff;text-shadow:0 0 90px rgba(47,107,255,.7),0 6px 40px #000}#duit-b{top:720px;font:900 150px Inter;line-height:1;letter-spacing:-5px;text-shadow:0 6px 40px #000}#duit-k2{opacity:0}",
  html='<div class="kick" id="duit-k1">TAK MASUK IKUT PETI UNDI</div><div class="kick" id="duit-k2">BELANJAWAN 2027</div>' + portrait("duit-por", "johan", 370, 430, 340)
    + '<div class="c" id="duit-n">RM0</div><div class="c" id="duit-b">BILION</div>' + pc("duit-p", 880, "BUKAN AHLI PARLIMEN", "pr", 44),
  js=slam("#duit-p", t(6.75)) + bump("#duit-p", t(8.04), 1.12)
    + f'tl.to("#duit-por",{{opacity:0,scale:.8,duration:.3}},{t(9.35)});tl.to("#duit-p",{{y:120,scale:.85,duration:.4,ease:"power2.inOut"}},{t(9.4)});\n'
    + f'tl.to("#duit-k1",{{opacity:0,duration:.2}},{t(9.35)});tl.to("#duit-k2",{{opacity:1,duration:.3}},{t(9.6)});\n'
    + hide("#duit-n") + rise("#duit-n", t(9.65), 60, .35) + count_js("#duit-n", 0, 459.8, t(9.75), 2.2, '"RM"+v.toFixed(v>=459.75?1:0)')
    + ppop("#duit-b", t(12.05), 1.7) + bump("#duit-n", t(12.05)))

# 03 SIAPA
t = T("siapa")
S["siapa"] = dict(css="", html='<div class="kick">SIAPA DIA?</div>' + portrait("siapa-por", "johan", 340, 395, 400)
    + name("siapa-n", 60, 835, 960, "JOHAN MAHMOOD MERICAN", 58)
    + row("siapa-r1", 940, "Cambridge", "LULUSAN") + row("siapa-r2", 1092, "Akauntan bertauliah", "ICAEW") + row("siapa-r3", 1244, "Sektor swasta", "9 TAHUN"),
  js=hide("#siapa-por") + pop("#siapa-por", t(13.7), 1.4, .32) + hide("#siapa-n") + rise("#siapa-n", t(14.42), 40, .35)
    + slide("#siapa-r1", t(16.18)) + ppop("#siapa-r1-p", t(16.6)) + slide("#siapa-r2", t(17.32)) + ppop("#siapa-r2-p", t(18.0))
    + slide("#siapa-r3", t(18.88)) + ppop("#siapa-r3-p", t(19.58)))

# 04 DALAM
t = T("dalam")
S["dalam"] = dict(css="", html='<div class="kick">KEMENTERIAN KEWANGAN</div>'
    + row("dalam-r1", 420, "Pengarah Belanjawan", "2018") + row("dalam-r2", 580, "Ketua Setiausaha", "2023") + row("dalam-r3", 740, "Menteri masa tu", "ANWAR", "pr")
    + pc("dalam-p", 1200, "ORANG DALAM", "pb", 48),
  js=slide("#dalam-r1", t(22.0)) + ppop("#dalam-r1-p", t(22.81)) + slide("#dalam-r2", t(23.67)) + ppop("#dalam-r2-p", t(24.2)) + bump("#dalam-r2", t(25.2), 1.03)
    + slide("#dalam-r3", t(28.3)) + ppop("#dalam-r3-p", t(28.53)) + bump("#dalam-r2", t(29.69), 1.05) + ppop("#dalam-p", t(30.05), 1.8))

# 05 TWIST
t = T("twist")
S["twist"] = dict(css="#twist-a{top:480px;font:900 120px Inter;line-height:1}", html='<div class="kick" id="twist-k1">MINGGU LEPAS</div><div class="kick" id="twist-k2">21 DIS 2026</div>'
    + '<div id="twist-aw">' + portrait("twist-pa", "anwar", 130, 400, 290, ring=RED) + name("twist-na", 75, 716, 400, "ANWAR") + '</div>'
    + '<div id="twist-jo">' + portrait("twist-pj", "johan", 660, 400, 290) + name("twist-nj", 605, 716, 400, "JOHAN") + '</div>'
    + '<div class="c" id="twist-a">→</div>' + pc("twist-p1", 810, "BAKAL MENTERI KEWANGAN II?", "pw", 38)
    + '<div class="note" id="twist-s" style="top:920px;font-size:30px">Menurut sumber · The Edge, 14 Dis</div>'
    + pc("twist-p2", 810, "BN TARIK SOKONGAN", "pr", 46) + row("twist-r1", 960, "Anwar", "KDN", "pr") + row("twist-r2", 1120, "Johan", "KEWANGAN", "pb"),
  js='tl.set("#twist-jo",{x:-265,scale:1.15,transformOrigin:"805px 545px"},0);\n' + hide("#twist-k2") + hide("#twist-aw") + hide("#twist-a")
    + ppop("#twist-p1", t(32.6), 1.5) + hide("#twist-s") + f'tl.to("#twist-s",{{opacity:1,duration:.3}},{t(32.8)});\n'
    + f'tl.to(["#twist-p1","#twist-s","#twist-k1"],{{opacity:0,duration:.15}},{t(34.75)});tl.to("#twist-k2",{{opacity:1,duration:.2}},{t(34.95)});\n'
    + slam("#twist-p2", t(35.1)) + f'tl.fromTo("#twist-cam",{{x:0}},{{x:14,duration:.035,yoyo:true,repeat:7,ease:"none"}},{t(35.3)});\n'
    + f'tl.to("#twist-jo",{{x:0,scale:1,duration:.4,ease:"power2.inOut"}},{t(36.0)});\n'
    + f'tl.fromTo("#twist-aw",{{opacity:0,x:-120}},{{opacity:1,x:0,duration:.35,ease:"power3.out"}},{t(36.3)});\n'
    + slide("#twist-r1", t(36.65)) + ppop("#twist-r1-p", t(37.24), 1.8) + slide("#twist-r2", t(37.75))
    + f'tl.fromTo("#twist-a",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:.35,ease:"power3.out"}},{t(37.85)});\n'
    + ppop("#twist-r2-p", t(38.1), 1.8) + bump("#twist-pj", t(39.06), 1.1))

# 06 JANJI (paraphrase, so no quote marks)
t = T("janji")
S["janji"] = dict(css="#janji-h{top:510px;font:900 32px Inter;line-height:1;letter-spacing:7px;color:#5b8cff}#janji-1{top:610px;font:900 78px Inter;line-height:1.1;letter-spacing:-2px}#janji-2{top:712px;font:900 78px Inter;line-height:1.1;letter-spacing:-2px}#janji-2 b{color:#e5484d}",
  html='<div class="kick">JANJI SEJAK 2018</div><div id="janji-g"><div class="glass" style="left:80px;top:440px;width:920px;height:420px"></div><div class="c" id="janji-h">PAKATAN HARAPAN</div></div>'
    '<div class="c" id="janji-1">Perdana Menteri</div><div class="c" id="janji-2">tak pegang <b>Kewangan</b></div>' + pc("janji-p", 930, "BAWAH ANWAR: BARU SEKARANG", "pb", 38)
    + '<svg id="janji-c" style="position:absolute;left:460px;top:1080px;overflow:visible" width="160" height="160" viewBox="0 0 100 100"><circle cx="50" cy="50" r="46" fill="#2f6bff" stroke="#fff" stroke-width="5"/><path id="janji-ck" d="M29 52L44 67L72 36" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1"/></svg>',
  js=rise("#janji-g", t(39.95), 60, .4) + hide("#janji-1") + rise("#janji-1", t(41.8), 30, .3) + hide("#janji-2") + rise("#janji-2", t(42.53), 30, .3) + bump("#janji-2", t(43.29))
    + ppop("#janji-p", t(44.4), 1.5) + ppop("#janji-c", t(45.68), 1.7) + f'tl.fromTo("#janji-ck",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:.35}},{t(45.78)});\n')

# 07 MASA: 12 months go dark
t = T("masa")
mon = "".join(f'<div class="mo" id="masa-m{i}" style="left:{80 + (i % 6) * 156}px;top:{830 + (i // 6) * 116}px">{m}</div>' for i, m in enumerate("JAN FEB MAC APR MEI JUN JUL OGO SEP OKT NOV DIS".split()))
S["masa"] = dict(css="#masa-n{top:450px;font:900 196px Inter;line-height:1;letter-spacing:-8px;color:#ff5a5f;text-shadow:0 0 80px rgba(229,72,77,.6),0 6px 40px #000}#root .mo{position:absolute;width:140px;height:100px;border-radius:22px;background:#eef0ff;color:#0a0f1f;font:900 34px Inter;line-height:100px;text-align:center}#masa-l{top:1110px;font:900 32px Inter;line-height:1;letter-spacing:8px;color:#c3cbe0}#masa-t{top:1165px;font:900 150px Inter;line-height:1;letter-spacing:-5px;text-shadow:0 6px 40px #000}",
  html='<div class="kick">PALING LEWAT</div><div class="c" id="masa-n">DIS 2027</div>' + pc("masa-p", 685, "PARLIMEN TERBUBAR", "pr", 40) + mon
    + '<div class="c" id="masa-l">MUNGKIN TINGGAL</div><div class="c" id="masa-t">±1 TAHUN</div>',
  js=slam("#masa-n", t(48.99)) + ppop("#masa-p", t(47.0), 1.5)
    + "".join(hide(f"#masa-m{i}") + pop(f"#masa-m{i}", round(t(47.3) + i * .06, 3), 1.4, .25) + f'tl.to("#masa-m{i}",{{backgroundColor:"rgba(60,14,20,.85)",color:"#8a5560",duration:.14}},{t(50.0) + i * .22:.3f});\n' for i in range(12))
    + hide("#masa-l") + rise("#masa-l", t(50.9), 20, .3) + ppop("#masa-t", t(51.55), 1.7))

# 08 UNDI
t = T("undi")
def ab(cid, y, let, col, a, b): return (f'<div id="{cid}" style="position:absolute;left:0;top:0;width:1080px;height:1920px"><div class="glass" style="left:80px;top:{y}px;width:920px;height:210px;border-color:{col}"></div>'
    f'<div style="position:absolute;left:116px;top:{y+35}px;width:140px;height:140px;border-radius:50%;background:{col};font:900 84px Inter;line-height:140px;text-align:center">{let}</div>'
    f'<div style="position:absolute;left:296px;top:{y+46}px;font:900 54px Inter;line-height:1.1;letter-spacing:-1px">{a}</div><div style="position:absolute;left:298px;top:{y+118}px;font:700 36px Inter;line-height:1.2;color:#c3cbe0">{b}</div></div>')
S["undi"] = dict(css="", html='<div class="kick">KAU RASA?</div>' + ab("undi-a", 410, "A", BLUE, "BAGUS, BIAR PAKAR", "jaga duit negara") + ab("undi-b", 650, "B", RED, "RAKYAT UNDI DULU", "baru jadi menteri") + pc("undi-p", 1290, "A ATAU B? KOMEN ↓", "pw", 46),
  js=hide("#undi-a") + rise("#undi-a", t(53.9), 60, .4) + bump("#undi-a", t(54.9), 1.03) + hide("#undi-b") + rise("#undi-b", t(57.1), 60, .4) + bump("#undi-b", t(58.95), 1.03)
    + ppop("#undi-p", t(59.56), 1.6) + f'tl.to("#undi-p",{{scale:1.07,duration:.35,yoyo:true,repeat:3,ease:"sine.inOut"}},{t(60.0)});\n')

# ------------------------------------------------------------------ scene wrapper
def scene_file(sid, dur, d):
    last = sid == SCENES[-1][0]; first = sid == SCENES[0][0]
    cam = ('' if first else f'tl.fromTo("#{sid}-cam",{{opacity:0,y:40,scale:.985}},{{opacity:1,y:0,scale:1,duration:.28,ease:"power2.out"}},0);\n') + \
          f'tl.to("#{sid}-cam",{{scale:1.035,duration:{dur-0.3:.2f},ease:"none"}},0.28);\n'
    if not last:
        cam += f'tl.to("#{sid}-cam",{{opacity:0,duration:.16}},{dur-0.17:.3f});\n'
    n = SCENES.index(next(s for s in SCENES if s[0] == sid)) + 1
    cam += f'tl.fromTo("#{sid}-bg",{{scale:1}},{{scale:1.08,duration:{dur:.2f},ease:"none"}},0);\n'
    if not first: cam += f'tl.fromTo("#{sid}-bw",{{opacity:0}},{{opacity:1,duration:.3}},0);\n'
    return f"""<template>
<style>{BASE_CSS}{d['css']}</style>
<div id="root" data-composition-id="{sid}" data-width="1080" data-height="1920" data-start="0" data-duration="{dur:.2f}">
<div id="{sid}-bw" data-layout-ignore><img class="bgi" id="{sid}-bg" src="../assets/bg/g{n}.jpg"></div>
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
FIX = {18: "Ahli", 35: "Mahmood", 36: "Merican.", 39: "akauntan", 51: "Pengarah", 52: "Belanjawan.", 55: "Ketua", 56: "Setiausaha", 57: None, 58: "Perbendaharaan.",
       61: "ni", 63: "menteri,", 71: "bakal", 74: "Kedua.", 82: "KDN,", 99: "Anwar,", 85: "Kewangan", 90: "Harapan", 92: "janji,", 97: "Kewangan.", 106: "terbubar", 109: "Disember",
       122: "A,", 123: "bagus,", 124: "biar pakar", 127: "negara.", 129: "B,", 130: "menteri", 131: "patut", 132: "orang", 136: "Komen."}
B_ = {7, 13, 14, 29, 30, 34, 35, 36, 38, 40, 51, 52, 55, 56, 58, 72, 73, 74, 85, 100, 101, 122, 124}
R_ = {17, 18, 19, 78, 79, 82, 95, 107, 108, 109, 110, 115, 116, 129, 134, 135}
words[29]["end"] = words[30]["start"]
W_ = []
for i, w in enumerate(words):
    tx = FIX.get(i, w["text"].strip())
    if tx is None: W_[-1]["end"] = w["end"]; continue
    W_.append(dict(text=tx, start=w["start"], end=w["end"], c=BLUE2 if i in B_ else "#ff5a5f" if i in R_ else None))
MAXC = 30
def ln(ws): return len(" ".join(x["text"] for x in ws))
NOBREAK = {("hampir","460"),("460","bilion"),("Menteri","Kewangan"),("Menteri","Kewangan."),("Perdana","Menteri"),("Ketua","Setiausaha"),("setahun","je"),("tarik","sokongan,"),("Pakatan","Harapan")}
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
gtxt = lambda g: " ".join(w["text"] for w in g)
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
        c = w.get("c") or "#ffffff"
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
#topbar {{ position:absolute; left:64px; top:236px; font:900 28px "Inter"; line-height:1; letter-spacing:5px; color:#c3cbe0; z-index:12; }}
#topbar i {{ display:inline-block; width:14px; height:14px; border-radius:50%; background:#e5484d; margin-right:14px; vertical-align:2px; }}
.clk {{ position:absolute; right:56px; top:220px; font:900 28px "Inter"; line-height:1; letter-spacing:2px; color:#fff; padding:14px 22px; border-radius:60px; z-index:12; white-space:nowrap; }}
.clk i {{ display:inline-block; width:12px; height:12px; border-radius:50%; margin-right:10px; vertical-align:2px; }}
#clk-a, #clk-n {{ background:rgba(47,107,255,.16); border:2px solid rgba(91,140,255,.65); }} #clk-a i, #clk-n i {{ background:#5b8cff; }}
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
  <div id="topbar"><i></i>TOPIK 2026 · ISU SEMASA</div>
  <div class="clk" id="clk-a"><i></i>MENTERI BARU</div>
  <div class="clk" id="clk-n"><i></i>RM459.8B</div>
  <div class="clk" id="clk-b"><i></i>±1 TAHUN LAGI</div>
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
// top-right pill: MENTERI BARU -> RM459.8B (when the number lands) -> red "±1 TAHUN LAGI"
tl.set("#clk-a",{{opacity:1}},0);tl.set("#clk-n",{{opacity:0}},0);tl.set("#clk-b",{{opacity:0}},0);
tl.to("#clk-a",{{opacity:0,duration:.1}},12.05);
tl.fromTo("#clk-n",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.2)"}},12.1);
tl.to("#clk-n",{{opacity:0,duration:.1}},51.5);
tl.fromTo("#clk-b",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.2)"}},51.55);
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

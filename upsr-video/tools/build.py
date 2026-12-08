#!/usr/bin/env python3
"""Build index.html + compositions/*.html for upsr-video ("Kenapa UPSR & PMR Dimansuhkan?"), READOUT style.
Beat times come from assets/transcript.json (VO time, not sped up). Local scene time = abs - scene start.
Run: python3 tools/build.py && python3 tools/make_sfx.py"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICE, WARM, HOT, INK, DIM = "#5ad1ff", "#ff9a3c", "#ff3b30", "#e9eef3", "#6b7785"

# ------------------------------------------------------------------ transcript + word times
raw = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
raw = raw.get("words", raw) if isinstance(raw, dict) else raw
W = [dict(text=w["text"].strip(), start=w["start"], end=w["end"]) for w in raw]
def at(t, n=1):
    c = 0
    for w in W:
        if w["text"].lower().strip(".,?!") == t.lower().strip(".,?!"):
            c += 1
            if c == n: return w["start"]
    raise SystemExit(f"word not found: {t} #{n}")
A = dict(
    dimansuh=at("dimansuhkan?"), berdebat=at("berdebat."), dua=at("dua"),
    k2010=at("2010"), muh=at("Muhyiddin"), k2014=at("2014,"), pmr=at("PMR", 2), diganti=at("diganti"), pt3a=at("PT-3"),
    terlalu=at("terlalu"),
    k2021=at("2021,"), razi=at("Razi"), upsr=at("UPSR", 2), k1700=at("1,700"), pt3b=at("PT-3", 2), henti=at("dihentikan"), k2022=at("2022."),
    kpm=at("KPM"), nutp=at("NUTP,"), kurang=at("kurangkan"), elak=at("elak"), beralih=at("beralih"),
    kontro=at("kontroversinya."), ibu=at("Ibu"), pibg=at("PIBG"), motivasi=at("hilang"), m3=at("3M"), nilai=at("penilaian"),
    jan=at("Januari"), menteri=at("Menteri"), fad=at("Fadlina"), takakan=at("tak", 2), fokus=at("fokus"),
    okt=at("Oktober"), k400=at("400"), murid=at("murid", 2), serentak=at("serentak."),
    jadi=at("Jadi,"), tanpa=at("tanpa"), atau=at("atau", 1), komen=at("Comment!"),
)
END_VO = W[-1]["end"]
TOTAL = round(END_VO + 3.0, 2)

S0 = [("hook", 0.0), ("fasa1", at("Idea") - 0.15), ("fasa2", at("Pada", 2) - 0.15), ("sebab", at("Menurut") - 0.15),
      ("kontro", at("Tapi") - 0.12), ("fad", A["jan"] - 0.12), ("twist", A["okt"] - 0.25),
      ("end", A["jadi"] - 0.15)]
SCENES = [(sid, round(st, 2), round((S0[i + 1][1] if i + 1 < len(S0) else TOTAL) - st, 2)) for i, (sid, st) in enumerate(S0)]
START = {sid: st for sid, st, _ in SCENES}
def L(sid, key, d=0.0): return round(A[key] - START[sid] + d, 2)   # local time of a word

BASE_CSS = r"""
#root { position:absolute; inset:0; color:#e9eef3; font-family:"Inter",sans-serif; }
#root .hud { position:absolute; left:80px; right:80px; top:196px; height:36px; font:500 28px "JetBrains Mono",monospace; letter-spacing:3px; color:#6b7785; }
#root .hud .l { position:absolute; left:0; top:0; } #root .hud .r { position:absolute; right:0; top:0; text-align:right; }
#root .hud .r b { font-weight:700; font-size:34px; }
#root .title { position:absolute; left:80px; right:80px; font-family:"Inter",sans-serif; font-weight:900; font-size:116px; letter-spacing:-4px; line-height:.94; }
#root .mono { font-family:"JetBrains Mono",monospace; }
#root .big { font-family:"JetBrains Mono",monospace; font-weight:700; letter-spacing:-8px; line-height:1; }
#root .ice{color:#5ad1ff} #root .warm{color:#ff9a3c} #root .hot{color:#ff3b30} #root .dim{color:#6b7785}
#root .tag { display:inline-block; font:700 28px "JetBrains Mono",monospace; letter-spacing:5px; padding:12px 22px; border:3px solid currentColor; border-radius:8px; background:#07090c; }
#root .stamp { position:absolute; display:inline-block; font:900 58px "Inter"; letter-spacing:4px; color:#ff3b30; border:9px solid #ff3b30; border-radius:14px; padding:10px 26px;
  background:rgba(7,9,12,.6); box-shadow:0 0 50px rgba(255,59,48,.35); white-space:nowrap; text-align:center; line-height:1.05; }
#root .src { font:500 28px "JetBrains Mono"; color:#6b7785; letter-spacing:1px; }
#root .photo { position:absolute; border:4px solid #2a3440; border-radius:18px; overflow:hidden; background:#000; }
#root .photo img { width:100%; height:100%; object-fit:cover; display:block; }
#root .photo .cr { position:absolute; left:0; right:0; bottom:0; font:500 28px "JetBrains Mono"; color:#d4dbe2; letter-spacing:1px;
  background:linear-gradient(0deg,rgba(0,0,0,.88),transparent); padding:40px 22px 14px; }
#root .role { font:500 28px "JetBrains Mono"; color:#6b7785; letter-spacing:2px; }
#root .name { font:900 64px "Inter"; letter-spacing:-1px; line-height:.98; margin-top:8px; }
#root .tile { position:absolute; left:80px; width:920px; height:156px; border:3px solid #2a3440; border-radius:18px; background:rgba(255,255,255,.02); }
#root .tile .ic { position:absolute; left:30px; top:24px; width:108px; height:108px; }
#root .tile .tl { position:absolute; left:168px; top:30px; font:900 48px "Inter"; letter-spacing:.5px; }
#root .tile .ts { position:absolute; left:170px; top:94px; font:500 28px "JetBrains Mono"; color:#6b7785; }
#root .tile .tk { position:absolute; right:34px; top:36px; font:700 64px "JetBrains Mono"; }
"""
def hud(left, n_spans, color0):
    """n_spans: list of (text, color, t_on) for the EXAM AWAM counter; first one shown at 0."""
    spans = "".join(f'<b class="cn" id="__S__-c{i}" style="color:{c};display:{"inline" if i == 0 else "none"}">{t}</b>' for i, (t, c, _) in enumerate(n_spans))
    return f'<div class="hud"><span class="l">{left}</span><span class="r" id="__S__-hr" style="color:{color0}">EXAM AWAM: {spans}</span></div>'
def hud_js(sid, n_spans):
    js = ""
    for i, (t, c, ton) in enumerate(n_spans[1:], 1):
        js += (f'tl.set("#{sid}-c{i-1}",{{display:"none"}},{ton:.2f});tl.set("#{sid}-c{i}",{{display:"inline"}},{ton:.2f});'
               f'tl.set("#{sid}-hr",{{color:"{c}"}},{ton:.2f});tl.fromTo("#{sid}-c{i}",{{scale:1.8}},{{scale:1,duration:.25,ease:"power4.out"}},{ton:.2f});')
    return js
YEARS = [("2010", ICE), ("2014", ICE), ("2021", HOT), ("2022", HOT), ("2026", WARM)]
def timeline(sid, lit_before, light):
    """lit_before: indices dim-lit from the start; light: [(index, local t)] that ignite."""
    g = ""
    for i, (y, c) in enumerate(YEARS):
        x = 14 + i * 223
        on = i in lit_before
        g += (f'<circle cx="{x}" cy="26" r="{14 if on else 9}" fill="{c if on else "#2a3440"}" id="{sid}-tn{i}"/>'
              f'<circle cx="{x}" cy="26" r="28" fill="none" stroke="{c}" stroke-width="3" opacity="0" id="{sid}-tr{i}"/>'
              f'<text x="{x}" y="86" fill="{INK if on else "#4a5562"}" font-size="28" font-weight="700" font-family="JetBrains Mono" '
              f'text-anchor="{"start" if i == 0 else "end" if i == 4 else "middle"}" id="{sid}-ty{i}">{y}</text>')
    svg = (f'<svg id="{sid}-tl" style="position:absolute;left:80px;top:290px;overflow:visible" width="920" height="100" viewBox="0 0 920 100">'
           f'<line x1="14" y1="26" x2="906" y2="26" stroke="#2a3440" stroke-width="4"/>{g}</svg>')
    js = ""
    for i, t in light:
        c = YEARS[i][1]
        js += (f'tl.to("#{sid}-tn{i}",{{attr:{{r:14}},fill:"{c}",duration:.2}},{t:.2f});tl.to("#{sid}-ty{i}",{{fill:"{INK}",duration:.2}},{t:.2f});'
               f'tl.fromTo("#{sid}-tr{i}",{{opacity:1,attr:{{r:14}}}},{{opacity:0,attr:{{r:60}},duration:.8,ease:"power2.out"}},{t:.2f});')
    return svg, js

S = {}
# ------------------------------------------------------------------ 01 HOOK
def slip(title, subs):
    rows = "".join(f'<div class="sr"><span>{s}</span><b>A</b></div>' for s in subs)
    return f'<div class="sh">LEMBAGA PEPERIKSAAN</div><div class="st">{title}</div>{rows}<div class="sf">KEPUTUSAN · CEMERLANG</div>'
CN = [("2", ICE, 0)]
S["hook"] = dict(css=r"""
#hook-t { top:250px; }
#root .slip { position:absolute; width:440px; height:540px; background:#ebe6da; border-radius:10px; color:#1c1a16; padding:30px 32px; box-shadow:0 30px 80px rgba(0,0,0,.7); }
#root .slip .sh { font:800 22px "JetBrains Mono"; letter-spacing:3px; color:#7a7262; }
#root .slip .st { font:900 92px "Inter"; letter-spacing:-3px; margin:10px 0 20px; }
#root .slip .sr { display:flex; justify-content:space-between; font:500 26px "JetBrains Mono"; border-bottom:2px dashed #b9b1a0; padding:9px 0; }
#root .slip .sr b { font-weight:700; }
#root .slip .sf { position:absolute; left:32px; bottom:26px; font:700 20px "JetBrains Mono"; letter-spacing:2px; color:#7a7262; }
#hook-s1 { left:80px; top:560px; transform:rotate(-8deg); }
#hook-s2 { left:540px; top:600px; transform:rotate(6deg); }
#hook-st { left:190px; top:760px; font-size:84px; transform:rotate(-9deg); }
#hook-f { position:absolute; left:80px; top:1090px; display:flex; gap:20px; }
""", html=hud("FAIL KPM · 2010–2026", CN, ICE) + f"""
<div class="title" id="hook-t">KENAPA<br><span class="hot">DIMANSUHKAN?</span></div>
<div class="slip" id="hook-s1" data-layout-allow-overlap>{slip("UPSR", ["BAHASA MELAYU", "BAHASA INGGERIS", "MATEMATIK", "SAINS"])}</div>
<div class="slip" id="hook-s2" data-layout-allow-overlap>{slip("PMR", ["SEJARAH", "GEOGRAFI", "SAINS", "MATEMATIK"])}</div>
<div class="stamp" id="hook-st" style="opacity:0" data-layout-allow-overlap>DIMANSUHKAN</div>
<div id="hook-f"><span class="tag ice" id="hook-f1" style="opacity:0">FASA 1</span><span class="tag hot" id="hook-f2" style="opacity:0">FASA 2</span></div>
""", js=f"""
tl.fromTo("#hook-t",{{opacity:.0,y:20}},{{opacity:1,y:0,duration:.25,ease:"power3.out"}},0);
tl.fromTo("#hook-s1",{{y:-60,rotation:-14}},{{y:0,rotation:-8,duration:.5,ease:"back.out(1.6)"}},0);
tl.fromTo("#hook-s2",{{y:-80,rotation:12}},{{y:0,rotation:6,duration:.55,ease:"back.out(1.6)"}},0.1);
tl.fromTo("#hook-st",{{opacity:0,scale:2.4}},{{opacity:1,scale:1,duration:.16,ease:"power4.in"}},{L("hook","dimansuh",-0.05)});
tl.to(["#hook-s1","#hook-s2","#hook-st"],{{y:"+=8",duration:.05,yoyo:true,repeat:3}},{L("hook","dimansuh",0.11)});
tl.to(["#hook-s1","#hook-s2"],{{filter:"grayscale(1) brightness(.55)",duration:.6}},{L("hook","dimansuh",0.3)});
tl.to("#hook-st",{{x:8,duration:.04,yoyo:true,repeat:7,ease:"none"}},{L("hook","berdebat",-0.6)});
tl.fromTo("#hook-f1",{{opacity:0,scale:1.4}},{{opacity:1,scale:1,duration:.22,ease:"power4.out"}},{L("hook","dua",-0.35)});
tl.fromTo("#hook-f2",{{opacity:0,scale:1.4}},{{opacity:1,scale:1,duration:.22,ease:"power4.out"}},{L("hook","dua",-0.1)});
""" + hud_js("hook", CN))

# ------------------------------------------------------------------ 02 FASA 1
CN = [("2", ICE, 0), ("1", INK, L("fasa1", "diganti"))]
tl_svg, tl_js = timeline("fasa1", [], [(0, L("fasa1", "k2010")), (1, L("fasa1", "k2014"))])
S["fasa1"] = dict(css=r"""
#f1-p { left:80px; top:440px; width:400px; height:460px; }
#f1-r { position:absolute; left:520px; top:450px; width:480px; }
#f1-sw { position:absolute; left:520px; top:690px; font:900 80px "Inter"; letter-spacing:-2px; }
#f1-pmr { position:relative; color:#6b7785; }
#f1-x { position:absolute; left:-8px; right:-8px; top:44px; height:10px; background:#ff3b30; transform-origin:0 50%; box-shadow:0 0 18px rgba(255,59,48,.8); }
#f1-ar { color:#6b7785; margin:0 14px; font-family:"JetBrains Mono"; }
#f1-sub { position:absolute; left:522px; top:790px; }
#f1-m { position:absolute; left:80px; top:960px; width:920px; }
#f1-ml { display:flex; justify-content:space-between; font:700 28px "JetBrains Mono"; letter-spacing:2px; color:#6b7785; }
#f1-mb { height:44px; background:#1b222b; border-radius:8px; margin-top:16px; overflow:hidden; }
#f1-mf { height:100%; width:93%; background:linear-gradient(90deg,#5ad1ff,#ff9a3c 60%,#ff3b30); transform-origin:0 50%; }
""", html=hud("FASA 1 · 2010–2014", CN, ICE) + tl_svg + f"""
<div class="photo" id="f1-p" style="opacity:0"><img src="assets/photos/muhyiddin-edge.jpg" style="object-position:50% 12%"><div class="cr">FOTO: THE EDGE</div></div>
<div id="f1-r" style="opacity:0"><div class="role">TPM &amp; MENTERI<br>PELAJARAN (2010)</div><div class="name">MUHYIDDIN<br>YASSIN</div></div>
<div id="f1-sw" style="opacity:0"><span id="f1-pmr">PMR<i id="f1-x"></i></span><span id="f1-ar" style="opacity:0">➜</span><span class="ice" id="f1-pt3" style="opacity:0">PT3</span></div>
<div id="f1-sub" class="src" style="opacity:0">dinilai DI SEKOLAH</div>
<div id="f1-m" style="opacity:0"><div id="f1-ml"><span>BERORIENTASIKAN PEPERIKSAAN</span><span class="hot" id="f1-mt" style="opacity:0">▲ TERLALU</span></div><div id="f1-mb"><div id="f1-mf"></div></div></div>
""", js=tl_js + f"""
tl.fromTo("#fasa1-tl",{{opacity:0}},{{opacity:1,duration:.3}},0);
tl.fromTo("#f1-p",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:.4,ease:"power3.out"}},{L("fasa1","muh",-0.9)});
tl.fromTo("#f1-r",{{opacity:0,x:40}},{{opacity:1,x:0,duration:.35,ease:"power3.out"}},{L("fasa1","muh",-0.4)});
tl.fromTo("#f1-sw",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.3}},{L("fasa1","pmr",-0.1)});
tl.fromTo("#f1-x",{{scaleX:0}},{{scaleX:1,duration:.22,ease:"power3.out"}},{L("fasa1","diganti")});
tl.fromTo("#f1-ar",{{opacity:0}},{{opacity:1,duration:.2}},{L("fasa1","diganti",0.3)});
tl.fromTo("#f1-pt3",{{opacity:0,scale:1.5}},{{opacity:1,scale:1,duration:.25,ease:"power4.out"}},{L("fasa1","pt3a",-0.05)});
tl.fromTo("#f1-sub",{{opacity:0}},{{opacity:1,duration:.3}},{L("fasa1","pt3a",0.3)});
tl.fromTo("#f1-m",{{opacity:0}},{{opacity:1,duration:.25}},{L("fasa1","terlalu",-0.6)});
tl.fromTo("#f1-mf",{{scaleX:0}},{{scaleX:1,duration:1.3,ease:"power2.in"}},{L("fasa1","terlalu",-0.3)});
tl.fromTo("#f1-mt",{{opacity:0}},{{opacity:1,duration:.15}},{L("fasa1","terlalu",0.95)});
tl.to("#f1-mb",{{x:8,duration:.04,yoyo:true,repeat:7,ease:"none"}},{L("fasa1","terlalu",1.0)});
""" + hud_js("fasa1", CN))

# ------------------------------------------------------------------ 03 FASA 2
CN = [("1", INK, 0), ("0", HOT, L("fasa2", "upsr"))]
tl_svg, tl_js = timeline("fasa2", [0, 1], [(2, L("fasa2", "k2021")), (3, L("fasa2", "k2022"))])
S["fasa2"] = dict(css=r"""
#f2-p { left:80px; top:440px; width:400px; height:460px; }
#f2-r { position:absolute; left:520px; top:450px; width:480px; }
#f2-n { position:absolute; left:516px; top:640px; font-size:150px; color:#5ad1ff; text-shadow:0 0 60px rgba(90,209,255,.5); }
#f2-u { position:absolute; left:522px; top:800px; }
#f2-s1 { left:90px; top:950px; font-size:52px; transform:rotate(-7deg); }
#f2-s2 { left:560px; top:975px; font-size:52px; transform:rotate(5deg); }
""", html=hud("FASA 2 · 2021–2022", CN, INK) + tl_svg + """
<div class="photo" id="f2-p" style="opacity:0"><img src="assets/photos/radzi-star-crop.jpg" style="object-position:42% 30%"><div class="cr">FOTO: THE STAR</div></div>
<div id="f2-r" style="opacity:0"><div class="role">MENTERI KANAN<br>PENDIDIKAN</div><div class="name">RADZI JIDIN</div></div>
<div id="f2-n" class="big" style="opacity:0">0</div>
<div id="f2-u" class="src" style="opacity:0">PESERTA LIBAT URUS</div>
<div class="stamp" id="f2-s1" style="opacity:0">UPSR · 2021</div>
<div class="stamp" id="f2-s2" style="opacity:0">PT3 · 2022</div>
""", js=tl_js + f"""
tl.fromTo("#f2-p",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:.4,ease:"power3.out"}},{L("fasa2","razi",-0.8)});
tl.fromTo("#f2-r",{{opacity:0,x:40}},{{opacity:1,x:0,duration:.35,ease:"power3.out"}},{L("fasa2","razi",-0.4)});
tl.fromTo("#f2-s1",{{opacity:0,scale:2.4}},{{opacity:1,scale:1,duration:.16,ease:"power4.in"}},{L("fasa2","upsr",-0.05)});
tl.to("#f2-s1",{{y:6,duration:.05,yoyo:true,repeat:3}},{L("fasa2","upsr",0.11)});
const n2=document.getElementById("f2-n"), N2={{v:0}};
tl.fromTo("#f2-n",{{opacity:0}},{{opacity:1,duration:.15}},{L("fasa2","k1700",-0.3)});
tl.fromTo(N2,{{v:0}},{{v:1700,duration:1.0,ease:"power2.out",onUpdate:()=>{{n2.textContent=Math.round(N2.v).toLocaleString("en")+(N2.v>1699?"+":"");}}}},{L("fasa2","k1700",-0.3)});
tl.fromTo("#f2-u",{{opacity:0}},{{opacity:1,duration:.3}},{L("fasa2","k1700",0.6)});
tl.fromTo("#f2-s2",{{opacity:0,scale:2.4}},{{opacity:1,scale:1,duration:.16,ease:"power4.in"}},{L("fasa2","henti",-0.05)});
tl.to("#f2-s2",{{y:6,duration:.05,yoyo:true,repeat:3}},{L("fasa2","henti",0.11)});
""" + hud_js("fasa2", CN))

# ------------------------------------------------------------------ 04 SEBAB
CN = [("0", HOT, 0)]
X = '<path d="M6 6l96 96" stroke="#ff3b30" stroke-width="8" stroke-linecap="round" class="xl" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>'
ICON = {
 "buku": '<rect x="14" y="66" width="74" height="18" rx="3"/><rect x="20" y="46" width="68" height="18" rx="3"/><rect x="10" y="26" width="72" height="18" rx="3"/>' + X,
 "a": '<text x="6" y="70" font-size="46" font-weight="900" fill="#e9eef3" stroke="none" font-family="Inter">AAA</text>' + X,
 "sek": '<path d="M10 44L54 16l44 28"/><rect x="20" y="44" width="68" height="46"/><rect x="44" y="62" width="20" height="28"/><path d="M54 16V4h18"/>',
}
TILES = [("buku", "KURANGKAN TEKANAN", "latih tubi", "kurang", "✕", HOT), ("a", "ELAK BUDAYA", "mengejar gred A", "elak", "✕", HOT),
         ("sek", "PENTAKSIRAN", "berasaskan sekolah (PBS)", "beralih", "✓", ICE)]
tiles = "".join(f'<div class="tile" id="sb-t{i}" style="top:{560+i*184}px;opacity:0{";border-color:#5ad1ff" if i == 2 else ""}">'
                f'<svg class="ic" viewBox="0 0 108 108" fill="none" stroke="#e9eef3" stroke-width="5" stroke-linejoin="round">{ICON[k]}</svg>'
                f'<div class="tl">{n}</div><div class="ts">{s}</div><div class="tk" id="sb-k{i}" style="color:{c};opacity:0">{mk}</div></div>'
                for i, (k, n, s, key, mk, c) in enumerate(TILES))
tiles_js = "".join(f'tl.fromTo("#sb-t{i}",{{opacity:0,y:40}},{{opacity:1,y:0,duration:.3,ease:"back.out(1.8)"}},{L("sebab", key, -0.1)});'
                   f'tl.fromTo("#sb-k{i}",{{opacity:0,scale:1.8}},{{opacity:1,scale:1,duration:.2}},{L("sebab", key, 0.5)});'
                   + (f'tl.fromTo("#sb-t{i} .xl",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:.25}},{L("sebab", key, 0.45)});' if mk == "✕" else "")
                   for i, (k, n, s, key, mk, c) in enumerate(TILES))
S["sebab"] = dict(css=r"""
#sb-tags { position:absolute; left:80px; top:270px; display:flex; gap:20px; }
#sb-t { top:370px; }
""", html=hud("SEBAB RASMI", CN, HOT) + f"""
<div id="sb-tags"><span class="tag ice" id="sb-g1" style="opacity:0">KPM</span><span class="tag ice" id="sb-g2" style="opacity:0">NUTP</span></div>
<div class="title" id="sb-t">TUJUANNYA<span class="ice">?</span></div>
{tiles}
""", js=f"""
tl.fromTo("#sb-t",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.3}},0.05);
tl.fromTo("#sb-g1",{{opacity:0,scale:1.4}},{{opacity:1,scale:1,duration:.2}},{L("sebab","kpm",-0.05)});
tl.fromTo("#sb-g2",{{opacity:0,scale:1.4}},{{opacity:1,scale:1,duration:.2}},{L("sebab","nutp",-0.05)});
""" + tiles_js + hud_js("sebab", CN))

# ------------------------------------------------------------------ 05 KONTROVERSI
KT = [("MOTIVASI MURID", "hilang sasaran", "motivasi"), ("MASALAH 3M", "sukar dikesan awal", "m3"), ("PENILAIAN", "tak seragam antara sekolah", "nilai")]
kic = [
 '<svg class="ic" viewBox="0 0 108 108" fill="none" stroke="#e9eef3" stroke-width="5"><rect x="8" y="32" width="80" height="44" rx="7"/><rect x="88" y="44" width="10" height="20" rx="2"/>'
 '<rect id="ko-bat" x="16" y="40" width="64" height="28" fill="#5ad1ff" stroke="none"/></svg>',
 '<div class="ic" style="font:900 34px \'JetBrains Mono\';line-height:1.25;text-align:center;padding-top:14px">ABC<br>123<span class="hot" id="ko-q">?</span></div>',
 '<div class="ic" style="font:900 46px \'JetBrains Mono\';text-align:center;padding-top:26px;letter-spacing:4px">A<span class="hot">C</span><span class="warm">B</span></div>',
]
ktiles = "".join(f'<div class="tile" id="ko-t{i}" style="top:{560+i*184}px;opacity:0;border-color:rgba(255,59,48,.65)">{kic[i]}'
                 f'<div class="tl">{n}</div><div class="ts">{s}</div><div class="tk hot">⚠</div></div>' for i, (n, s, k) in enumerate(KT))
ktiles_js = "".join(f'tl.fromTo("#ko-t{i}",{{opacity:0,x:-50}},{{opacity:1,x:0,duration:.3,ease:"back.out(1.8)"}},{L("kontro", k, -0.25)});' for i, (n, s, k) in enumerate(KT))
S["kontro"] = dict(css=r"""
#ko-tags { position:absolute; left:80px; top:270px; display:flex; gap:20px; }
#ko-t { top:370px; color:#ff3b30; }
""", html=hud("KEBIMBANGAN", [("0", HOT, 0)], HOT) + f"""
<div id="ko-tags"><span class="tag hot" id="ko-g1" style="opacity:0">IBU BAPA</span><span class="tag hot" id="ko-g2" style="opacity:0">PIBG NASIONAL</span></div>
<div class="title" id="ko-t" style="opacity:0">KONTROVERSI.</div>
{ktiles}
""", js=f"""
tl.fromTo("#ko-t",{{opacity:0,scale:1.25}},{{opacity:1,scale:1,duration:.22,ease:"power4.out",transformOrigin:"0% 50%"}},{L("kontro","kontro",-0.05)});
tl.to("#ko-t",{{x:10,duration:.04,yoyo:true,repeat:9,ease:"none"}},{L("kontro","kontro",0.2)});
tl.fromTo("#ko-g1",{{opacity:0,scale:1.4}},{{opacity:1,scale:1,duration:.2}},{L("kontro","ibu",-0.05)});
tl.fromTo("#ko-g2",{{opacity:0,scale:1.4}},{{opacity:1,scale:1,duration:.2}},{L("kontro","pibg",-0.05)});
""" + ktiles_js + f"""
tl.fromTo("#ko-bat",{{attr:{{width:64}},fill:"#5ad1ff"}},{{attr:{{width:12}},fill:"#ff3b30",duration:1.0,ease:"power2.in"}},{L("kontro","motivasi",0.1)});
tl.fromTo("#ko-q",{{opacity:1}},{{opacity:0,duration:.25,yoyo:true,repeat:7}},{L("kontro","m3",0.2)});
""")

# ------------------------------------------------------------------ 06 FADHLINA
tl_svg, tl_js = timeline("fad", [0, 1, 2, 3], [(4, L("fad", "jan", 0.05))])
S["fad"] = dict(css=r"""
#fd-p { left:80px; top:440px; width:920px; height:420px; }
#fd-st { left:300px; top:810px; font-size:44px; transform:rotate(-7deg); }
#fd-c { position:absolute; left:80px; top:985px; width:920px; height:180px; }
#fd-ar { position:absolute; left:0; top:50px; font:700 64px "JetBrains Mono"; color:#ff9a3c; }
#fd-cb { position:absolute; left:100px; right:0; top:0; height:auto; border:4px solid #ff9a3c; border-radius:18px; background:rgba(255,154,60,.08); padding:14px 30px; }
#fd-cb .k { font:500 28px "JetBrains Mono"; color:#6b7785; letter-spacing:3px; }
#fd-cb .v { font:900 44px "Inter"; color:#ff9a3c; letter-spacing:-.5px; margin-top:6px; line-height:1.05; }
""", html=hud("20 JAN 2026", [("0", HOT, 0)], HOT) + tl_svg + """
<div class="photo" id="fd-p" style="opacity:0"><img src="assets/photos/fadhlina-bernama.jpg" style="object-position:50% 22%"><div class="cr">FOTO: BERNAMA · FADHLINA SIDEK</div></div>
<div class="stamp" id="fd-st" style="opacity:0" data-layout-allow-overlap>UPSR · PT3<br>TAK AKAN KEMBALI</div>
<div id="fd-c" style="opacity:0"><div id="fd-ar">➜</div><div id="fd-cb"><div class="k">FOKUS KINI</div><div class="v">MATRIKS PEMBELAJARAN<br>MALAYSIA</div></div></div>
""", js=tl_js + f"""
tl.fromTo("#fd-p",{{opacity:0,scale:1.06}},{{opacity:1,scale:1,duration:.5,ease:"power3.out"}},{L("fad","menteri",-0.3)});
tl.fromTo("#fd-st",{{opacity:0,scale:2.4}},{{opacity:1,scale:1,duration:.16,ease:"power4.in"}},{L("fad","takakan",-0.05)});
tl.to("#fd-st",{{y:6,duration:.05,yoyo:true,repeat:3}},{L("fad","takakan",0.11)});
tl.fromTo("#fd-c",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:.35,ease:"back.out(1.6)"}},{L("fad","fokus",-0.1)});
tl.to("#fd-ar",{{x:14,duration:.3,yoyo:true,repeat:5,ease:"sine.inOut"}},{L("fad","fokus",0.4)});
""")

# ------------------------------------------------------------------ 07 TWIST 400,000
dots = "".join(f'<circle class="sd" cx="{c*42+20}" cy="{r*36+18}" r="10" fill="#1f2731"/>' for r in range(12) for c in range(22))
CN = [("0", HOT, 0), ("?", WARM, L("twist", "okt"))]
S["twist"] = dict(css=r"""
#tw-tag { position:absolute; left:80px; top:270px; }
#tw-n { position:absolute; left:80px; top:350px; font-size:220px; color:#ff9a3c; text-shadow:0 0 80px rgba(255,154,60,.5); }
#tw-svg { position:absolute; left:80px; top:620px; }
#tw-src { position:absolute; left:80px; top:1080px; }
""", html=hud("6–8 OKT 2026", CN, HOT) + f"""
<div id="tw-tag" style="opacity:0"><span class="tag warm">MURID TAHUN 4 · SERENTAK</span></div>
<div id="tw-n" class="big">0</div>
<svg id="tw-svg" width="920" height="432" viewBox="0 0 920 432">{dots}</svg>
<div id="tw-src" class="src" style="opacity:0">soalan: <span style="color:#e9eef3">LEMBAGA PEPERIKSAAN</span> · BM · BI · MAT · SAINS</div>
""", js=f"""
const tn=document.getElementById("tw-n"), TN={{v:0}};
tl.fromTo(TN,{{v:0}},{{v:400000,duration:1.3,ease:"power2.out",onUpdate:()=>{{tn.textContent=Math.round(TN.v/1000)*1000>0?Math.round(TN.v).toLocaleString("en"):"0";}}}},{L("twist","k400",-0.1)});
tl.fromTo("#tw-n",{{scale:1}},{{scale:1.06,duration:.12,yoyo:true,repeat:1,transformOrigin:"0% 50%"}},{L("twist","k400",1.2)});
tl.fromTo("#tw-tag",{{opacity:0,y:-14}},{{opacity:1,y:0,duration:.3}},{L("twist","murid",-0.3)});
tl.to("#tw-svg .sd",{{fill:"#ff9a3c",duration:.12,stagger:{{each:.009,from:"start"}}}},{L("twist","k400",0)});
tl.fromTo("#tw-src",{{opacity:0}},{{opacity:1,duration:.3}},{L("twist","murid",0.4)});
""" + hud_js("twist", CN))

# ------------------------------------------------------------------ 08 END
S["end"] = dict(css=r"""
#en-t { top:260px; text-align:center; }
#root .vc { position:absolute; top:540px; width:445px; height:470px; border-radius:24px; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; }
#root .vc .l { font:700 150px "JetBrains Mono"; line-height:1; }
#root .vc .d { font:900 46px "Inter"; letter-spacing:.5px; line-height:1.08; margin-top:24px; }
#en-a { left:80px; border:5px solid #5ad1ff; background:rgba(90,209,255,.07); }
#en-b { left:555px; border:5px solid #ff3b30; background:rgba(255,59,48,.07); }
#en-k { position:absolute; left:0; right:0; top:1060px; text-align:center; }
#en-k .tag { color:#e9eef3; font-size:34px; }
""", html=hud("KEPUTUSAN ANDA", [("?", WARM, 0)], WARM) + """
<div class="title" id="en-t" style="opacity:0">MANA LEBIH<br><span class="warm">BAIK?</span></div>
<div class="vc" id="en-a" style="opacity:0"><div class="l ice">A</div><div class="d">TANPA<br>PEPERIKSAAN<br>BESAR</div></div>
<div class="vc" id="en-b" style="opacity:0"><div class="l hot">B</div><div class="d">PEPERIKSAAN<br>BERPUSAT<br>DIPERLUKAN</div></div>
<div id="en-k" style="opacity:0"><span class="tag">KOMEN A ATAU B ↓</span></div>
""", js=f"""
tl.fromTo("#en-t",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.3,ease:"power3.out"}},0.1);
tl.fromTo("#en-a",{{opacity:0,x:-80}},{{opacity:1,x:0,duration:.35,ease:"back.out(1.6)"}},{L("end","tanpa",-0.1)});
tl.fromTo("#en-b",{{opacity:0,x:80}},{{opacity:1,x:0,duration:.35,ease:"back.out(1.6)"}},{L("end","atau",-0.1)});
tl.fromTo("#en-k",{{opacity:0,scale:1.4}},{{opacity:1,scale:1,duration:.25,ease:"power4.out"}},{L("end","komen",-0.05)});
tl.to("#en-k",{{y:16,duration:.35,yoyo:true,repeat:5,ease:"sine.inOut"}},{L("end","komen",0.35)});
tl.to(["#en-a","#en-b"],{{boxShadow:"0 0 60px rgba(255,255,255,.12)",duration:.6,yoyo:true,repeat:3}},{L("end","komen",0.2)});
""")

def scene_file(sid, dur, d):
    return f"""<template>
<style>{BASE_CSS}{d['css']}</style>
<div id="root" data-composition-id="{sid}" data-width="1080" data-height="1920" data-start="0" data-duration="{dur}">
{d['html'].replace("__S__", sid)}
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

# ------------------------------------------------------------------ CAPTIONS
FIX = {"perpreksaan": "peperiksaan", "perpreksaan.": "peperiksaan.", "PT-3": "PT3", "grade": "gred", "Razi": "Radzi", "National": "Nasional",
       "Fadlina": "Fadhlina", "Siddet": "Sidek", "metrik": "Matriks", "Ibu": "ibu", "Bapa": "bapa", "tahun": "Tahun", "Comment!": "Komen!",
       "berdebat.": "berdebat.", "kembali,": "kembali.", "fokus": "Fokus", "pembelajaran": "Pembelajaran"}
for w in W:
    if w["text"] in FIX: w["text"] = FIX[w["text"]]
def accent(t):
    for sid, st, _ in reversed(SCENES):
        if t >= st - 0.01:
            return {"hook": HOT, "fasa1": ICE, "fasa2": HOT, "sebab": ICE, "kontro": HOT, "fad": WARM, "twist": WARM, "end": WARM}[sid]
MAXC = 24
def Ln(ws): return len(" ".join(x["text"] for x in ws))
WEAK = ("di", "ke", "dan", "yang", "dengan", "kepada", "pada", "untuk", "oleh", "tak", "lebih")
def split_bal(ws):
    if Ln(ws) <= MAXC or len(ws) == 1: return [ws]
    best = min(range(1, len(ws)), key=lambda k: max(Ln(ws[:k]), Ln(ws[k:])) + (8 if ws[k-1]["text"].lower() in WEAK else 0))
    return split_bal(ws[:best]) + split_bal(ws[best:])
sents, cur = [], []
for i, w in enumerate(W):
    cur.append(w); nxt = W[i+1] if i + 1 < len(W) else None
    if nxt is None or re.search(r"[.?!…]$", w["text"]) or nxt["start"] - w["end"] > 0.35:
        sents.append(cur); cur = []
groups = []
for snt in sents:
    if Ln(snt) <= MAXC: groups.append(snt); continue
    clauses, c = [], []
    for w in snt:
        c.append(w)
        if w["text"].endswith(","): clauses.append(c); c = []
    if c: clauses.append(c)
    pack = []
    for cl in clauses:
        if pack and Ln(pack + cl) <= MAXC: pack = pack + cl
        else:
            if pack: groups.extend(split_bal(pack))
            pack = cl
    if pack: groups.extend(split_bal(pack))
cap_html, cap_js = [], []
for gi, g in enumerate(groups):
    g0 = max(0.1, g[0]["start"] - 0.05)
    nxt0 = groups[gi+1][0]["start"] - 0.05 if gi + 1 < len(groups) else TOTAL - 0.1
    g1 = min(g[-1]["end"] + 0.45, nxt0)
    if gi + 1 == len(groups): g1 = TOTAL - 0.1
    spans = "".join(f'<span class="w" id="cap-{gi}-{wi}">{w["text"]}{" " if wi + 1 < len(g) else ""}</span>' for wi, w in enumerate(g))
    cap_html.append(f'<div class="grp" id="cap-{gi}"><span class="box">{spans}<span class="cur" id="cap-{gi}-c">▌</span></span></div>')
    js = [f'tl.set("#cap-{gi}",{{opacity:1,visibility:"visible"}},{g0:.3f});']
    for wi, w in enumerate(g):
        js.append(f'tl.set("#cap-{gi}-{wi}",{{display:"inline",color:"{accent(w["start"])}"}},{max(g0, w["start"]-0.03):.3f});')
        if wi + 1 < len(g): js.append(f'tl.set("#cap-{gi}-{wi}",{{color:"{INK}"}},{g[wi+1]["start"]-0.03:.3f});')
    js.append(f'tl.set("#cap-{gi}-c",{{color:"{accent(g[0]["start"])}"}},{g0:.3f});')
    k, on = g0 + 0.4, False
    while k < g1 - 0.1:
        js.append(f'tl.set("#cap-{gi}-c",{{opacity:{1 if on else 0}}},{k:.3f});'); on = not on; k += 0.4
    js.append(f'tl.to("#cap-{gi}",{{opacity:0,duration:.1}},{g1-0.1:.3f});tl.set("#cap-{gi}",{{opacity:0,visibility:"hidden"}},{g1:.3f});')
    cap_js.append("".join(js))
CAP = f"""<template>
<style>
#root {{ position:absolute; inset:0; }}
#root .grp {{ position:absolute; left:80px; right:80px; top:1196px; text-align:left; opacity:0; visibility:hidden; }}
#root .box {{ display:inline-block; white-space:pre; font:700 46px "JetBrains Mono",monospace; color:{INK}; background:rgba(7,9,12,.86); border:2px solid #2a3440; border-radius:12px; padding:16px 26px; line-height:1.15; }}
#root .w {{ display:none; }}
#root .cur {{ margin-left:2px; }}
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
CUTS = [s for _, s, _ in SCENES[1:]]
hosts = "\n".join(f'  <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{st}" data-duration="{du}" '
                  f'data-track-index="2" data-track-kind="graphics" data-width="1080" data-height="1920"></div>' for sid, st, du in SCENES)
GLOW = [(0, "red"), (START["fasa1"], "blue"), (START["fasa2"], "red"), (START["sebab"], "blue"), (START["kontro"], "red"),
        (START["fad"], "warm"), (START["end"], "warm")]
glow_js, prev = [], "red"
for t, g in GLOW[1:]:
    if g != prev:
        glow_js.append(f'tl.to("#g-{prev}",{{opacity:0,duration:.5}},{t:.2f});tl.to("#g-{g}",{{opacity:1,duration:.5}},{t:.2f});'); prev = g
VO_DUR = 73.52
INDEX = f"""<!doctype html>
<html lang="ms">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="assets/lib/gsap.min.js"></script>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:#07090c; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; }}
#bg {{ position:absolute; inset:0; background:#07090c; }}
#dots {{ position:absolute; inset:0; background-image:radial-gradient(circle,rgba(220,235,255,.06) 1.6px,transparent 2px); background-size:36px 36px; }}
.glow {{ position:absolute; inset:0; opacity:0; }}
#g-blue {{ background:radial-gradient(ellipse 80% 45% at 50% 38%,rgba(90,209,255,.16),transparent 70%); }}
#g-red {{ background:radial-gradient(ellipse 80% 45% at 50% 38%,rgba(255,59,48,.22),transparent 70%); }}
#g-warm {{ background:radial-gradient(ellipse 80% 45% at 50% 38%,rgba(255,154,60,.18),transparent 70%); }}
#scan {{ position:absolute; inset:0; background:repeating-linear-gradient(0deg,rgba(255,255,255,.03) 0 2px,transparent 2px 6px); z-index:20; }}
#vig {{ position:absolute; inset:0; background:radial-gradient(ellipse 75% 60% at 50% 45%,transparent 55%,rgba(0,0,0,.7)); z-index:21; }}
#glitch {{ position:absolute; inset:0; z-index:22; opacity:0; }}
#glitch i {{ position:absolute; left:0; right:0; display:block; }}
#captions {{ z-index:15; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920" data-fps="30">
  <div id="bg" data-layout-ignore></div>
  <div id="dots" data-layout-ignore></div>
  <div class="glow" id="g-blue" data-layout-ignore></div>
  <div class="glow" id="g-red" data-layout-ignore></div>
  <div class="glow" id="g-warm" data-layout-ignore></div>
{hosts}
  <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}" data-track-index="3" data-track-kind="captions" data-width="1080" data-height="1920"></div>
  <div id="scan" data-layout-ignore></div>
  <div id="vig" data-layout-ignore></div>
  <div id="glitch" data-layout-ignore><i style="top:420px;height:26px;background:rgba(255,59,48,.5)"></i><i style="top:760px;height:10px;background:rgba(90,209,255,.45)"></i><i style="top:1010px;height:40px;background:rgba(255,255,255,.15)"></i><i style="top:1240px;height:8px;background:rgba(255,154,60,.55)"></i></div>
  <audio id="vo" class="clip" src="assets/voiceover.mp3" data-start="0" data-duration="{VO_DUR}" data-track-index="4" data-volume="1"></audio>
  <audio id="sfx" class="clip" src="assets/sfx.wav" data-start="0" data-duration="{TOTAL}" data-track-index="5" data-volume="0.5"></audio>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.set("#glitch",{{opacity:0,x:0}},0);
tl.fromTo("#g-red",{{opacity:0}},{{opacity:1,duration:.4}},0);
{"".join(glow_js)}
{json.dumps(CUTS)}.forEach(t => {{
  tl.to("#glitch",{{opacity:1,duration:.03}},t-0.05);
  tl.to("#glitch",{{x:18,duration:.03}},t-0.02);
  tl.to("#glitch",{{opacity:0,duration:.05}},t+0.07);
  tl.set("#glitch",{{x:0}},t+0.12);
}});
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""

os.makedirs(os.path.join(ROOT, "compositions"), exist_ok=True)
for f in os.listdir(os.path.join(ROOT, "compositions")):
    os.remove(os.path.join(ROOT, "compositions", f))
for sid, st, du in SCENES:
    open(os.path.join(ROOT, "compositions", f"{sid}.html"), "w").write(scene_file(sid, du, S[sid]))
open(os.path.join(ROOT, "compositions", "captions.html"), "w").write(CAP)
open(os.path.join(ROOT, "index.html"), "w").write(INDEX)
json.dump(dict(A=A, START=START, TOTAL=TOTAL, CUTS=CUTS), open(os.path.join(ROOT, "assets", "times.json"), "w"), indent=1)
print("SCENES", SCENES, "TOTAL", TOTAL)
print(" | ".join(" ".join(w["text"] for w in g) for g in groups))

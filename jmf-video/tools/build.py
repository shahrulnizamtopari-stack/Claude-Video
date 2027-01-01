#!/usr/bin/env python3
"""Build index.html + compositions/*.html for jmf-video ("23 Minit"), MERAH BIRU look + satellite zoom map.
Builder pattern from bersatu-video/tools/build.py. Beat times come from the transcript with T("phrase").
"""
import json, os, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO_LEN = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                               os.path.join(ROOT, "assets", "voiceover.mp3")], capture_output=True, text=True).stdout)
TOTAL = round(VO_LEN + 2.4, 2)

# ------------------------------------------------------------------ transcript + word lookup
words = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
words = words.get("words", words) if isinstance(words, dict) else words
RAW0 = [dict(text=w["text"].strip(), start=w["start"], end=w["end"]) for w in words if w["text"].strip()]
MERGE = {("tak", "akan"): "takkan", ("alpha", "teha"): "Al-Fatihah"}
FIX = {"Dezember": "Disember", "menit": "minit", "jalan": "Jalan", "Yongping": "Yong", "segamat.": "Peng-Segamat.", "Muhammad": "Mohamad", "Pegawai": "pegawai",
       "Maud": "maut", "himpet": "himpit", "jenis.": "je ni.", "nyawang": "nyawa", "sorang": "seorang", "liang?": "liang!", "Tek": "Tag", "potong,": "potong",
       "Jangan": "JANGAN", "potong!": "POTONG!"}
RAW, i = [], 0
while i < len(RAW0):
    w = RAW0[i]; nx = RAW0[i + 1] if i + 1 < len(RAW0) else None
    key = (w["text"].lower().strip(",.?"), re.sub(r"[,.?!]", "", nx["text"].lower())) if nx else None
    if key in MERGE:
        tail = re.sub(r"^[^,.?!]*", "", nx["text"])
        RAW.append(dict(text=MERGE[key] + tail, start=w["start"], end=nx["end"])); i += 2; continue
    t = w["text"]
    for a, b in FIX.items(): t = t.replace(a, b)
    RAW.append(dict(text=t, start=w["start"], end=w["end"])); i += 1
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
TOK = [norm(w["text"]) for w in RAW]
def T(phrase, after=0.0, end=False):
    ps = [norm(p) for p in phrase.split()]
    for i in range(len(TOK) - len(ps) + 1):
        if RAW[i]["start"] + 1e-6 < after: continue
        if all(TOK[i + k].startswith(p) for k, p in enumerate(ps)):
            return RAW[i + len(ps) - 1]["end"] if end else RAW[i]["start"]
    raise SystemExit(f"phrase not found: {phrase!r} after {after}")

# ------------------------------------------------------------------ cuts
C = dict(hook=0.0, adik=T("tapi dua") - .1, peta=T("malam 31") - .1, ayah=T("ayah mereka") - .1, laluan=T("mereka sekeluarga") - .1,
         rajah=T("sebuah") - .1, jangan=T("garisan yang") - .1, berita=T("dia tak sempat") - .1, maut=T("ayah maut") - .1,
         pancing=T("farid dah") - .1, liang=T("esoknya") - .1, apa=T("untuk apa") - .1, sempat=T("tapi kau") - .1,
         orang=T("yang kau pertaruhkan") - .1, sabar=T("lori depan") - .1)
IDS = list(C); CUTS = list(C.values()) + [TOTAL]
SCENES = [(i, round(CUTS[k], 3), round(CUTS[k + 1] - CUTS[k], 3)) for k, i in enumerate(IDS)]
ST = {sid: st for sid, st, _ in SCENES}; DU = {sid: d for sid, _, d in SCENES}
def L(sid, t): return round(max(0.02, t - ST[sid]), 3)
t_red = C["berita"]
# ------------------------------------------------------------------ helpers
BLUE, BLUE2, RED, INK, DIM, DIM2 = "#2f6bff", "#5b8cff", "#e5484d", "#eef0ff", "#8a93ad", "#5b6582"
GEO = json.load(open(os.path.join(ROOT, "assets", "geo", "route.json")))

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

def count_js(sel, a, b, t, d, fmt, ease="power2.out"):
    return (f'{{const el=document.querySelector("{sel}");const o={{v:{a}}};'
            f'tl.fromTo(o,{{v:{a}}},{{v:{b},duration:{d},ease:"{ease}",onUpdate:()=>{{const v=o.v;el.textContent={fmt};}}}},{t});}}\n')
def pop(sel, t, s=1.35, d=.32):
    return f'tl.fromTo("{sel}",{{opacity:0,scale:{s}}},{{opacity:1,scale:1,duration:{d},ease:"back.out(2.2)"}},{t});\n'
def rise(sel, t, y=60, d=.45):
    return f'tl.fromTo("{sel}",{{opacity:0,y:{y}}},{{opacity:1,y:0,duration:{d},ease:"power3.out"}},{t});\n'
def hide(sel): return f'tl.set("{sel}",{{opacity:0}},0);'


def txt(i, t, y, s, c=INK, e=""):
    return f'<div class="c" id="{i}" style="top:{y}px;font:900 {s}px Inter;line-height:1.04;letter-spacing:-2px;color:{c};{e}">{t}</div>'
def pl(i, t, c, y, e=""): return f'<div class="c" id="{i}" style="top:{y}px"><span class="pill {c}" style="{e}">{t}</span></div>'
def show(sel, t, s=1.45, d=.3): return hide(sel) + pop(sel, t, s, d)
def slam(sel, t): return hide(sel) + f'tl.fromTo("{sel}",{{opacity:0,scale:2.1}},{{opacity:1,scale:1,duration:.2,ease:"power4.in"}},{t:.3f});\n'
S = {}
# 01 hook: frame 0 = thumbnail
S["hook"] = dict(css="", html='<div class="kick">31 DISEMBER 2026</div><div class="c" id="hk-t" style="top:430px;font:900 290px Inter;line-height:1;letter-spacing:-10px">11:37</div>'
    + txt("hk-m", "23 MINIT", 800, 180, RED, "text-shadow:0 0 90px rgba(229,72,77,.55)") + pl("hk-p", "SEBELUM TAHUN BARU", "pr", 1040),
  js='tl.fromTo("#hk-m",{scale:1},{scale:1.1,duration:.14,yoyo:true,repeat:1},0.15);\n'
   + f'tl.fromTo("#hk-p",{{scale:1}},{{scale:1.1,duration:.16,yoyo:true,repeat:1}},{L("hook", T("tahun baru")):.3f});\n'
   + 'tl.to("#hk-t",{opacity:.55,duration:.12,yoyo:true,repeat:5,repeatDelay:.38},.5);\n')
# 02 dua beradik
t4 = T("empat"); t1 = T("baru", after=t4); t27 = T("2027")
S["adik"] = dict(css="""#root .yr { position:absolute; text-align:center; font:900 32px "Inter"; letter-spacing:6px; color:#8a93ad; }""",
  html='<div class="kick">DUA BERADIK</div>' + txt("ad-y", "2027", 420, 260, "transparent", "-webkit-text-stroke:4px rgba(255,255,255,.42)") + txt("ad-d", "DUA<br>BERADIK", 830, 170)
  + '<div class="c" id="ad-x" style="top:545px"><div style="display:inline-block;width:720px;height:12px;border-radius:6px;background:#e5484d;box-shadow:0 0 40px #e5484d;transform:rotate(-6deg)"></div></div>'
  + "".join(f'<div id="ad-{i}" class="glass" style="left:{x}px;top:{1220-h}px;width:{w}px;height:{h}px;text-align:center"><div style="font:900 {s}px Inter;line-height:1;margin-top:{p}px">{n}</div><div style="font:900 32px Inter;letter-spacing:6px;color:{DIM};margin-top:14px">TAHUN</div></div>'
     for i, x, w, h, s, p, n in (("a", 120, 440, 440, 220, 90, 4), ("b", 620, 340, 340, 160, 70, 1))),
  js=show("#ad-d", L("adik", T("dua beradik")), 1.3) + f'tl.to("#ad-d",{{opacity:0,duration:.15}},{L("adik", t4) - .45:.3f});\n' + f'tl.fromTo("#ad-y",{{opacity:.3}},{{opacity:1,duration:.35}},{L("adik", t27) - .25:.3f});\n'
   + f'tl.set("#ad-x",{{scaleX:0,opacity:1}},0);tl.to("#ad-x",{{scaleX:1,duration:.28,ease:"power3.out"}},{L("adik", t27) + .45:.3f});\n'
   + f'tl.to(["#ad-y","#ad-x"],{{opacity:.3,duration:.3}},{L("adik", t4) - .1:.3f});\n'
   + show("#ad-a", L("adik", t4)) + show("#ad-b", L("adik", t1)))
# 03 + 05 satellite map
states = json.load(open(os.path.join(ROOT, "..", "bersatu-video", "assets", "geo", "my-states.json")))
def rings(name):
    g = next(f["geometry"] for f in states["features"] if f["properties"]["name"] == name)
    ps = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
    r = max((p[0] for p in ps), key=len); n = max(1, len(r) // 260)
    return [[round(x, 4), round(y, 4)] for x, y in r[::n]]
GEO["johor"] = rings("Johor")
def mapscene(sid, labels, extra_css=""):
    im = "".join(f'<img id="{sid}-z{k}" src="../assets/map/z{k}.jpg" style="position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:50% 50%">' for k in range(5, 16))
    lb = "".join(f'<div id="{sid}-{i}" class="mlab" style="color:{c};font-size:{s}px">{t}</div>' for i, t, c, s, *_ in labels)
    return dict(css="""#root .mlab { position:absolute; left:0; top:0; font:900 34px "Inter"; line-height:1; letter-spacing:4px; white-space:nowrap; text-shadow:0 0 14px #030407,0 0 30px #030407,0 3px 8px #030407; }
#root .shade { position:absolute; left:0; right:0; }""" + extra_css,
    html=f'<div data-layout-ignore style="position:absolute;inset:0;overflow:hidden;background:#050a18">{im}<svg id="{sid}-svg" style="position:absolute;inset:0" width="1080" height="1920" viewBox="0 0 1080 1920">'
      f'<path id="{sid}-joh" fill="{RED}" fill-opacity=".34" stroke="{RED}" stroke-width="5" opacity="0"/>'
      f'<path id="{sid}-rg" fill="none" stroke="#fff" stroke-opacity=".28" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/><path id="{sid}-rd" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
      f'<path id="{sid}-fg" fill="none" stroke="{BLUE}" stroke-opacity=".4" stroke-width="24" stroke-linecap="round" stroke-linejoin="round"/><path id="{sid}-fm" fill="none" stroke="{BLUE2}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>'
      f'<path id="{sid}-sg" fill="none" stroke="{RED}" stroke-opacity=".4" stroke-width="24" stroke-linecap="round" stroke-linejoin="round"/><path id="{sid}-sv" fill="none" stroke="{RED}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>'
      f'<circle id="{sid}-r1" fill="none" stroke="{RED}" stroke-width="6"/><circle id="{sid}-r2" fill="none" stroke="{RED}" stroke-width="6"/><circle id="{sid}-pt" r="18" fill="{RED}" stroke="#fff" stroke-width="6"/>'
      f'<circle id="{sid}-fd" r="22" fill="{BLUE}" stroke="#fff" stroke-width="6"/><circle id="{sid}-sd" r="22" fill="{RED}" stroke="#fff" stroke-width="6"/></svg>{lb}'
      '<div class="shade" style="top:0;height:520px;background:linear-gradient(#030407 20%,rgba(3,4,7,.75) 62%,transparent)"></div><div class="shade" style="bottom:0;height:820px;background:linear-gradient(transparent,rgba(3,4,7,.86) 38%,#030407 75%)"></div></div>')
MAPJS = """const $=i=>document.getElementById("%s-"+i);
const wp=(p,z)=>{const n=256*Math.pow(2,z),s=Math.sin(p[1]*Math.PI/180);return [(p[0]+180)/360*n,(.5-Math.log((1+s)/(1-s))/(4*Math.PI))*n];};
const smooth=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x);};
const CY=820;
const len=a=>{let t=[0];for(let i=1;i<a.length;i++)t.push(t[i-1]+Math.hypot(a[i][0]-a[i-1][0],a[i][1]-a[i-1][1]));return t;};
const cut=(a,f)=>{const t=len(a),m=t[t.length-1]*f,o=[a[0]];for(let i=1;i<a.length;i++){if(t[i]<=m)o.push(a[i]);else{const k=(m-t[i-1])/(t[i]-t[i-1]);o.push([a[i-1][0]+(a[i][0]-a[i-1][0])*k,a[i-1][1]+(a[i][1]-a[i-1][1])*k]);break;}}return o;};
function draw(T){const s=CAM(T),z=s.z,c=wp(s.c,z);const pr=p=>{const q=wp(p,z);return [q[0]-c[0]+540,q[1]-c[1]+CY];};
 const d=a=>"M"+a.map(p=>{const q=pr(p);return q[0].toFixed(1)+" "+q[1].toFixed(1);}).join("L");
 const o=pr(G.p);
 for(let k=5;k<16;k++){const e=$("z"+k),sc=Math.pow(2,z-k),op=k==5?1:smooth(k-.55,k-.05,z);const on=op>0&&(z<k+2.6);e.style.visibility=on?"visible":"hidden";e.style.opacity=op;
  e.style.transform="translate("+(o[0]-540).toFixed(2)+"px,"+(o[1]-960).toFixed(2)+"px) scale("+sc.toFixed(5)+")";}
 const joh=$("joh");joh.setAttribute("opacity",s.joh||0);if(s.joh>0)joh.setAttribute("d",d(G.johor)+"Z");
 const put=(ids,a,op)=>ids.forEach(i=>{$(i).setAttribute("opacity",op);if(op>0&&a.length>1)$(i).setAttribute("d",d(a));});
 put(["rg","rd"],s.road>0?cut(G.road,s.road):[],s.road>0?1:0);
 const fa=s.fam>0?cut(G.fam,s.fam):[],sa=s.suv>0?cut(G.suv,s.suv):[];
 put(["fg","fm"],fa,s.fam>0?1:0);put(["sg","sv"],sa,s.suv>0?1:0);
 const at=(i,p,v)=>{const e=$(i);e.setAttribute("opacity",v);if(p){const q=pr(p);e.setAttribute("cx",q[0]);e.setAttribute("cy",q[1]);}};
 at("fd",fa[fa.length-1],s.fam>0?1:0);at("sd",sa[sa.length-1],s.suv>0?1:0);at("pt",G.p,s.pt||0);
 [0,.5].forEach((h,i)=>{const q=((T*1.1+h)%%1),e=$("r"+(i+1));at("r"+(i+1),G.p,(s.pt||0)*(1-q));e.setAttribute("r",20+q*110);});
 LAB.forEach(l=>{const e=$(l[0]),v=l[4](T,s);e.style.opacity=v;if(v>0){const q=pr(l[1]=="F"?fa[fa.length-1]:l[1]=="S"?sa[sa.length-1]:l[1]);e.style.transform="translate("+(q[0]+l[2]).toFixed(1)+"px,"+(q[1]+l[3]).toFixed(1)+"px)";}});}
{const o={t:0};tl.fromTo(o,{t:0},{t:%.3f,duration:%.3f,ease:"none",onUpdate:()=>draw(o.t)},0);draw(0);}
"""
GJS = "const G=" + json.dumps({k: GEO[k] for k in ("p", "johor", "road", "fam", "suv")}) + ";"
t_jal = T("jalan", after=C["peta"])
YP, SG, LB = "[103.0570,2.0131]", "[102.8150,2.5148]", "[103.021,2.3845]"
S["peta"] = mapscene("peta", [("l1", "JOHOR", "#fff", 64), ("l2", "YONG PENG", "#fff", 36), ("l3", "BATU 4", "#fff", 46), ("l4", "ke SEGAMAT ↑", "#fff", 34)])
S["peta"]["html"] += '<div class="kick" style="text-shadow:0 0 20px #030407">LOKASI KEJADIAN</div><div class="note" style="top:1340px;font-size:28px;color:#8a93ad">lokasi anggaran · satelit: Esri · jalan: OpenStreetMap</div>'
tj = L("peta", t_jal); D = DU["peta"]
S["peta"]["js"] = GJS + f"""const E=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;const cl=x=>Math.min(1,Math.max(0,x));
const CAM=T=>{{const a=E(cl((T-.15)/{tj - .1:.3f})),b=E(cl((T-{tj:.3f})/1.15));return {{z:5.7+2.7*a+4.5*b+.12*T,c:[103.35+(G.p[0]-103.35)*Math.max(a*.5,b),2.9+(G.p[1]-2.9)*Math.max(a*.75,b)],joh:cl((T-.35)/.3)*(1-cl((T-{tj + .15:.3f})/.3)),road:cl((T-{tj + .1:.3f})/.7),pt:cl((T-{tj + .05:.3f})/.15)}};}};
const LAB=[["l1",[103.45,2.05],-130,-30,(T)=>cl((T-.5)/.2)*(1-cl((T-{tj:.3f})/.2))],["l2",{YP},34,-18,(T)=>cl((T-{tj + .6:.3f})/.2)],["l3",G.p,46,-24,(T)=>cl((T-{tj + .95:.3f})/.15)],["l4",[103.0437,2.1028],40,-16,(T)=>cl((T-{tj + .8:.3f})/.2)]];
""" + MAPJS % ("peta", D, D)
S["laluan"] = mapscene("laluan", [("l1", "DARI KELANTAN", BLUE2, 36), ("l2", "KE JOHOR", "#fff", 36), ("lf", "KELUARGA FARID", "#fff", 38), ("ls", "SUV", RED, 46)])
S["laluan"]["html"] += '<div class="kick" style="text-shadow:0 0 20px #030407">DALAM PERJALANAN BALIK</div><div class="note" style="top:1340px;font-size:28px;color:#8a93ad">laluan anggaran · satelit: Esri · jalan: OpenStreetMap</div>'
td = L("laluan", T("dari arah")); D = DU["laluan"]
S["laluan"]["js"] = GJS + f"""const E=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;const cl=x=>Math.min(1,Math.max(0,x));
const nearF=.9925;
const CAM=T=>{{const b=E(cl((T-1.0)/1.25));return {{z:7.35+5.95*b+.05*T,c:[102.55+(G.p[0]-102.55)*Math.min(1,b*1.6),4.05+(G.p[1]-4.05)*Math.min(1,b*1.6)],fam:T<1.35?.02+(nearF-.02)*E(cl(T/1.35)):nearF+(.9968-nearF)*cl((T-1.35)/{D - 1.35:.3f}),suv:cl((T-{td:.3f})/.12)*(.32+.36*cl((T-{td:.3f})/{D - td:.3f}))}};}};
const LAB=[["l1",[102.2386,6.1254],-60,-70,(T)=>cl((T-.1)/.2)*(1-cl((T-1.2)/.2))],["l2",[103.35,1.95],-60,0,(T)=>cl((T-.5)/.2)*(1-cl((T-1.2)/.2))],["lf","F",44,-18,(T)=>cl((T-1.9)/.2)],["ls","S",44,-22,(T)=>cl((T-{td + .05:.3f})/.15)]];
""" + MAPJS % ("laluan", D, D)
# 04 ayah
S["ayah"] = dict(css="", html='<div class="kick">AYAH MEREKA</div>' + portrait("ay-p", "farid", 290, 400, 500)
  + txt("ay-l", "LEFTENAN", 965, 40, BLUE2, "letter-spacing:9px") + txt("ay-n", "MOHAMAD FARID", 1030, 104) + pl("ay-j", "PEGAWAI JMF · 34 TAHUN", "pb", 1180)
  + '<div class="note" style="top:1290px;font-size:28px">Gambar: Istana Negara / Sinar Harian</div>',
  js=f'tl.fromTo("#ay-p",{{scale:.9}},{{scale:1,duration:.45,ease:"power3.out"}},0);\n' + hide("#ay-l") + rise("#ay-l", L("ayah", T("leftenan")), 30, .3)
   + hide("#ay-n") + rise("#ay-n", L("ayah", T("mohamad")), 40, .35) + show("#ay-j", L("ayah", T("pegawai"))))
# 06 rajah (top view). Drive on the left: lorry + SUV go up in the left lane, family comes down in the right lane.
def car(c): return (f'<rect x="-62" y="-112" width="124" height="224" rx="34" fill="{c}"/><rect x="-46" y="-60" width="92" height="38" rx="10" fill="#070a14"/><rect x="-42" y="62" width="84" height="26" rx="8" fill="#070a14"/>'
   '<path d="M-44 -104h24M20 -104h24" stroke="#fff" stroke-width="10" stroke-linecap="round"/><path d="M-50 -112L-96 -250H96L50 -112Z" fill="url(#rj-g)"/>')
trees = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#101a38"/>' for x, y, r in [(90 + (i * 53) % 110, i * 190 - 1900, 58 + i % 3 * 14) for i in range(20)] + [(900 + (i * 71) % 130, i * 190 - 1990, 56 + i % 4 * 12) for i in range(20)])
t_cuba = T("cuba"); t_gar = T("garisan berkembar"); D = DU["rajah"]
S["rajah"] = dict(css="""#root .rl { position:absolute; font:900 34px "Inter"; line-height:1.15; letter-spacing:2px; text-shadow:0 0 16px #030407,0 2px 8px #030407; }""",
  html='<div class="kick">SIASATAN AWAL POLIS</div><svg data-layout-ignore style="position:absolute;left:0;top:375px" width="1080" height="900" viewBox="0 0 1080 900"><defs><linearGradient id="rj-g" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".38"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><clipPath id="rj-c"><rect width="1080" height="900"/></clipPath></defs><g clip-path="url(#rj-c)">'
  f'<g id="rj-tr">{trees}</g><rect x="250" width="580" height="900" fill="#0b1124"/><path d="M262 0V900M818 0V900" stroke="rgba(255,255,255,.35)" stroke-width="6"/>'
  '<path id="rj-dl" d="M526 0V900M554 0V900" stroke="#fff" stroke-width="10"/>'
  f'<path id="rj-tl" d="M395 1000C395 800 690 880 690 620" fill="none" stroke="{RED}" stroke-width="14" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1" opacity=".85"/>'
  '<g id="rj-l"><g transform="translate(395 430)"><rect x="-80" y="-210" width="160" height="96" rx="18" fill="#c9cfe6"/><rect x="-62" y="-192" width="124" height="30" rx="8" fill="#070a14"/><rect x="-86" y="-104" width="172" height="320" rx="10" fill="#5b6582"/><path d="M-86 0H86M-86 104H86" stroke="#3b4562" stroke-width="5"/></g></g>'
  f'<g id="rj-f"><g transform="rotate(180)">{car(BLUE)}</g></g><g id="rj-s"><g id="rj-si">{car(RED)}</g></g></g></svg>'
  f'<div class="rl" id="rj-t1" style="left:850px;top:475px;color:{BLUE2}">KELUARGA<br>FARID</div><div class="rl" id="rj-t2" style="left:850px;top:985px;color:{RED};font-size:46px">SUV</div><div class="rl" style="left:110px;top:790px;color:#c9cfe6">LORI</div>'
  + pl("rj-p", "RAJAH ILUSTRASI", "pw", 1305, "font-size:28px;padding:14px 28px"),
  js=f'tl.fromTo("#rj-tr",{{y:0}},{{y:{D*420:.0f},duration:{D:.2f},ease:"none"}},0);\n'
   f'tl.fromTo("#rj-s",{{x:395,y:1010}},{{x:395,y:800,duration:{L("rajah", t_cuba):.3f},ease:"power1.out"}},0);\n'
   f'tl.to("#rj-s",{{x:690,duration:.85,ease:"power2.inOut"}},{L("rajah", t_cuba):.3f});tl.to("#rj-s",{{y:610,duration:1.3,ease:"power1.inOut"}},{L("rajah", t_cuba):.3f});\n'
   f'tl.fromTo("#rj-si",{{rotation:0}},{{rotation:20,duration:.4,yoyo:true,repeat:1,ease:"sine.inOut"}},{L("rajah", t_cuba) + .03:.3f});\n'
   f'tl.to("#rj-tl",{{strokeDashoffset:0,duration:1.0,ease:"power1.inOut"}},{L("rajah", t_cuba) + .1:.3f});\n'
   f'tl.fromTo("#rj-f",{{x:690,y:-160}},{{x:690,y:190,duration:{D:.2f},ease:"power1.out"}},0);\n'
   + hide("#rj-t1") + f'tl.fromTo("#rj-t1",{{opacity:0}},{{opacity:1,duration:.25}},.5);\n' + show("#rj-t2", L("rajah", t_cuba) + .7)
   + f'tl.to("#rj-dl",{{attr:{{stroke:"{RED}","stroke-width":18}},duration:.16,yoyo:true,repeat:5}},{L("rajah", t_gar):.3f});\n')
# 07 JANGAN POTONG
t_jgn = T("jangan potong")
S["jangan"] = dict(css="", html='<div class="kick">GARISAN BERKEMBAR</div>'
  + "".join(f'<div id="jg-{i}" data-layout-ignore style="position:absolute;left:{x}px;top:380px;width:46px;height:860px;background:#fff;border-radius:8px;transform-origin:50% 0;box-shadow:0 0 50px rgba(255,255,255,.25)"></div>' for i, x in (("a", 464), ("b", 570)))
  + f'<div class="c" id="jg-s" style="top:640px"><div style="display:inline-block;background:{RED};padding:38px 64px;border-radius:30px;transform:rotate(-4deg);font:900 140px Inter;line-height:1;letter-spacing:-4px;box-shadow:0 0 110px rgba(229,72,77,.7)">JANGAN<br>POTONG</div></div>',
  js='tl.fromTo("#jg-a",{scaleY:0},{scaleY:1,duration:.5,ease:"power2.out"},.1);tl.fromTo("#jg-b",{scaleY:0},{scaleY:1,duration:.5,ease:"power2.out"},.22);\n' + slam("#jg-s", L("jangan", t_jgn) - .1)
   + f'tl.fromTo("#jg-s",{{x:0}},{{x:12,duration:.04,yoyo:true,repeat:7}},{L("jangan", t_jgn) + .12:.3f});\n')
# 08 berita: news photo + real headline
t_kena = T("keluarga yang")
S["berita"] = dict(css=f"""#root .hl {{ background-image:linear-gradient({RED},{RED}); background-repeat:no-repeat; background-size:0% 100%; }}""",
  html=f'<div data-layout-ignore style="position:absolute;left:0;top:0;width:1080px;height:1120px;overflow:hidden"><img id="br-i" src="../assets/photos/api.jpg" style="position:absolute;left:-300px;top:0;width:1650px;height:1120px;object-fit:cover"><div style="position:absolute;inset:0;background:linear-gradient(#030407 14%,rgba(3,4,7,.5) 30%,transparent 48%,transparent 62%,#05070d 99%)"></div></div>'
  f'<div class="kick" style="color:#fff">LOKASI KEJADIAN</div><div class="glass" id="br-c" style="left:60px;top:930px;width:960px;height:375px;background:rgba(10,13,24,.94)"></div><div id="br-t" style="position:absolute;left:110px;top:972px;width:860px">'
  f'<div style="font:900 28px Inter;letter-spacing:4px;color:{DIM}"><span style="color:{RED}">●</span> SINAR HARIAN · 1 JAN 2027</div>'
  '<div style="font:900 54px Inter;line-height:1.16;letter-spacing:-1px;margin-top:24px">SUV gagal memotong lori, <span class="hl" id="br-h1">pegawai JMF dan </span><span class="hl" id="br-h2">dua anak</span> antara empat maut</div>'
  f'<div style="font:700 28px Inter;color:{DIM};margin-top:24px">Gambar: Utusan Malaysia · tajuk asal: sinarharian.com.my</div></div>',
  js=f'tl.fromTo("#br-i",{{scale:1.12,x:30}},{{scale:1,x:-30,duration:{DU["berita"]:.2f},ease:"none"}},0);\n' + hide("#br-c") + rise("#br-c", .12, 80, .4) + hide("#br-t") + rise("#br-t", .12, 80, .4)
   + f'tl.to("#br-h1",{{backgroundSize:"100% 100%",duration:.45,ease:"power1.inOut"}},{L("berita", t_kena):.3f});tl.to("#br-h2",{{backgroundSize:"100% 100%",duration:.3,ease:"power1.inOut"}},{L("berita", t_kena) + .45:.3f});\n')
# 09 satu malam
t_ay = T("ayah maut"); t_ab = T("abang"); t_ad = T("adik"); t_ib = T("ibu"); t_hil = T("hilang")
RW = [("AYAH", "34 TAHUN", "MAUT", t_ay), ("ABANG", "4 TAHUN", "MAUT", t_ab), ("ADIK", "1 TAHUN", "MAUT", t_ad), ("IBU", "DI HOSPITAL", "PARAH", t_ib)]
h, j = '<div class="kick">SATU MALAM</div>', ""
M = [T("maut", after=t) for t in (t_ay, t_ab, t_ad)] + [T("parah")]
t_m1, t_m2, t_m3 = M[:3]
for i, (a, b, c, t) in enumerate(RW):
    y = 420 + i * 205
    h += (f'<div class="glass" id="mt-g{i}" style="left:80px;top:{y}px;width:920px;height:180px;{"border-color:rgba(91,140,255,.7);" if i == 3 else ""}"><div id="mt-t{i}" style="position:absolute;left:46px;top:36px"><div style="font:900 66px Inter;line-height:1;letter-spacing:-1px">{a}</div><div style="font:900 28px Inter;line-height:1;letter-spacing:4px;color:{DIM};margin-top:14px">{b}</div></div></div>'
          f'<div id="mt-p{i}" style="position:absolute;right:122px;top:{y + 52}px"><span class="pill {"pw" if i == 3 else "pr"}" style="font-size:34px">{c}</span></div>')
    j += hide(f"#mt-g{i}") + f'tl.fromTo("#mt-g{i}",{{opacity:0,x:-120}},{{opacity:1,x:0,duration:.3,ease:"power3.out"}},{max(.03, L("maut", t) - .12):.3f});\n' + slam(f"#mt-p{i}", L("maut", M[i]) - .1)
    if i < 3: j += f'tl.to("#mt-t{i}",{{opacity:.32,duration:.3}},{L("maut", M[i]) + .15:.3f});tl.to("#mt-g{i}",{{opacity:.5,duration:.4}},{L("maut", t_hil):.3f});\n'
S["maut"] = dict(css="", html=h, js=j)
# 10 memancing
t_ranc = T("rancang"); t_mem = T("memancing"); t_tak = T("takkan", after=t_mem)
S["pancing"] = dict(css="", html='<div class="kick">HASRAT TERAKHIR</div><svg id="pc-v" data-layout-ignore style="position:absolute;left:0;top:370px" width="1080" height="640" viewBox="0 0 1080 640">'
  '<path d="M120 590L690 90" stroke="#eef0ff" stroke-width="12" stroke-linecap="round"/><path d="M120 590L220 502" stroke="#5b6582" stroke-width="26" stroke-linecap="round"/><path d="M690 90C750 220 770 320 770 430" stroke="rgba(255,255,255,.65)" stroke-width="4" fill="none"/>'
  + "".join(f'<ellipse id="pc-r{i}" cx="770" cy="478" rx="240" ry="52" fill="none" stroke="{BLUE2}" stroke-width="5"/>' for i in range(3))
  + f'<g id="pc-b"><circle cx="770" cy="455" r="28" fill="{RED}"/><path d="M742 455a28 28 0 0 1 56 0" fill="#fff"/></g></svg>'
  f'<div class="glass" id="pc-c" style="left:80px;top:1000px;width:920px;height:330px"><div style="padding:40px 46px"><div style="font:900 28px Inter;letter-spacing:4px;color:{DIM}"><span style="color:{RED}">●</span> SINAR HARIAN · 1 JAN 2027</div><div style="font:900 64px Inter;line-height:1.1;letter-spacing:-2px;margin-top:24px">‘Kami rancang nak pergi memancing’</div></div></div>',
  js=hide("#pc-c") + rise("#pc-c", L("pancing", t_ranc), 70, .4)
   + f'tl.fromTo("#pc-b",{{y:0}},{{y:14,duration:.55,yoyo:true,repeat:3,ease:"sine.inOut"}},0);\n'
   + "".join(f'tl.fromTo("#pc-r{i}",{{scale:.12,opacity:.9,transformOrigin:"50% 50%"}},{{scale:1,opacity:0,duration:1.9,ease:"power1.out"}},{i*.62:.2f});' for i in range(3))
   + f'\ntl.to("#pc-v",{{opacity:.2,duration:.8}},{L("pancing", t_tak):.3f});tl.to("#pc-c",{{opacity:.45,duration:.9}},{L("pancing", t_tak) + .2:.3f});\n')
# 11 satu liang
t_li = T("satu", after=C["liang"]); t_li2 = T("satu", after=t_li + .5)
S["liang"] = dict(css="", html='<div class="kick">JUMAAT · 1 JANUARI 2027</div><div id="lg-f" data-layout-ignore style="position:absolute;left:80px;top:390px;width:920px;height:600px;border-radius:32px;overflow:hidden;border:2px solid rgba(255,255,255,.14);box-shadow:0 24px 70px rgba(0,0,0,.5)"><img id="lg-i" src="../assets/photos/jmf.jpg" style="position:absolute;left:0;top:-60px;width:920px;height:775px"><div style="position:absolute;inset:0;background:linear-gradient(transparent 60%,rgba(3,4,7,.75))"></div></div>'
  + '<div class="note" style="top:1010px;font-size:28px;color:#8a93ad">Istiadat pengebumian · Foto: Sinar Harian</div>'
  + f'<div id="lg-3" class="c" style="top:1075px;font:900 74px Inter;line-height:1.1;letter-spacing:-2px">TIGA BERANAK</div>' + txt("lg-1", "SATU LIANG", 1170, 140),
  js=f'tl.fromTo("#lg-i",{{scale:1}},{{scale:1.1,duration:{DU["liang"]:.2f},ease:"none"}},0);\n' + hide("#lg-3") + rise("#lg-3", L("liang", T("tiga beranak")), 30, .35) + hide("#lg-1") + rise("#lg-1", L("liang", t_li), 40, .4)
   + f'tl.fromTo("#lg-1",{{scale:1}},{{scale:1.1,duration:.2,yoyo:true,repeat:1,ease:"sine.inOut"}},{L("liang", t_li2):.3f});\n')
# 12 untuk apa
t_jim = T("jimat"); t_pem = T("pemandu suv"); t_dia = T("dia takkan")
S["apa"] = dict(css="", html=txt("ap-q", "UNTUK<br>APA?", 560, 240) + f'<div class="kick">UNTUK APA?</div><div class="glass" id="ap-c" style="left:170px;top:420px;width:740px;height:230px"></div>' + txt("ap-a", "JIMAT<br>BEBERAPA MINIT", 455, 76, DIM) + txt("ap-x", "↓", 670, 90, DIM)
  + txt("ap-4", "4", 760, 380, RED, "text-shadow:0 0 110px rgba(229,72,77,.65)") + txt("ap-n", "NYAWA", 1135, 120),
  js=f'tl.fromTo("#ap-q",{{scale:1.15}},{{scale:1,duration:.3,ease:"power3.out"}},0);tl.to("#ap-q",{{opacity:0,duration:.15}},{L("apa", t_jim) - .25:.3f});\n' + hide("#ap-c") + rise("#ap-c", L("apa", t_jim) - .1, 50, .35) + hide("#ap-a") + rise("#ap-a", L("apa", t_jim) - .1, 50, .35) + show("#ap-x", L("apa", T("belakang", after=t_jim)))
   + slam("#ap-4", L("apa", t_pem) - .05) + show("#ap-n", L("apa", t_pem) + .2)
   + f'tl.to(["#ap-c","#ap-a","#ap-x"],{{opacity:.3,duration:.5}},{L("apa", t_dia):.3f});\n')
# 13 sempat je ni: driver's view
t_masih = T("masih"); t_him = T("himpit"); t_rasa = T("rasa"); t_semp = T("sempat je"); D = DU["sempat"]
S["sempat"] = dict(css="", html='<div class="kick">KAU?</div><svg data-layout-ignore style="position:absolute;left:0;top:380px" width="1080" height="880" viewBox="0 0 1080 880">'
  '<defs><radialGradient id="sp-g"><stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset=".25" stop-color="#dfe6ff" stop-opacity=".4"/><stop offset="1" stop-color="#5b8cff" stop-opacity="0"/></radialGradient><linearGradient id="sp-f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#101a38"/><stop offset=".8" stop-color="#080d1c"/><stop offset="1" stop-color="#080d1c" stop-opacity="0"/></linearGradient></defs>'
  '<path d="M-100 880L450 330H660L1180 880Z" fill="url(#sp-f)"/><path id="sp-dl" d="M574 335L612 880M584 335L668 880" stroke="#fff" stroke-width="9"/>'
  '<g id="sp-h"><circle cx="-38" r="150" fill="url(#sp-g)"/><circle cx="38" r="150" fill="url(#sp-g)"/><circle cx="-38" r="17" fill="#fff"/><circle cx="38" r="17" fill="#fff"/></g>'
  f'<g id="sp-l"><rect x="130" y="130" width="390" height="480" rx="16" fill="#4a5470"/><rect x="146" y="146" width="358" height="400" rx="8" fill="#5b6582"/><path d="M325 146V546" stroke="#343d57" stroke-width="7"/><path d="M300 300V400M350 300V400" stroke="#c9cfe6" stroke-width="9" stroke-linecap="round"/><rect x="148" y="560" width="78" height="32" rx="6" fill="{RED}"/><rect x="424" y="560" width="78" height="32" rx="6" fill="{RED}"/><rect x="170" y="610" width="80" height="44" rx="8" fill="#0a0d16"/><rect x="400" y="610" width="80" height="44" rx="8" fill="#0a0d16"/></g></svg>'
  '<div id="sp-b" style="position:absolute;left:400px;top:420px;background:#fff;color:#0a0f1f;font:900 66px Inter;line-height:1;letter-spacing:-1px;padding:38px 50px;border-radius:52px 52px 52px 10px;transform-origin:0 100%">sempat je ni…</div>' + pl("sp-p", "KAU MASIH BOLEH UBAH", "pb", 1250),
  js=f'tl.fromTo("#sp-l",{{scale:.8,transformOrigin:"50% 60%"}},{{scale:1.12,duration:{D:.2f},ease:"none"}},0);tl.fromTo("#sp-h",{{x:640,y:350,scale:.12}},{{x:850,y:520,scale:1.5,duration:{D:.2f},ease:"power2.in"}},0);\n'
   + show("#sp-p", L("sempat", t_masih)) + f'tl.to("#sp-p",{{opacity:0,duration:.2}},{L("sempat", t_him) - .5:.3f});\n'
   + f'tl.to("#sp-dl",{{attr:{{stroke:"{RED}"}},duration:.15,yoyo:true,repeat:5}},{L("sempat", T("garisan", after=t_him)):.3f});\n' + show("#sp-b", L("sempat", t_rasa) - .1, .4, .35))
# 14 anak orang
t_ao = T("itu anak"); t_so = T("itu suami"); t_bk = T("bukan nyawa")
S["orang"] = dict(css="", html='<div class="kick">YANG KAU PERTARUHKAN</div>' + txt("or-0", "BUKAN NYAWA<br>KAU SEORANG", 640, 112, DIM) + txt("or-1", "ITU ANAK<br>ORANG.", 440, 176) + txt("or-2", "ITU SUAMI<br>ORANG.", 860, 176, RED, "text-shadow:0 0 90px rgba(229,72,77,.5)"),
  js=show("#or-0", .2, 1.25) + f'tl.to("#or-0",{{opacity:0,duration:.12}},{L("orang", t_ao) - .14:.3f});\n' + slam("#or-1", L("orang", t_ao)) + slam("#or-2", L("orang", t_so)))
# 15 sabar
t_sab = T("sabar"); t_alf = T("al-fatihah".replace("-", "")); t_tag = T("tag kawan")
S["sabar"] = dict(css="", html='<div class="kick">LORI DEPAN LAMBAT?</div>' + txt("sb-q", "LORI DEPAN<br>LAMBAT?", 560, 150, DIM) + txt("sb-s", "SABAR.", 400, 250, INK, "letter-spacing:-8px;text-shadow:0 0 110px rgba(47,107,255,.7)")
  + '<div id="sb-c" style="position:absolute;inset:0"><div class="glass" style="left:80px;top:740px;width:920px;height:330px"></div>' + portrait("sb-p", "farid", 130, 795, 220)
  + f'<div style="position:absolute;left:400px;top:820px;font:900 82px Inter;line-height:1;letter-spacing:-2px">Al-Fatihah</div><div style="position:absolute;left:404px;top:925px;width:560px;font:700 31px Inter;line-height:1.4;letter-spacing:-.5px;color:#aab3cc;white-space:nowrap">Lt Mohamad Farid dan dua anaknya.<br>Takziah buat semua keluarga.</div></div>' + pl("sb-t", "TAG KAWAN YANG SUKA POTONG ↓", "pb", 1190, "font-size:36px;padding:26px 44px"),
  js=f'tl.to("#sb-q",{{opacity:0,duration:.12}},{L("sabar", t_sab) - .12:.3f});\n' + slam("#sb-s", L("sabar", t_sab)) + hide("#sb-c") + rise("#sb-c", L("sabar", t_alf) - .1, 50, .5) + show("#sb-t", L("sabar", t_tag))
   + f'tl.fromTo("#sb-t",{{scale:1}},{{scale:1.06,duration:.4,yoyo:true,repeat:3,ease:"sine.inOut"}},{L("sabar", VO_LEN):.3f});\n')

# ------------------------------------------------------------------ scene wrapper
def scene_file(sid, dur, d):
    last = sid == SCENES[-1][0]; first = sid == SCENES[0][0]
    cam = ('' if first else f'tl.fromTo("#{sid}-cam",{{opacity:0,y:40,scale:.985}},{{opacity:1,y:0,scale:1,duration:.28,ease:"power2.out"}},0);\n') + \
          ('' if sid in ("peta", "laluan") else f'tl.to("#{sid}-cam",{{scale:1.035,duration:{dur-0.3:.2f},ease:"none"}},0.28);\n')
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
W_ = RAW
KEY_RED = {"23", "minit.", "2027.", "memotong", "lori.", "garisan", "berkembar!", "JANGAN", "POTONG!", "maut.", "parah", "hilang", "jimat", "beberapa", "minit",
           "himpit,", "potong", "berkembar,", "nyawa", "orang."}
KEY_BLUE = {"Mohamad", "Farid,", "JMF,", "lorong", "sendiri.", "memancing.", "boleh.", "Sabar.", "Al-Fatihah", "empat", "setahun."}
def color(w):
    return RED if w["text"] in KEY_RED else BLUE2 if w["text"] in KEY_BLUE else None
MAXC = 30
def ln(ws): return len(" ".join(x["text"] for x in ws))
NOBREAK = {("satu", "liang."), ("JANGAN", "POTONG!"), ("tahun", "baru."), ("lorong", "sendiri."), ("suka", "hati."), ("dua", "anak."), ("sempat", "je ni.")}
def split_bal(ws):
    if ln(ws) <= MAXC or len(ws) == 1: return [ws]
    best = min(range(1, len(ws)), key=lambda k: max(ln(ws[:k]), ln(ws[k:])) + (40 if (ws[k-1]["text"], ws[k]["text"]) in NOBREAK else 0) + (12 if ws[k]["text"].lower().strip(",.") in ("ini", "pun", "lagi") else 0) + (8 if ws[k-1]["text"].lower() in ("di", "ke", "dan", "yang", "kat", "untuk", "daripada", "kepada", "pada", "ini") else 0))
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
OVERRIDE = {}
for key, lines in OVERRIDE.items():
    for a in range(len(groups)):
        for b_ in range(a + 1, len(groups) + 1):
            if " ".join(gtxt(g) for g in groups[a:b_]) == key:
                flat = [w for g in groups[a:b_] for w in g]; new = []
                for line in lines:
                    n = len(line.split()); new.append(flat[:n]); flat = flat[n:]
                groups[a:b_] = new; break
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
        c = color(w) or "#ffffff"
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
RED_ON = [(C["rajah"], .5), (C["jangan"], .8), (C["maut"], .55), (C["pancing"], 0), (C["apa"], .7), (C["orang"], .9), (C["sabar"], 0)]
red_js = "".join(f'tl.to("#b-red",{{opacity:{a},duration:.4}},{t:.2f});\n' for t, a in RED_ON)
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
  <div id="topbar"><i></i>YONG PENG-SEGAMAT</div>
  <div class="clk" id="clk-a"><i></i>11.37 MALAM</div>
  <div class="clk" id="clk-b"><i></i>4 MAUT</div>
{hosts}
  <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}" data-track-index="3" data-track-kind="captions" data-width="1080" data-height="1920"></div>
  <div id="vig" data-layout-ignore></div>
  <audio id="vo" class="clip" src="assets/voiceover.mp3" data-start="0" data-duration="{VO_LEN:.2f}" data-track-index="4" data-volume="1"></audio>
  <audio id="sfx" class="clip" src="assets/sfx.wav" data-start="0" data-duration="{TOTAL}" data-track-index="5" data-volume="0.5"></audio>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#b-blue",{{x:0,y:0}},{{x:260,y:-120,duration:{TOTAL/4:.2f},yoyo:true,repeat:3,ease:"sine.inOut"}},0);
tl.fromTo("#b-red",{{x:0,y:0}},{{x:-220,y:160,duration:{TOTAL/4:.2f},yoyo:true,repeat:3,ease:"sine.inOut"}},0);
{red_js}tl.set("#clk-a",{{opacity:1,scale:1}},0);
tl.set("#clk-b",{{opacity:0,scale:1}},0);
tl.to("#clk-a",{{scale:1.2,duration:.16,yoyo:true,repeat:1}},0.3);
tl.to("#clk-a",{{opacity:0,duration:.1}},{t_red:.2f});
tl.fromTo("#clk-b",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.2)"}},{t_red + .05:.2f});
tl.to("#clk-b",{{scale:1.2,duration:.16,yoyo:true,repeat:1}},{C["apa"] + .5:.2f});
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
json.dump({"scenes": SCENES, "beats": {k: v for k, v in globals().items() if k.startswith("t") and isinstance(v, (int, float)) and not isinstance(v, bool)}, "total": TOTAL},
          open(os.path.join(ROOT, "assets", "beats.json"), "w"), indent=1)
print("TOTAL", TOTAL); print(SCENES); print("groups:", len(groups)); print(" | ".join(gtxt(g) for g in groups))

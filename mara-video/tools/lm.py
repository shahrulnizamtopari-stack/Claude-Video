#!/usr/bin/env python3
"""LABEL MERAH component library. Used by build.py: make a Film, add scenes, call components, film.write().

Every component takes local seconds (scene clock). film.word("resit") gives the absolute time of a spoken word, and
sc.at(abs) turns it into local time. Components also log their sound: film.write() saves assets/cues.json, which
make_sfx.py turns into assets/sfx.wav, so picture and sound cannot drift apart.
"""
import html as _h, json, math, os, random, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = 1 / 30                                   # one frame
RED, WHITE, INK, GREY, SLATE, GREEN, YELLOW = "#EF331F", "#F0F2EF", "#0F1111", "#9AA0A0", "#44546E", "#2FBF71", "#FFD84A"
ENTER = ("cut", "push-up", "push-left", "dip")

FONTS = """
@font-face { font-family:"Anton"; src:url("assets/fonts/Anton.woff2") format("woff2"); }
@font-face { font-family:"DM Sans"; font-weight:700; src:url("assets/fonts/DMSans-700.woff2") format("woff2"); }
@font-face { font-family:"Barlow Condensed"; font-weight:600; src:url("assets/fonts/BarlowCondensed-600.woff2") format("woff2"); }
@font-face { font-family:"Barlow Condensed"; font-weight:700; src:url("assets/fonts/BarlowCondensed-700.woff2") format("woff2"); }
"""
CSS = FONTS + f"""
#root {{ position:absolute; inset:0; color:{WHITE}; font-family:"DM Sans",sans-serif; overflow:hidden; }}
#root .cam, #root .bg, #root .plate {{ position:absolute; inset:0; }}
#root .bg {{ background:{INK}; overflow:hidden; }}
#root .plate img {{ position:absolute; left:0; top:0; width:1080px; height:1920px; object-fit:cover; }}
#root .a {{ position:absolute; }}
#root .an {{ font-family:"Anton",sans-serif; font-weight:400; text-transform:uppercase; line-height:1.14; white-space:nowrap; }}
#root .bc {{ font-family:"Barlow Condensed",sans-serif; font-weight:600; }}
#root .kick {{ font-size:28px; font-weight:700; letter-spacing:.17em; text-transform:uppercase; color:#D5D8D6; white-space:nowrap; }}
#root .kick i {{ display:inline-block; width:6px; height:28px; background:{RED}; margin-right:16px; vertical-align:-4px; }}
#root .box {{ display:inline-block; background:{RED}; color:{WHITE}; border-radius:6px; padding:.03em .16em .05em; }}
#root .pill {{ display:inline-block; font-size:29px; font-weight:700; letter-spacing:.09em; text-transform:uppercase; border-radius:6px; padding:9px 20px 10px; white-space:nowrap; }}
#root .pw {{ background:{WHITE}; color:{INK}; }} #root .pr {{ background:{RED}; color:{WHITE}; }} #root .pd {{ background:rgba(10,12,12,.82); color:{WHITE}; }}
#root .tag {{ display:inline-block; font:700 33px "Barlow Condensed"; letter-spacing:.07em; padding:6px 15px 7px; border-radius:3px; white-space:nowrap; border:3px solid transparent; }}
#root .src {{ font:600 28px "Barlow Condensed"; letter-spacing:.05em; color:#B4BABA; white-space:nowrap; text-transform:uppercase; }}
#root .paper {{ background:#F4F2EC; color:#15181A; border-radius:8px; box-shadow:0 26px 70px rgba(0,0,0,.6); }}
#root .stamp {{ font-family:"Anton"; text-transform:uppercase; line-height:1.1; white-space:nowrap; border:8px solid; border-radius:6px; padding:6px 26px 10px; }}
"""

def esc(s): return _h.escape(s, quote=False)

class Scene:
    def __init__(self, film, sid, start, enter):
        assert enter in ENTER, enter
        self.film, self.id, self.start, self.enter = film, sid, round(start, 3), enter
        self.back, self.html, self.js, self.css, self.n, self.dur, self.leave = [], [], [], "", 0, 0, "cut"
    # -- basics
    def at(self, abs_t):
        """Absolute -> local time. Stops when the word was spoken before this scene (usually the wrong n in film.word)."""
        t = round(abs_t - self.start, 3); assert t > -.15, f"scene {self.id}: beat at {abs_t}s is before the scene starts ({self.start}s)"; return t
    def nid(self, k): self.n += 1; return f"{self.id}-{k}{self.n}"
    def cue(self, kind, t, g=1.0): self.film.cue(kind, self.start + t, g)
    def add(self, h): self.html.append(h)
    def tw(self, sel, a, b, t, d, ease="power3.out", extra=""):
        f = lambda o: "{" + ",".join(f"{k}:{json.dumps(v)}" for k, v in o.items()) + "}"
        b = dict(b, duration=round(d, 3), ease=ease)
        self.js.append(f'tl.fromTo("{sel}",{f(a)},{f(b)[:-1]}{extra}}},{round(max(0, t), 3)});')
    def rise(self, i, t, y=28, d=6 * F): self.tw(f"#{i}", dict(opacity=0, y=y), dict(opacity=1, y=0), t, d)
    def fade(self, i, t, d=6 * F): self.tw(f"#{i}", dict(opacity=0), dict(opacity=1), t, d)
    def wipe(self, i, t, d=7 * F):
        self.tw(f"#{i}", dict(clipPath="inset(-4% 100% -4% -1%)"), dict(clipPath="inset(-4% -1% -4% -1%)"), t, d, "power2.out")
    def slam(self, i, t, s=1.28, d=4 * F):
        self.tw(f"#{i}", dict(opacity=0), dict(opacity=1), t, 2 * F, "none")
        self.tw(f"#{i}", dict(scale=s), dict(scale=1), t, d, "power3.out")
    def out(self, i, t, d=5 * F): self.js.append(f'tl.to("#{i}",{{opacity:0,duration:{d:.3f}}},{round(t,3)});')
    def _pos(self, x, y, align):
        return f"top:{y}px;" + ("left:0;right:0;text-align:center" if align == "c" else f"left:{x}px")
    # -- backgrounds
    def plate(self, img, push=1.06):
        """Dark plate made by make_plate.py, with a slow push in."""
        i = self.nid("plate")
        self.back.append(f'<div class="plate" id="{i}" data-layout-ignore><img id="{i}-im" src="assets/img/{img}" alt=""></div>')
        self.push = (i, push)
    def flat(self, glow=False):
        c = "rgba(120,28,20,.42)" if glow else "rgba(70,76,76,.42)"
        self.back.append(f'<div class="plate" id="{self.nid("flat")}" data-layout-ignore style="background:radial-gradient(ellipse 75% 48% at 50% 42%,{c},transparent 72%)"></div>')
    # -- text
    def kicker(self, text, t=0.1, x=76, y=330, align="l"):
        i = self.nid("k"); self.add(f'<div class="a kick" id="{i}" style="{self._pos(x,y,align)}"><i></i>{esc(text)}</div>'); self.fade(i, t); return i
    def head(self, text, t, x=76, y=390, size=128, color=WHITE, align="l", mode="rise"):
        i = self.nid("h"); self.add(f'<div class="a an" id="{i}" style="{self._pos(x,y,align)};font-size:{size}px;color:{color}">{text}</div>')
        if mode == "slam": self.slam(i, t); self.cue("impact", t)
        else: self.rise(i, t)
        return i
    def box(self, text, t, x=76, y=540, size=112, align="l", mode="wipe", hit=None):
        """Red box behind the punch phrase. wipe = quiet, slam = with an impact."""
        i = self.nid("b"); self.add(f'<div class="a" id="{i}-w" style="{self._pos(x,y,align)}"><span class="an box" id="{i}" style="font-size:{size}px">{text}</span></div>')
        if mode == "slam": self.slam(i, t)
        else: self.wipe(i, t)
        if hit if hit is not None else mode == "slam": self.cue("impact", t)
        return i
    def pill(self, text, t, x=76, y=700, kind="w", align="l", size=29):
        i = self.nid("p"); self.add(f'<div class="a" id="{i}-w" style="{self._pos(x,y,align)}"><span class="pill p{kind}" id="{i}" style="font-size:{size}px">{esc(text)}</span></div>'); self.wipe(i, t); return i
    def tag(self, kind, source="", t=0.08, x=76, y=330):
        """Who is speaking. FAKTA only for things a named source proves."""
        st = {"FAKTA": f"background:{WHITE};color:{INK}", "DAKWAAN": f"background:{RED};color:{WHITE}", "KOMENTAR": f"background:{SLATE};color:{WHITE}",
              "KENYATAAN": f"border-color:{RED};background:rgba(8,10,10,.8);color:{WHITE}", "MENURUT": f"border-color:{RED};background:rgba(8,10,10,.8);color:{WHITE}"}
        key = kind.split()[0]; assert key in st, f"unknown tag {kind}"
        if key == "FAKTA": assert source, "FAKTA needs a source line"
        i = self.nid("t"); self.add(f'<div class="a" id="{i}-w" style="left:{x}px;top:{y}px"><span class="tag" id="{i}" style="{st[key]}">{esc(kind)}</span></div>'); self.wipe(i, t, 5 * F)
        if source:
            j = self.nid("s"); self.add(f'<div class="a src" id="{j}" style="left:{x}px;top:{y+62}px">SUMBER: {esc(source)}</div>'); self.fade(j, t + .15)
        return i
    def motto(self, text, t, y=1320, w=520):
        i = self.nid("m"); self.add(f'<div class="a" id="{i}l" style="left:{540-w//2}px;top:{y}px;width:{w}px;height:6px;background:{RED}"></div><div class="a an" id="{i}" style="left:0;right:0;text-align:center;top:{y+34}px;font-size:62px;color:#C9CDCB">{text}</div>')
        self.wipe(i + "l", t, 8 * F); self.fade(i, t + .2)
    def stamp(self, text, t, x=560, y=1180, size=92, rot=-7, color=RED):
        i = self.nid("st"); self.add(f'<div class="a stamp" id="{i}" style="left:{x}px;top:{y}px;font-size:{size}px;color:{color};border-color:{color};background:rgba(10,12,12,.82)">{text}</div>')
        self.js.append(f'tl.set("#{i}",{{rotation:{rot}}},0);'); self.slam(i, t, 1.3, 4 * F); self.cue("stamp", t); return i
    # -- objects
    def cutout(self, img, t, x, y, h, name="", sub="", nx=None, ny=None):
        i = self.nid("cut"); self.add(f'<img class="a" id="{i}" src="assets/img/{img}" alt="" style="left:{x}px;top:{y}px;height:{h}px">'); self.rise(i, t, 46, 8 * F)
        if name: self.box(name, t + .3, nx or x, ny or y + h - 190, 74)
        if sub: self.pill(sub, t + .5, nx or x, (ny or y + h - 190) + 104, "d")
    def chain(self, items, y=520, gap=250, size=92):
        """items = [(icon svg inner, text, t)]; the last one is red."""
        for k, (ic, text, t) in enumerate(items):
            last = k == len(items) - 1; c = RED if last else WHITE; i = self.nid("c"); yy = y + k * gap
            self.add(f'<div class="a" id="{i}" style="left:76px;top:{yy}px;width:900px;height:170px"><svg class="a" style="left:0;top:0" width="170" height="170" viewBox="0 0 170 170"><circle cx="85" cy="85" r="80" fill="rgba(12,14,14,.7)" stroke="{c if last else "#5A6060"}" stroke-width="{5 if last else 3}"/><g transform="translate(43 43) scale(3.5)" fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ic}</g></svg><div class="a an" style="left:212px;top:{85-size*.57:.0f}px;font-size:{size}px;color:{c}">{text}</div></div>')
            self.rise(i, t, 34); self.cue("tick", t, 1.3 if last else 1)
            if k: self.add(f'<div class="a" id="{i}v" style="left:159px;top:{yy-gap+176}px;width:4px;height:{gap-182}px;background:#5A6060"></div>'); self.tw(f"#{i}v", dict(scaleY=0, transformOrigin="50% 0%"), dict(scaleY=1), t - .12, 5 * F)
    def timeline(self, rows, y=430, gap=330, x=112, bottom=1330):
        """rows = [(year, pill, t)]; last row red."""
        i = self.nid("ln"); self.add(f'<div class="a" id="{i}" style="left:{x}px;top:{y-60}px;width:6px;height:{bottom-y+60}px;background:{RED}"></div>'); self.tw(f"#{i}", dict(scaleY=0, transformOrigin="50% 0%"), dict(scaleY=1), .05, .5, "power2.inOut")
        for k, (yr, pl, t) in enumerate(rows):
            last = k == len(rows) - 1; d = self.nid("d"); yy = y + k * gap
            self.add(f'<div class="a" id="{d}" style="left:{x-16}px;top:{yy+62}px;width:38px;height:38px;border-radius:50%;background:{INK};border:9px solid {RED if last else WHITE}"></div>'); self.slam(d, t - .1, 1.7, 5 * F)
            self.head(yr, t, x + 66, yy, 142, RED if last else WHITE); self.pill(pl, t + .25, x + 66, yy + 168, "r" if last else "w"); self.cue("tick", t)
    def numlist(self, items, x=178, y=980, gap=104, size=58):
        for k, (text, t) in enumerate(items):
            i = self.nid("n"); self.add(f'<div class="a an" id="{i}" style="left:{x}px;top:{y+k*gap}px;font-size:{size}px"><span class="box" style="font-size:{size*.86:.0f}px;margin-right:22px">{k+1:02d}</span>{text}</div>'); self.rise(i, t); self.cue("tick", t)
    def cards(self, items):
        """items = [dict(x,y,w,t, img=… | title=…, brand=…, meta=…, under=t2)]. Use real screenshots for real news."""
        for c in items:
            i = self.nid("card"); x, y, w, t = c["x"], c["y"], c["w"], c["t"]
            body = (f'<img src="assets/img/{c["img"]}" alt="" style="width:{w}px;display:block;border-radius:8px">' if "img" in c else
                    f'<div style="height:64px;background:{c.get("bar","#1C2A5E")};border-radius:8px 8px 0 0;color:#fff;font:700 28px \'DM Sans\';line-height:64px;padding-left:30px">{esc(c["brand"])}</div><div style="padding:28px 30px 14px;font:700 {c.get("size",46)}px \'DM Sans\';line-height:1.22;letter-spacing:-.01em">{c["title"]}</div><div style="padding:0 30px 26px;font:700 25px \'DM Sans\';color:#6A7070">{esc(c["meta"])}</div>')
            self.add(f'<div class="a paper" id="{i}" style="left:{x}px;top:{y}px;width:{w}px">{body}</div>'); self.rise(i, t, 40, 7 * F); self.cue("paper", t)
            if "under" in c:
                j = i + "u"; ux, uy, uw = c["line"]; self.add(f'<div class="a" id="{j}" style="left:{x+ux}px;top:{y+uy}px;width:{uw}px;height:7px;background:{RED}"></div>'); self.wipe(j, c["under"], 8 * F)
    def scales(self, left, right, t, tilt_t, y=560, deg=-15):
        i = self.nid("sc"); L = 330; g = self.film.gsapnum
        self.add(f'''<svg class="a" id="{i}" style="left:0;top:{y}px;overflow:visible" width="1080" height="560" viewBox="0 0 1080 560">
<path d="M540 60 L486 500 H594Z" fill="#3A4040"/><rect x="430" y="500" width="220" height="14" rx="7" fill="#3A4040"/>
<line id="{i}b" x1="{540-L}" y1="60" x2="{540+L}" y2="60" stroke="{WHITE}" stroke-width="9" stroke-linecap="round"/><circle cx="540" cy="60" r="17" fill="{RED}"/>
<g id="{i}l"><path d="M0 0 L-105 175 M0 0 L105 175" stroke="#C9CDCB" stroke-width="4"/><path d="M-125 175 H125 Q0 235 -125 175Z" fill="#9AA0A0"/><rect x="-115" y="78" width="230" height="98" rx="6" fill="{RED}"/><text x="0" y="152" text-anchor="middle" font-family="Anton" font-size="66" fill="{WHITE}">{esc(left)}</text></g>
<g id="{i}r"><path d="M0 0 L-105 175 M0 0 L105 175" stroke="#C9CDCB" stroke-width="4"/><path d="M-125 175 H125 Q0 235 -125 175Z" fill="#9AA0A0"/><rect x="-115" y="78" width="230" height="98" rx="6" fill="{WHITE}"/><text x="0" y="152" text-anchor="middle" font-family="Anton" font-size="66" fill="{INK}">{esc(right)}</text></g></svg>''')
        self.fade(i, t)
        self.js.append(f'''{{const q=s=>document.querySelector("#{i}"+s),o={{a:0}};const put=()=>{{const r=o.a*Math.PI/180,c=Math.cos(r)*{L},s=Math.sin(r)*{L};
q("b").setAttribute("x1",540-c);q("b").setAttribute("y1",60-s);q("b").setAttribute("x2",540+c);q("b").setAttribute("y2",60+s);
q("l").setAttribute("transform",`translate(${{540-c}} ${{60-s}})`);q("r").setAttribute("transform",`translate(${{540+c}} ${{60+s}})`);}};put();
tl.fromTo(o,{{a:0}},{{a:{deg},duration:.45,ease:"back.out(1.8)",onUpdate:put}},{round(tilt_t,3)});}}'''); self.cue("impact", tilt_t + .1, .7)
    def document(self, lines, hl, t, label=None, x=130, y=470, w=820, size=40, title="", under=None):
        """Paper paragraph. hl = [(line index, t)] yellow sweep per line. label = (text, t) slapped on, tilted."""
        i = self.nid("doc"); lh = size * 1.5; top = 104 if title else 44
        rows = "".join(f'<div style="position:relative;height:{lh}px;white-space:nowrap"><span class="a" id="{i}y{k}" style="left:-10px;right:-10px;top:4px;bottom:4px;background:{YELLOW}"></span><span style="position:relative">{ln}</span></div>' if any(k == a for a, _ in hl) else f'<div style="height:{lh}px;white-space:nowrap">{ln}</div>' for k, ln in enumerate(lines))
        ttl = f'<div class="a" style="left:48px;top:34px;font:700 28px \'DM Sans\';letter-spacing:.12em;color:#6A7070">{esc(title)}</div>' if title else ""
        self.add(f'<div class="a paper" id="{i}" style="left:{x}px;top:{y}px;width:{w}px;height:{top+lh*len(lines)+44:.0f}px;border:5px solid {RED}">{ttl}<div class="a" style="left:48px;top:{top}px;right:48px;font:700 {size}px \'DM Sans\';line-height:{lh}px">{rows}</div></div>')
        self.rise(i, t, 60, 8 * F); self.cue("paper", t)
        for k, ht in hl: self.wipe(f"{i}y{k}", ht, 10 * F); self.cue("marker", ht)
        if label:
            j = self.nid("lb"); self.add(f'<div class="a an" id="{j}" style="left:{x+90}px;top:{y+top+lh*.6:.0f}px;font-size:92px;background:{RED};padding:4px 40px 10px;box-shadow:0 16px 40px rgba(0,0,0,.5)">{label[0]}</div>'); self.js.append(f'tl.set("#{j}",{{rotation:7}},0);'); self.slam(j, label[1], 1.35); self.cue("stamp", label[1])
    def equation(self, a, b, t, strike=None, y=600, size=96):
        i = self.nid("eq"); self.add(f'<div class="a" id="{i}-w" style="left:0;right:0;top:{y}px;text-align:center"><span id="{i}" class="an" style="position:relative;display:inline-block;font-size:{size}px">{a} <span style="color:{RED}">=</span> {b}<svg class="a" id="{i}x" style="left:-20px;top:0" width="calc(100% + 40px)" height="100%" viewBox="0 0 100 100" preserveAspectRatio="none"><line x1="0" y1="72" x2="100" y2="34" stroke="{RED}" stroke-width="10" vector-effect="non-scaling-stroke"/></svg></span></div>')
        self.rise(i, t)
        if strike is None: self.js.append(f'tl.set("#{i}x",{{opacity:0}},0);')
        else: self.wipe(i + "x", strike, 6 * F); self.cue("slash", strike)
    def arc(self, parts, total, t, y=560, marker=None):
        """Seat arc with counters. parts = [(value, colour, label, t)]"""
        i = self.nid("arc"); few = total <= 120; rows, pts = (4 if few else 7), []
        rad = [(290 + 60 * r if few else 250 + 40 * r) for r in range(rows)]; s = sum(rad); cnt = [round(total * r / s) for r in rad]; cnt[-1] += total - sum(cnt)
        for r, n in zip(rad, cnt): pts += [(math.pi * (1 - k / (n - 1)), r) for k in range(n)]
        pts.sort(key=lambda p: (-p[0], p[1])); dots = "".join(f'<circle class="{i}d" cx="{540+r*math.cos(a):.1f}" cy="{530-r*math.sin(a):.1f}" r="{21 if few else 12}" fill="#4A5254"/>' for a, r in pts)
        self.add(f'<svg class="a" id="{i}" style="left:0;top:{y}px" width="1080" height="560" viewBox="0 0 1080 560">{dots}</svg>'); self.fade(i, t)
        base = 0; step = 1080 // len(parts)
        for k, (v, col, lab, pt) in enumerate(parts):
            n = self.nid("num"); self.add(f'<div class="a" id="{n}" style="left:{k*step}px;width:{step}px;top:{y+590}px;text-align:center"><div class="an" id="{n}v" style="font-size:150px;color:{col}">0</div><div class="kick" style="color:#D5D8D6">{esc(lab)}</div></div>'); self.fade(n, pt)
            self.js.append(f'{{const d=document.querySelectorAll(".{i}d"),e=document.querySelector("#{n}v"),o={{v:0}};tl.fromTo(o,{{v:0}},{{v:{v},duration:.7,ease:"power2.out",onUpdate:()=>{{const c=Math.round(o.v);e.textContent=c;for(let j=0;j<{v};j++)d[{base}+j].setAttribute("fill",j<c?"{col}":"#4A5254");}}}},{round(pt,3)});}}')
            self.cue("count", pt, 1); base += v
    def checklist(self, items, y=600, gap=122):
        for k, (ok, text, t) in enumerate(items):
            i = self.nid("ck"); c = GREEN if ok else RED; p = "M8 24 L20 36 L42 10" if ok else "M10 10 L40 40 M40 10 L10 40"
            self.add(f'<div class="a" id="{i}" style="left:76px;top:{y+k*gap}px;width:928px;height:102px;background:rgba(10,15,18,.84);border-left:8px solid {WHITE if ok else RED}"><svg class="a" style="left:30px;top:26px" width="50" height="50" viewBox="0 0 50 50"><path d="{p}" stroke="{c}" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg><div class="a bc" style="left:108px;top:22px;font-size:48px;white-space:nowrap">{text}</div></div>')
            self.rise(i, t, 26); self.cue("tick", t)
    def versus(self, left, right, t, link="", y=470, link_t=None):
        """Two round portraits + connector. left/right = (img, name, role)"""
        for k, (im, nm, rl) in enumerate((left, right)):
            i = self.nid("pt"); cx = 270 + 540 * k
            self.add(f'<div class="a" id="{i}" style="left:{cx-200}px;top:{y}px;width:400px;text-align:center"><img src="assets/img/{im}" alt="" style="width:230px;height:230px;border-radius:50%;border:7px solid {WHITE};object-fit:cover;object-position:50% 12%;display:inline-block"><div class="bc" style="font-size:42px;margin-top:14px">{esc(nm)}</div><div class="bc" style="font-size:32px;color:#B4BABA">{esc(rl)}</div></div>'); self.rise(i, t + k * .12)
        if link: self.pill(link, link_t or t + .5, 0, y + 400, "w", "c", 36)
    def crack(self, cx, cy, t, n=9, r=360, seed=3):
        rng = random.Random(seed); i = self.nid("cr"); ps = []
        for k in range(n):
            a = 2 * math.pi * k / n + rng.uniform(-.2, .2); d = 0; p = [(cx, cy)]
            while d < r * rng.uniform(.7, 1): d += r / 6; a += rng.uniform(-.38, .38); p.append((cx + d * math.cos(a), cy + d * math.sin(a)))
            ps.append("M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in p))
        self.add(f'<svg class="a" id="{i}" data-layout-ignore style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920"><path d="{" ".join(ps)}" stroke="{WHITE}" stroke-width="4" fill="none"/></svg>')
        self.tw(f"#{i}", dict(opacity=0, scale=.25, transformOrigin=f"{cx}px {cy}px"), dict(opacity=1, scale=1), t, 4 * F); self.cue("impact", t)

class Film:
    gsapnum = staticmethod(lambda v: round(v, 3))
    def __init__(self, topic, total, brand="", transcript=None, vo_len=0):
        self.topic, self.total, self.brand, self.vo_len, self.scenes, self.cues, self.words = topic, total, brand, vo_len, [], [], []
        if transcript:
            self.words = json.load(open(os.path.join(ROOT, transcript)))
            if isinstance(self.words, dict): self.words = self.words["words"]
    def word(self, w, n=1, end=False):
        """Absolute time of the n-th time a word is spoken. Fails loudly when the word is not in the transcript."""
        k = 0; norm = lambda s: re.sub(r"[^\w]", "", s.lower())
        for x in self.words:
            if norm(x.get("text", x.get("word", ""))) == norm(w):
                k += 1
                if k == n: return x["end" if end else "start"]
        raise KeyError(f"'{w}' #{n} not in transcript")
    def cue(self, kind, t, g=1.0): self.cues.append(dict(kind=kind, t=round(t, 3), g=g))
    def riser(self, hit): self.cue("riser", hit)
    def scene(self, sid, start, enter="cut"):
        s = Scene(self, sid, start, enter); self.scenes.append(s); return s
    def write(self):
        sc = self.scenes; P = 7 * F; W = lambda p, s: open(os.path.join(ROOT, p), "w").write(s)
        for a, b in zip(sc, sc[1:] + [None]):
            a.dur = round((b.start if b else self.total) - a.start, 3)
            assert a.dur > 0, a.id
            a.leave = b.enter if b else "end"
        for k, s in enumerate(sc):
            if k == 0: self.cue("boom", 0)
            elif s.enter in ("push-up", "push-left", "cut"): self.cue("whoosh", s.start, 1 if s.enter != "cut" else .75)
            tail = P if s.leave.startswith("push") else 0
            s.slot = round(s.dur + tail, 3); js = list(s.js); ax = {"push-up": ("y", 1920), "push-left": ("x", 1080)}
            blur = lambda t, axis, a, b: f'tl.fromTo("#{s.id}-gb",{{attr:{{stdDeviation:"{a}"}}}},{{attr:{{stdDeviation:"{b}"}},duration:{P:.3f},ease:"power3.out",immediateRender:false}},{t:.3f});tl.set("#{s.id}-cam",{{filter:"url(#{s.id}-mb)"}},{t:.3f});tl.set("#{s.id}-cam",{{filter:"none"}},{t+P:.3f});'
            if s.enter in ax and k:
                p, v = ax[s.enter]; js.append(f'tl.fromTo("#{s.id}-cam",{{{p}:{v}}},{{{p}:0,duration:{P:.3f},ease:"power3.out"}},0);' + blur(0, p, "0 46" if p == "y" else "46 0", "0 0"))
            if s.enter == "dip" and k: js.append(f'tl.fromTo("#{s.id}-bk",{{opacity:.1}},{{opacity:1,duration:.2,ease:"none"}},0);')
            if s.leave in ax:
                p, v = ax[s.leave]; js.append(f'tl.fromTo("#{s.id}-cam",{{{p}:0}},{{{p}:{-v},duration:{P:.3f},ease:"power3.out",immediateRender:false}},{s.dur:.3f});' + blur(s.dur, p, "0 46" if p == "y" else "46 0", "0 0"))
            if getattr(s, "push", None): js.append(f'tl.fromTo("#{s.push[0]}",{{scale:1}},{{scale:{s.push[1]},duration:{s.slot},ease:"none"}},0);')
            W(f"compositions/{s.id}.html", f'''<template>
<style>{CSS}{s.css}</style>
<div id="root" data-composition-id="{s.id}" data-width="1080" data-height="1920" data-start="0" data-duration="{s.slot}">
<svg class="a" width="0" height="0" data-layout-ignore><filter id="{s.id}-mb" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur id="{s.id}-gb" stdDeviation="0 0"/></filter></svg>
<div class="cam" id="{s.id}-cam" data-layout-allow-overflow><div class="bg" id="{s.id}-bg"><div class="plate" id="{s.id}-bk">{"".join(s.back)}</div></div>
{chr(10).join(s.html)}
</div></div>
<script>(function(){{const tl=gsap.timeline({{paused:true}});
{chr(10).join(js)}
window.__timelines["{s.id}"]=tl;}})();</script>
</template>
''')
        hosts = "\n".join(f'<div id="{s.id}" data-composition-id="{s.id}" data-composition-src="compositions/{s.id}.html" data-start="{s.start}" data-duration="{min(s.slot, round(self.total-s.start,3))}" data-track-index="{1+k%2}" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:{k+1}"></div>' for k, s in enumerate(sc))
        aud = "".join(f'<audio id="{i}" class="clip" src="assets/{f}" data-start="0" data-duration="{d}" data-track-index="{n}" data-volume="{v}"></audio>\n' for i, f, d, n, v in (("vo", "voiceover.mp3", self.vo_len, 4, 1), ("sfx", "sfx.wav", self.total, 5, .8), ("music", "music.wav", self.total, 6, .5)) if os.path.exists(os.path.join(ROOT, "assets", f)))
        W("index.html", f'''<!doctype html>
<html lang="ms"><head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1920">
<script src="assets/lib/gsap.min.js"></script>
<style>{FONTS}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:#000; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; background:#000; }}
#lm-prog {{ position:absolute; left:0; top:0; width:1080px; height:9px; background:{RED}; z-index:90; }}
#lm-topic {{ position:absolute; left:76px; top:232px; font:700 28px "DM Sans"; letter-spacing:.17em; color:#E4E7E5; z-index:90; }}
#lm-topic i {{ display:inline-block; width:6px; height:28px; background:{RED}; margin-right:16px; vertical-align:-4px; }}
#lm-brand {{ position:absolute; right:76px; top:220px; font:400 40px "Anton"; color:{WHITE}; z-index:90; }}
#lm-foot {{ position:absolute; left:0; right:0; bottom:0; height:500px; background:linear-gradient(transparent,rgba(0,0,0,.42)); z-index:80; }}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{self.total}" data-width="1080" data-height="1920" data-fps="30">
{hosts}
<div id="lm-foot" data-layout-ignore></div>
<div id="lm-prog" data-layout-ignore></div>
<div id="lm-topic"><i></i>{esc(self.topic)}</div>
<div id="lm-brand">{esc(self.brand)}</div>
{aud}</div>
<script>const tl=gsap.timeline({{paused:true}});
tl.fromTo("#lm-prog",{{scaleX:0,transformOrigin:"0% 50%"}},{{scaleX:1,duration:{self.total},ease:"none"}},0);
window.__timelines["main"]=tl;</script>
</body></html>
''')
        self.cues.sort(key=lambda c: c["t"]); W("assets/cues.json", json.dumps(dict(total=self.total, cues=self.cues), indent=0))
        # pace check: the style needs something new at least every 2 s
        ev = sorted({round(c["t"], 1) for c in self.cues} | {round(s.start + float(m), 1) for s in sc for j in s.js for m in re.findall(r"},([\d.]+)\);", j)}) + [self.total]
        gaps = [(a, b) for a, b in zip(ev, ev[1:]) if b - a > 2]
        print(f"{len(sc)} scenes, {len(self.cues)} sounds, avg scene {self.total/len(sc):.1f}s;", "gaps over 2 s: " + str(gaps) if gaps else "no gap over 2 s")

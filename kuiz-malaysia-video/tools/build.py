#!/usr/bin/env python3
"""Build index.html + compositions/*.html for kuiz-malaysia-video ("Kenal Malaysia? Kuiz 7 Level", animoro studio).

Look: flat 2D illustrated backgrounds that change per level, a little boy in baju Melayu walking a path of
seven numbered arches, dark glass question card, A-D option pills, orange 3-2-1 ring, green correct answer.
All times come from the voiceover transcript (assets/transcript.json, absolute seconds).
"""
import json, os, math

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))  # [start, end, word]
VO_LEN = 90.16
TOTAL = 92.0
OR, OR2, GREEN = "#ff9a2e", "#ffb85c", "#2fb36b"


def words_between(t0, t1):
    return [w for w in W if t0 - 0.01 <= w[0] < t1 - 0.01]


# ------------------------------------------------------------------ level data (times from the transcript)
LEVELS = [
    dict(n=1, lvl=8.06, qs=9.26, qe=13.2, cnt=(13.46, 14.10, 14.82), ans=15.58, bg="merdeka",
         q="Masa umum kemerdekaan, Tunku Abdul Rahman laung “Merdeka” berapa kali?",
         opts=["3 kali", "5 kali", "7 kali", "10 kali"], ok=2, banner="7 KALI", notes=[]),
    dict(n=2, lvl=16.50, qs=17.56, qe=19.4, cnt=(19.66, 20.44, 21.08), ans=21.76, bg="sungai",
         q="Sungai mana paling panjang di Malaysia?",
         opts=["Sungai Pahang", "Sungai Kinabatangan", "Sungai Rajang", "Sungai Perak"], ok=2,
         banner="Sungai Rajang", notes=[(22.74, "Sarawak, ±563 km"), (23.50, "Bukan Sungai Pahang")]),
    dict(n=3, lvl=24.54, qs=25.42, qe=26.9, cnt=(27.08, 27.92, 28.36), ans=28.64, bg="kota",
         q="Apakah ibu negara Malaysia?",
         opts=["Putrajaya", "Kuala Lumpur", "Shah Alam", "Cyberjaya"], ok=1,
         banner="Kuala Lumpur", notes=[(30.04, "Putrajaya cuma pusat pentadbiran")]),
    dict(n=4, lvl=32.48, qs=33.38, qe=36.1, cnt=(36.32, 36.90, 37.56), ans=38.30, bg="duit",
         q="Wajah siapa ada pada semua wang kertas Malaysia?",
         opts=["Tunku Abdul Rahman", "Tuanku Abdul Rahman", "Tun Abdul Razak", "Sultan Hisamuddin Alam Shah"], ok=1,
         banner="Tuanku Abdul Rahman", notes=[(39.54, "Yang di-Pertuan Agong pertama"), (40.64, "Bukan Tunku, Perdana Menteri pertama")]),
    dict(n=5, lvl=47.14, qs=48.18, qe=50.9, cnt=(51.06, 51.84, 52.38), ans=53.12, bg="istana",
         q="Lagu Negaraku asalnya dari lagu negeri mana?",
         opts=["Johor", "Selangor", "Perak", "Kedah"], ok=2,
         banner="Perak", notes=[(53.62, "“Allah Lanjutkan Usia Sultan”")]),
    dict(n=6, lvl=57.14, qs=57.74, qe=63.0, cnt=(63.22, 63.84, 64.60), ans=65.30, bg="bendera",
         q="Masa Malaysia ditubuhkan, jalur ke-14 pada Jalur Gemilang mewakili negeri mana?",
         opts=["Brunei", "Singapura", "Sabah", "Wilayah Persekutuan"], ok=1,
         banner="Singapura", notes=[(66.30, "Kini: Kerajaan Persekutuan")]),
    dict(n=7, lvl=70.38, qs=71.42, qe=77.9, cnt=(78.10, 78.74, 79.50), ans=80.16, bg="gonjong",
         q="Kat satu negeri, raja tak semestinya anak raja sebelumnya. Dia dipilih oleh empat pembesar adat. Negeri mana?",
         opts=["Perlis", "Perak", "Negeri Sembilan", "Kelantan"], ok=2,
         banner="Negeri Sembilan", notes=[(81.32, "Dipilih oleh 4 Undang")]),
]

SCENES = [("hook", 0.0)]
for L in LEVELS:
    SCENES.append((f"l{L['n']}", round(L["lvl"] - 0.24, 2)))
    if L["n"] == 4:
        SCENES.append(("rehat", 42.85))
SCENES.append(("outro", 83.95))
SCENES = [(sid, st, round((SCENES[i + 1][1] if i + 1 < len(SCENES) else TOTAL) - st, 2)) for i, (sid, st) in enumerate(SCENES)]
ST = {sid: st for sid, st, _ in SCENES}

# ------------------------------------------------------------------ SVG painting helpers
def lin(id_, stops, x2=0, y2=1):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id_}" x1="0" y1="0" x2="{x2}" y2="{y2}">{s}</linearGradient>'


def rad(id_, stops, cx=.5, cy=.5, r=.5):
    s = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    return f'<radialGradient id="{id_}" cx="{cx}" cy="{cy}" r="{r}">{s}</radialGradient>'


def ridge(y, amp, seed, color, n=9, x0=-200, x1=1280, bottom=1920):
    """Mountain/hill silhouette: soft peaks from deterministic sines."""
    pts = []
    for i in range(n * 8 + 1):
        x = x0 + (x1 - x0) * i / (n * 8)
        h = (math.sin(i * .37 + seed) * .55 + math.sin(i * .11 + seed * 2.1) * .35 + math.sin(i * .83 + seed * .7) * .1)
        pts.append(f"{x:.0f},{y - amp * (h * .5 + .5):.0f}")
    return f'<path d="M{x0},{bottom} L{" L".join(pts)} L{x1},{bottom} Z" fill="{color}"/>'


def trees(y, n, seed, c1, c2, s0=60, s1=110, x0=-60, x1=1140):
    out = []
    for i in range(n):
        x = x0 + (x1 - x0) * ((i + .5 + .35 * math.sin(i * 7.1 + seed)) / n)
        s = s0 + (s1 - s0) * (.5 + .5 * math.sin(i * 3.3 + seed))
        out.append(f'<rect x="{x - s*.06:.0f}" y="{y - s*.2:.0f}" width="{s*.12:.0f}" height="{s*.5:.0f}" fill="#3b2a1e"/>'
                   f'<ellipse cx="{x:.0f}" cy="{y - s*.55:.0f}" rx="{s*.5:.0f}" ry="{s*.55:.0f}" fill="{c1}"/>'
                   f'<ellipse cx="{x - s*.15:.0f}" cy="{y - s*.7:.0f}" rx="{s*.26:.0f}" ry="{s*.24:.0f}" fill="{c2}"/>')
    return "".join(out)


def palms(y, xs, c="#1f3a2a", s=1.0):
    out = []
    for i, x in enumerate(xs):
        h = 260 * s * (1 + .15 * math.sin(i * 2.3))
        lean = 30 * math.sin(i * 1.7) * s
        tx, ty = x + lean, y - h
        out.append(f'<path d="M{x},{y} Q{x + lean*.2},{y - h*.5} {tx},{ty}" stroke="{c}" stroke-width="{12*s:.0f}" fill="none" stroke-linecap="round"/>')
        for a in range(7):
            ang = -math.pi + a * math.pi / 6
            ex, ey = tx + math.cos(ang) * 120 * s, ty + math.sin(ang) * 60 * s + 40 * s
            out.append(f'<path d="M{tx:.0f},{ty:.0f} Q{(tx+ex)/2:.0f},{ty - 40*s:.0f} {ex:.0f},{ey:.0f}" stroke="{c}" stroke-width="{14*s:.0f}" fill="none" stroke-linecap="round"/>')
    return "".join(out)


def stars(n, seed, y1=900, op=.8):
    out = []
    for i in range(n):
        x = (math.sin(i * 12.9898 + seed) * 43758.5453) % 1 * 1080
        y = (math.sin(i * 78.233 + seed) * 12543.123) % 1 * y1
        r = 1.2 + 2.2 * ((math.sin(i * 3.7) + 1) / 2)
        out.append(f'<circle cx="{abs(x):.0f}" cy="{abs(y):.0f}" r="{r:.1f}" fill="#fff" opacity="{op * (.4 + .6 * ((math.sin(i*5.1)+1)/2)):.2f}"/>')
    return "".join(out)


def star14(cx, cy, R, r, fill):
    pts = []
    for i in range(28):
        a = -math.pi / 2 + i * math.pi / 14
        rr = R if i % 2 == 0 else r
        pts.append(f"{cx + rr*math.cos(a):.1f},{cy + rr*math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'


def flag_svg(x, y, w):
    """Jalur Gemilang: 14 red/white stripes, blue canton over 8 stripes, yellow crescent + 14-point star."""
    h = w / 2; sh = h / 14
    s = "".join(f'<rect x="{x}" y="{y + i*sh:.1f}" width="{w}" height="{sh + .5:.1f}" fill="{"#cc0001" if i % 2 == 0 else "#ffffff"}"/>' for i in range(14))
    cw, chh = w / 2, sh * 8
    s += f'<rect x="{x}" y="{y}" width="{cw}" height="{chh:.1f}" fill="#010066"/>'
    ccx, ccy, cr = x + cw * .38, y + chh / 2, chh * .38
    s += f'<circle cx="{ccx:.1f}" cy="{ccy:.1f}" r="{cr:.1f}" fill="#ffcc00"/><circle cx="{ccx + cr*.27:.1f}" cy="{ccy:.1f}" r="{cr*.84:.1f}" fill="#010066"/>'
    s += star14(x + cw * .68, ccy, chh * .29, chh * .12, "#ffcc00")
    return s


def person_back(x, y, s=1.0, songkok="#151515", baju="#f3efe6", samping="#7b2233"):
    """Small boy seen from behind: songkok, baju Melayu, samping. (x, y) = feet centre."""
    k = s
    return f'''<g transform="translate({x},{y}) scale({k})">
<ellipse cx="0" cy="4" rx="70" ry="14" fill="#000" opacity=".28"/>
<rect x="-34" y="-110" width="26" height="110" rx="10" fill="{baju}"/><rect x="8" y="-110" width="26" height="110" rx="10" fill="{baju}"/>
<rect x="-38" y="-14" width="32" height="16" rx="7" fill="#2a2320"/><rect x="6" y="-14" width="32" height="16" rx="7" fill="#2a2320"/>
<path d="M-58,-250 Q-62,-150 -54,-96 L54,-96 Q62,-150 58,-250 Q0,-272 -58,-250 Z" fill="{baju}"/>
<path d="M-56,-170 L56,-170 L60,-92 L-60,-92 Z" fill="{samping}"/><path d="M-56,-170 L56,-170 L56,-160 L-56,-160 Z" fill="#c9a44a" opacity=".8"/>
<path d="M-58,-250 Q-86,-200 -80,-140" stroke="{baju}" stroke-width="26" fill="none" stroke-linecap="round"/>
<path d="M58,-250 Q86,-200 80,-140" stroke="{baju}" stroke-width="26" fill="none" stroke-linecap="round"/>
<path d="M-2,-250 L-2,-100" stroke="#d8d2c4" stroke-width="3"/>
<circle cx="-80" cy="-136" r="11" fill="#c98f62"/><circle cx="80" cy="-136" r="11" fill="#c98f62"/>
<rect x="-14" y="-282" width="28" height="22" fill="#b97f55"/>
<ellipse cx="0" cy="-318" rx="44" ry="46" fill="#2a1d16"/>
<ellipse cx="-44" cy="-310" rx="8" ry="12" fill="#c98f62"/><ellipse cx="44" cy="-310" rx="8" ry="12" fill="#c98f62"/>
<path d="M-42,-336 L-38,-382 Q0,-392 38,-382 L42,-336 Q0,-344 -42,-336 Z" fill="{songkok}"/>
<path d="M-38,-382 Q0,-392 38,-382" stroke="#333" stroke-width="3" fill="none"/>
</g>'''


# ------------------------------------------------------------------ backgrounds: each returns (defs, far, mid, near)
def bg_path(front):
    """Misty dawn walkway with numbered arches front..7, vanishing at (540, 780)."""
    defs = lin("pk-sky", [(0, "#1d2a33"), (.55, "#4e6168"), (1, "#8a9a98")]) + \
        lin("pk-walk", [(0, "#5f5a52"), (1, "#a59d8f")]) + \
        lin("pk-arch", [(0, "#cfc8b9"), (1, "#9f978a")], 1, 0) + \
        rad("pk-fog", [(0, "#dfe6e3", .55), (1, "#dfe6e3", 0)], .5, .5, .5) + \
        rad("pk-glow", [(0, "#ffd27a", .9), (.4, "#ffb347", .35), (1, "#ffb347", 0)])
    far = f'<rect width="1080" height="1920" fill="url(#pk-sky)"/>' + stars(40, 3, 600, .35) + \
        ridge(700, 260, 1.0, "#3a4b52") + ridge(760, 170, 4.0, "#2f3e44") + \
        '<ellipse cx="540" cy="790" rx="900" ry="120" fill="url(#pk-fog)"/>'
    vx, vy = 540, 780
    mid = f'<rect y="780" width="1080" height="1140" fill="#26343a"/>' + \
        f'<path d="M{vx-14},{vy} L{vx+14},{vy} L980,1920 L100,1920 Z" fill="url(#pk-walk)"/>'
    for i in range(1, 14):  # paving lines
        z = 1 + i * .55; yy = vy + (1560 - vy) / z
        hw = 14 + (440 - 14) * ((yy - vy) / (1920 - vy))
        mid += f'<line x1="{vx-hw:.0f}" y1="{yy:.0f}" x2="{vx+hw:.0f}" y2="{yy:.0f}" stroke="#4d483f" stroke-width="{2 + 4/z:.1f}" opacity=".6"/>'
    arches = ""
    nums = list(range(front, 8))
    for j, num in reversed(list(enumerate(nums))):
        z = 1 + j * .9
        sc = 1 / z
        base = vy + (1580 - vy) / z
        aw, ah, pw = 620 * sc, 860 * sc, 70 * sc
        x0 = vx - aw / 2
        last = num == 7
        col = "url(#pk-arch)"
        if last:
            arches += f'<ellipse cx="{vx}" cy="{base - ah*.55:.0f}" rx="{aw*.9:.0f}" ry="{ah*.7:.0f}" fill="url(#pk-glow)"/>'
            arches += f'<rect x="{x0 + pw:.0f}" y="{base - ah + aw/2:.0f}" width="{aw - 2*pw:.0f}" height="{ah - aw/2:.0f}" fill="#e7b04a"/>'
            arches += f'<path d="M{x0+pw:.0f},{base - ah + aw/2:.0f} A{aw/2-pw:.0f},{aw/2-pw:.0f} 0 0 1 {x0+aw-pw:.0f},{base - ah + aw/2:.0f} Z" fill="#e7b04a"/>'
            arches += f'<line x1="{vx}" y1="{base - ah + pw*1.2:.0f}" x2="{vx}" y2="{base:.0f}" stroke="#b07a1e" stroke-width="{6*sc:.1f}"/>'
        d = (f"M{x0:.0f},{base:.0f} L{x0:.0f},{base-ah+aw/2:.0f} A{aw/2:.0f},{aw/2:.0f} 0 0 1 {x0+aw:.0f},{base-ah+aw/2:.0f} "
             f"L{x0+aw:.0f},{base:.0f} L{x0+aw-pw:.0f},{base:.0f} L{x0+aw-pw:.0f},{base-ah+aw/2:.0f} "
             f"A{aw/2-pw:.0f},{aw/2-pw:.0f} 0 0 0 {x0+pw:.0f},{base-ah+aw/2:.0f} L{x0+pw:.0f},{base:.0f} Z")
        arches += f'<path d="{d}" fill="{col}" stroke="#6f685c" stroke-width="{4*sc:.1f}"/>'
        arches += f'<rect x="{x0 - 10*sc:.0f}" y="{base - 30*sc:.0f}" width="{pw + 20*sc:.0f}" height="{30*sc:.0f}" fill="#8d8578"/>'
        arches += f'<rect x="{x0 + aw - pw - 10*sc:.0f}" y="{base - 30*sc:.0f}" width="{pw + 20*sc:.0f}" height="{30*sc:.0f}" fill="#8d8578"/>'
        cy = base - ah - 4 * sc
        arches += f'<circle cx="{vx}" cy="{cy:.0f}" r="{44*sc:.0f}" fill="#3b3a36" stroke="{OR if last else "#e9e1cf"}" stroke-width="{6*sc:.1f}"/>'
        arches += f'<text x="{vx}" y="{cy + 18*sc:.0f}" text-anchor="middle" font-family="Inter" font-weight="900" font-size="{50*sc:.0f}" fill="{OR2 if last else "#f4efe4"}">{num}</text>'
        arches += f'<ellipse cx="{vx}" cy="{base - ah*.2:.0f}" rx="{aw*.9:.0f}" ry="{60*sc:.0f}" fill="url(#pk-fog)" opacity=".5"/>'
    near = '<ellipse cx="540" cy="1880" rx="900" ry="160" fill="url(#pk-fog)" opacity=".5"/>'
    return defs, far, mid + arches, near


def bg_merdeka():
    defs = lin("md-sky", [(0, "#c9a878"), (1, "#f0dcb4")]) + lin("md-st", [(0, "#7a5a3a"), (1, "#4a3523")])
    far = '<rect width="1080" height="1920" fill="url(#md-sky)"/><circle cx="820" cy="300" r="120" fill="#f7e9c6" opacity=".7"/>'
    far += ridge(820, 120, 2.0, "#b99467")
    mid = '<path d="M-100,900 Q540,560 1180,900 L1180,1300 L-100,1300 Z" fill="url(#md-st)"/>'
    for r in range(7):  # crowd rows on the curved stand
        yy = 700 + r * 70
        for i in range(46):
            x = -60 + i * 26 + (r % 2) * 13
            y = yy + 0.0004 * (x - 540) ** 2 * (1 - r * .06)
            mid += f'<circle cx="{x}" cy="{y:.0f}" r="9" fill="{["#3a2a1c", "#5b4330", "#2a1e14", "#e8d8b8"][(i * 7 + r * 3) % 4]}"/>'
    for x in (180, 900):  # flag poles with plain sepia flags
        mid += f'<rect x="{x}" y="560" width="8" height="420" fill="#4a3523"/><path d="M{x+8},570 l150,20 l-150,40 Z" fill="#8c3b2a"/>'
    near = '<rect y="1180" width="1080" height="740" fill="#6a8a4f"/><rect y="1180" width="1080" height="740" fill="#5d4a33" opacity=".55"/>'
    near += '<rect x="340" y="1040" width="400" height="150" fill="#3d2c1d"/><rect x="320" y="1020" width="440" height="30" fill="#2a1e14"/>'
    near += '<g transform="translate(540,1030)"><rect x="-14" y="-120" width="28" height="100" rx="10" fill="#f0e6d2"/><circle cx="0" cy="-138" r="18" fill="#2a1e14"/>'
    near += '<path d="M10,-110 L40,-170" stroke="#f0e6d2" stroke-width="12" stroke-linecap="round"/></g>'
    for i in range(14):  # foreground silhouettes of the crowd
        x = -40 + i * 84
        near += f'<ellipse cx="{x}" cy="1300" rx="50" ry="90" fill="#2a1e14"/><circle cx="{x}" cy="1190" r="34" fill="#2a1e14"/>'
    return defs, far, mid, near


def bg_sungai():
    defs = lin("sg-sky", [(0, "#8fc9c2"), (1, "#e8f1dc")]) + lin("sg-w", [(0, "#a9d6d0"), (1, "#3f8f8f")])
    far = '<rect width="1080" height="1920" fill="url(#sg-sky)"/>' + ridge(700, 200, 1.3, "#7fae94") + ridge(780, 140, 3.3, "#5e9374")
    mid = '<rect y="760" width="1080" height="1160" fill="#3f7a4f"/>'
    mid += '<path d="M520,780 C600,860 380,940 470,1040 C580,1160 240,1260 300,1440 C360,1620 120,1760 160,1920 L760,1920 C700,1760 900,1600 760,1440 C640,1300 820,1180 640,1040 C560,980 640,860 560,780 Z" fill="url(#sg-w)"/>'
    mid += trees(900, 12, 2.0, "#2f6a40", "#3f8a52", 60, 110)
    # longhouse on stilts on the right bank
    mid += '<g transform="translate(760,1140)"><rect x="0" y="0" width="300" height="70" fill="#8a5a33"/>'
    mid += ''.join(f'<rect x="{12 + i*46}" y="70" width="10" height="70" fill="#5a3a22"/>' for i in range(7))
    mid += '<path d="M-20,0 L150,-70 L320,0 Z" fill="#5a3a22"/>' + ''.join(f'<rect x="{20+i*56}" y="18" width="24" height="30" fill="#3a2414"/>' for i in range(5)) + '</g>'
    near = trees(1960, 7, 5.0, "#1f4d2c", "#2d6a3c", 200, 320) + '<path d="M150,1500 l80,-12 l-10,20 Z" fill="#7a4a2a"/>'
    near += '<g transform="translate(330,1480)"><path d="M-90,0 Q0,30 90,0 L70,20 Q0,40 -70,20 Z" fill="#6b3f22"/><circle cx="10" cy="-26" r="14" fill="#2a1d16"/><rect x="0" y="-14" width="22" height="22" fill="#e8d8b8"/></g>'
    return defs, far, mid, near


def bg_kota():
    defs = lin("kt-sky", [(0, "#2a1f4f"), (.5, "#a64d6f"), (1, "#f4a259")]) + lin("kt-w", [(0, "#f2a35e"), (1, "#3a2850")])
    far = '<rect width="1080" height="1920" fill="url(#kt-sky)"/>' + stars(30, 9, 500, .6) + '<circle cx="540" cy="860" r="150" fill="#ffd28a" opacity=".85"/>'
    mid = ''
    # left: twin towers + needle tower (KL)
    for cx in (210, 330):
        mid += f'<path d="M{cx-40},960 L{cx-40},560 L{cx-30},520 L{cx-20},430 L{cx-10},360 L{cx},230 L{cx+10},360 L{cx+20},430 L{cx+30},520 L{cx+40},560 L{cx+40},960 Z" fill="#2d2442"/>'
    mid += '<rect x="250" y="600" width="40" height="14" fill="#2d2442"/>'
    mid += '<rect x="96" y="420" width="14" height="540" fill="#2d2442"/><ellipse cx="103" cy="430" rx="40" ry="26" fill="#2d2442"/><rect x="101" y="300" width="4" height="110" fill="#2d2442"/>'
    for i in range(10):
        mid += f'<rect x="{20 + i*44}" y="{760 + (i*37)%140}" width="40" height="{200 - (i*37)%140}" fill="#3a2f55"/>'
    # right: Putrajaya domes
    mid += '<rect x="620" y="760" width="420" height="200" fill="#3a2f55"/>'
    mid += '<path d="M700,760 Q700,640 790,620 Q880,640 880,760 Z" fill="#c76b8a"/><rect x="786" y="580" width="8" height="40" fill="#c76b8a"/>'
    mid += '<rect x="960" y="520" width="26" height="240" fill="#3a2f55"/><path d="M956,520 L973,470 L990,520 Z" fill="#3a2f55"/>'
    mid += '<path d="M900,760 Q900,690 950,680 Q1000,690 1000,760 Z" fill="#4e7a6a"/>'
    for i in range(30):
        x = 40 + (i * 97) % 1000; y = 780 + (i * 53) % 160
        mid += f'<rect x="{x}" y="{y}" width="6" height="8" fill="#ffd28a" opacity=".8"/>'
    near = '<rect y="960" width="1080" height="960" fill="url(#kt-w)"/>'
    near += ''.join(f'<rect x="{(i*131)%1080}" y="{990 + i*38}" width="{120 - i*3}" height="4" fill="#ffe0a8" opacity=".5"/>' for i in range(20))
    near += '<text x="270" y="1060" text-anchor="middle" font-family="Inter" font-weight="900" font-size="34" fill="#ffffff" opacity=".7" letter-spacing="4">KUALA LUMPUR</text>'
    near += '<text x="830" y="1060" text-anchor="middle" font-family="Inter" font-weight="900" font-size="34" fill="#ffffff" opacity=".7" letter-spacing="4">PUTRAJAYA</text>'
    return defs, far, mid, near


def note(x, y, i, rot=0, w=330, col="#7fb38a"):
    """A generic banknote (not a real design): oval portrait silhouette, RM, guilloche lines."""
    h = w * .48
    return f'''<g transform="translate({x},{y}) rotate({rot})">
<rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" rx="10" fill="{col}" stroke="#2c5a3a" stroke-width="3"/>
<rect x="{-w/2+12}" y="{-h/2+12}" width="{w-24}" height="{h-24}" rx="6" fill="none" stroke="#e8f2e0" stroke-width="2" opacity=".6"/>
<ellipse cx="{w*.22}" cy="0" rx="{w*.15}" ry="{h*.34}" fill="#e8f2e0" opacity=".85"/>
<circle cx="{w*.22}" cy="{-h*.08}" r="{h*.13}" fill="#2c5a3a" opacity=".8"/><path d="M{w*.22 - h*.25},{h*.3} Q{w*.22},{h*.02} {w*.22 + h*.25},{h*.3} Z" fill="#2c5a3a" opacity=".8"/>
<text x="{-w*.38}" y="{-h*.12}" font-family="Inter" font-weight="900" font-size="{h*.26}" fill="#1f3f2a">RM{[1,5,10,20,50,100][i%6]}</text>
<path d="M{-w*.4},{h*.18} q20,-20 40,0 t40,0 t40,0 t40,0" stroke="#2c5a3a" stroke-width="2" fill="none" opacity=".7"/>
</g>'''


def bg_duit():
    defs = rad("dt-bg", [(0, "#d9ecd2", 1), (1, "#7fae8a", 1)], .5, .3, .8)
    far = '<rect width="1080" height="1920" fill="url(#dt-bg)"/>'
    far += ''.join(f'<circle cx="{540 + math.cos(i)*400:.0f}" cy="{500 + math.sin(i*1.3)*300:.0f}" r="{120 + i*20}" fill="none" stroke="#ffffff" stroke-width="2" opacity=".25"/>' for i in range(8))
    cols = ["#7fb38a", "#9cc6a0", "#c9a85e", "#8fb0d6", "#d69a8f", "#b59ad6"]
    mid = "".join(note(150 + (i * 233) % 820, 380 + (i * 157) % 420, i, (i * 37) % 50 - 25, 300, cols[i % 6]) for i in range(9))
    near = note(540, 600, 4, -6, 560, "#9cc6a0")
    near += '<text x="540" y="340" text-anchor="middle" font-family="Inter" font-weight="900" font-size="24" fill="#1f3f2a" opacity=".55" letter-spacing="3">*ILUSTRASI, BUKAN REKA BENTUK SEBENAR</text>'
    return defs, far, mid, near


def bg_istana():
    defs = lin("is-sky", [(0, "#0f1a3d"), (1, "#3d3f7a")]) + rad("is-gl", [(0, "#ffd27a", .6), (1, "#ffd27a", 0)])
    far = '<rect width="1080" height="1920" fill="url(#is-sky)"/>' + stars(70, 5, 800, .8) + '<circle cx="860" cy="260" r="70" fill="#f6eac2"/>'
    far += '<ellipse cx="540" cy="720" rx="600" ry="300" fill="url(#is-gl)"/>'
    # old wooden Malay palace on stilts with tiered roof
    mid = '<g transform="translate(540,900)">'
    mid += '<rect x="-380" y="-20" width="760" height="40" fill="#3a2414"/>' + ''.join(f'<rect x="{-360 + i*60}" y="20" width="14" height="90" fill="#2a1a0e"/>' for i in range(13))
    mid += '<rect x="-340" y="-170" width="680" height="150" fill="#8a5a2b"/>' + ''.join(f'<rect x="{-310 + i*80}" y="-140" width="40" height="80" fill="#ffcf6a" opacity=".85"/>' for i in range(8))
    mid += '<path d="M-400,-170 L-260,-300 L260,-300 L400,-170 Z" fill="#5a2e14"/><path d="M-260,-300 L-160,-400 L160,-400 L260,-300 Z" fill="#6e3a1a"/>'
    mid += '<path d="M-160,-400 L0,-500 L160,-400 Z" fill="#7d4420"/><path d="M-30,-480 L0,-540 L30,-480" stroke="#e7b04a" stroke-width="8" fill="none"/></g>'
    near = '<rect y="1010" width="1080" height="910" fill="#1d2448"/>' + trees(1060, 6, 1.0, "#14203a", "#1d2c4d", 150, 230)
    for i in range(9):  # golden music notes
        x = 120 + (i * 211) % 860; y = 250 + (i * 137) % 420; s = .8 + .4 * ((i * 7) % 3) / 2
        near += f'<g class="mnote" transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="30" rx="22" ry="16" fill="#ffcc4d" transform="rotate(-20 0 30)"/><rect x="18" y="-50" width="6" height="80" fill="#ffcc4d"/>'
        near += ('<path d="M24,-50 Q50,-40 46,-10" stroke="#ffcc4d" stroke-width="6" fill="none"/>' if i % 2 else '') + '</g>'
    return defs, far, mid, near


def bg_bendera():
    defs = lin("bd-sky", [(0, "#4f8fd6"), (1, "#bfe0f5")]) + lin("bd-sh", [(0, "#000", ), (1, "#000")])
    defs += '<linearGradient id="bd-wave" x1="0" y1="0" x2="1" y2="0">' + "".join(
        f'<stop offset="{i/10}" stop-color="#000" stop-opacity="{.22*(.5+.5*math.sin(i*1.3)):.2f}"/>' for i in range(11)) + '</linearGradient>'
    far = '<rect width="1080" height="1920" fill="url(#bd-sky)"/>'
    far += ''.join(f'<ellipse cx="{(i*277)%1080}" cy="{180 + (i*131)%500}" rx="{140 + i*12}" ry="40" fill="#fff" opacity=".55"/>' for i in range(7))
    mid = '<rect x="80" y="240" width="18" height="1000" fill="#c8ccd2"/><circle cx="89" cy="235" r="16" fill="#e7b04a"/>'
    mid += f'<g id="bd-flag">{flag_svg(98, 280, 880)}<rect x="98" y="280" width="880" height="440" fill="url(#bd-wave)"/>'
    sh = 440 / 14
    mid += f'<rect class="glowstripe" x="98" y="{280 + 13*sh:.1f}" width="880" height="{sh:.1f}" fill="none" stroke="#ffcc00" stroke-width="8" opacity="0"/></g>'
    near = ridge(1180, 100, 2.2, "#5a9a6a") + '<rect y="1150" width="1080" height="770" fill="#4a8a5a"/>'
    return defs, far, mid, near


def bg_gonjong():
    defs = lin("gj-sky", [(0, "#f08a4b"), (.6, "#f6c177"), (1, "#fbe3b0")])
    far = '<rect width="1080" height="1920" fill="url(#gj-sky)"/><circle cx="300" cy="640" r="110" fill="#fff2c9" opacity=".9"/>'
    far += ridge(760, 160, 0.4, "#c9735a") + ridge(820, 100, 2.8, "#a65d4a")
    # Minangkabau-style house with horn (gonjong) roofs
    mid = '<g transform="translate(560,960)">'
    mid += '<rect x="-330" y="-30" width="660" height="40" fill="#4a2a18"/>' + ''.join(f'<rect x="{-310 + i*62}" y="10" width="14" height="80" fill="#3a2010"/>' for i in range(11))
    mid += '<rect x="-310" y="-200" width="620" height="170" fill="#8a4a24"/>'
    mid += ''.join(f'<rect x="{-280 + i*92}" y="-170" width="46" height="90" fill="#5a2e14"/><rect x="{-276 + i*92}" y="-166" width="38" height="82" fill="none" stroke="#e0a84a" stroke-width="3"/>' for i in range(7))
    for cx, w, h in ((-200, 260, 300), (0, 300, 380), (200, 260, 300)):
        mid += (f'<path d="M{cx - w/2 - 40},{-200} Q{cx - w/2 - 20},{-200 - h*.55} {cx - w/2 - 70},{-200 - h} '
                f'Q{cx - w*.2},{-200 - h*.45} {cx},{-200 - h*.42} Q{cx + w*.2},{-200 - h*.45} {cx + w/2 + 70},{-200 - h} '
                f'Q{cx + w/2 + 20},{-200 - h*.55} {cx + w/2 + 40},{-200} Z" fill="#3b1e10"/>')
    mid += '</g>'
    near = '<rect y="1060" width="1080" height="860" fill="#8fae4a"/>'
    near += ''.join(f'<path d="M{(i*53)%1080},{1080 + (i*29)%700} l6,-26 l6,26" stroke="#6d8f34" stroke-width="4" fill="none"/>' for i in range(60))
    near += palms(1100, [60, 1010], "#3a2a18", 1.1)
    return defs, far, mid, near


BGS = dict(merdeka=bg_merdeka, sungai=bg_sungai, kota=bg_kota, duit=bg_duit, istana=bg_istana, bendera=bg_bendera, gonjong=bg_gonjong)


def bg_block(sid, art):
    defs, far, mid, near = art
    return f'''<svg class="bgsvg" viewBox="0 0 1080 1920" width="1080" height="1920" xmlns="http://www.w3.org/2000/svg"><defs>{defs}</defs>
<g id="{sid}-far">{far}</g><g id="{sid}-mid">{mid}</g><g id="{sid}-near">{near}</g></svg>'''


def parallax_js(sid, dur, push=1.06):
    return (f'tl.fromTo("#{sid}-far",{{y:0}},{{y:-14,duration:{dur:.2f},ease:"none"}},0);\n'
            f'tl.fromTo("#{sid}-mid",{{y:0,scale:1,svgOrigin:"540 900"}},{{y:-28,scale:1.03,duration:{dur:.2f},ease:"none"}},0);\n'
            f'tl.fromTo("#{sid}-near",{{y:0,scale:1,svgOrigin:"540 1200"}},{{y:-46,scale:1.06,duration:{dur:.2f},ease:"none"}},0);\n'
            f'tl.fromTo("#{sid}-bgw",{{scale:1}},{{scale:{push},duration:{dur:.2f},ease:"sine.inOut"}},0);\n')


# ------------------------------------------------------------------ scene CSS
BASE_CSS = r"""
#root { position:absolute; inset:0; color:#fff; font-family:"Inter",sans-serif; overflow:hidden; }
#root .cam { position:absolute; inset:0; }
#root .bgw { position:absolute; inset:0; transform-origin:50% 45%; }
#root .bgsvg { position:absolute; left:0; top:0; }
#root .shade { position:absolute; left:0; right:0; bottom:0; height:1200px; background:linear-gradient(to bottom,rgba(8,8,14,0),rgba(8,8,14,.55) 45%,rgba(8,8,14,.82)); }
#root .hud { position:absolute; left:60px; top:150px; display:flex; align-items:center; gap:18px; padding:12px 24px; border-radius:40px;
  background:rgba(10,10,16,.62); border:2px solid rgba(255,255,255,.14); font:800 26px "Inter"; letter-spacing:3px; }
#root .hud .dots { display:flex; gap:9px; }
#root .hud .d { width:14px; height:14px; border-radius:50%; border:2px solid rgba(255,255,255,.55); }
#root .hud .d.on { background:#ff9a2e; border-color:#ff9a2e; }
#root .hud .d.cur { border-color:#ff9a2e; box-shadow:0 0 0 3px rgba(255,154,46,.35); }
#root .ttl { position:absolute; left:0; right:0; top:470px; height:300px; text-align:center; }
#root .ttl .blob { position:absolute; left:140px; right:140px; top:20px; bottom:20px; border-radius:50%; background:radial-gradient(ellipse at center,rgba(10,8,8,.72),rgba(10,8,8,0) 70%); }
#root .ttl .tx { position:relative; top:70px; font:900 150px "Inter"; letter-spacing:4px; color:#fff; text-shadow:0 8px 30px rgba(0,0,0,.5); }
#root .ttl svg { position:absolute; left:290px; top:232px; }
#root .stack { position:absolute; left:64px; right:64px; top:700px; display:flex; flex-direction:column; align-items:stretch; }
#root .slot { position:relative; height:220px; }
#root .ring { position:absolute; left:50%; top:52px; width:150px; height:150px; margin-left:-75px; }
#root .ring .disc { position:absolute; inset:0; border-radius:50%; background:rgba(12,12,18,.85); }
#root .ring svg { position:absolute; inset:0; }
#root .ring .num { position:absolute; inset:0; text-align:center; font:900 84px/150px "Inter"; color:#fff; }
#root .ban { position:absolute; left:0; right:0; top:0; text-align:center; }
#root .ban .bt { display:inline-block; font:900 76px "Inter"; color:#ffb85c; padding:6px 34px 12px; border-radius:26px;
  background:rgba(12,10,8,.82); border:3px solid #ff9a2e; box-shadow:0 0 50px rgba(255,154,46,.45); letter-spacing:-.5px; white-space:nowrap; }
#root .ban .bn { font:800 34px "Inter"; color:#fff; margin-top:14px; text-shadow:0 3px 14px rgba(0,0,0,.9); }
#root .card { background:rgba(14,15,22,.88); border:2px solid rgba(255,255,255,.14); border-radius:30px; padding:34px 40px 38px;
  text-align:center; font:800 50px/1.28 "Inter"; box-shadow:0 26px 70px rgba(0,0,0,.5); }
#root .card .qw { padding:0 2px; border-radius:4px; }
#root .opts { margin-top:26px; display:flex; flex-direction:column; gap:16px; }
#root .opt { position:relative; display:flex; align-items:center; gap:22px; height:84px; padding:0 22px; border-radius:44px;
  background:rgba(14,15,22,.86); border:2px solid rgba(255,255,255,.16); font:700 38px "Inter"; }
#root .opt .lt { width:52px; height:52px; border-radius:50%; background:#ff9a2e; color:#1a1208; font:900 30px/52px "Inter"; text-align:center; flex:none; }
#root .opt .ck { position:absolute; right:22px; top:16px; width:52px; height:52px; border-radius:50%; background:#fff; color:#2fb36b; font:900 34px/52px "Inter"; text-align:center; opacity:0; }
#root .mark { position:absolute; right:60px; top:160px; font:800 28px "Inter"; letter-spacing:3px; color:rgba(255,255,255,.8); text-shadow:0 2px 10px rgba(0,0,0,.6); }
"""


def hud(n, done):
    dots = "".join(f'<div class="d{" on" if i < done else ""}{" cur" if i == n - 1 and done < n else ""}"></div>' for i in range(7))
    return f'<div class="hud"><span>LEVEL {n}</span><div class="dots">{dots}</div></div>'


def level_scene(L):
    sid = f"l{L['n']}"; st = ST[sid]; dur = dict((s, d) for s, _, d in SCENES)[sid]
    loc = lambda t: round(t - st, 3)
    # question words -> spoken time (char-weighted over the spoken span)
    toks = L["q"].split()
    spoken = words_between(L["qs"], L["cnt"][0])
    t0, t1 = spoken[0][0], spoken[-1][1]
    tot = sum(len(t) + 2 for t in toks); acc = 0; qt = []
    for t in toks:
        qt.append(t0 + (t1 - t0) * acc / tot); acc += len(t) + 2
    qhtml = " ".join(f'<span class="qw" id="{sid}-w{i}">{t}</span>' for i, t in enumerate(toks))
    opts = "".join(f'<div class="opt" id="{sid}-o{i}"><span class="lt">{"ABCD"[i]}</span><span>{o}</span>'
                   f'{"<span class=ck id=" + sid + "-ck>✓</span>" if i == L["ok"] else ""}</div>' for i, o in enumerate(L["opts"]))
    notes = "".join(f'<div class="bn" id="{sid}-n{i}">{tx}</div>' for i, (_, tx) in enumerate(L["notes"]))
    html = f'''<div class="bgw" id="{sid}-bgw">{bg_block(sid, BGS[L["bg"]]())}</div>
<div class="shade"></div>
{hud(L["n"], L["n"] - 1)}
<div class="mark">animoro studio</div>
<div class="ttl" id="{sid}-ttl"><div class="blob"></div><div class="tx">LEVEL {L["n"]}</div>
<svg width="500" height="40" viewBox="0 0 500 40"><path id="{sid}-ul" d="M10,26 Q160,6 300,18 T490,14" stroke="#ff9a2e" stroke-width="12" fill="none" stroke-linecap="round" stroke-dasharray="520" stroke-dashoffset="520"/></svg></div>
<div class="stack" id="{sid}-stk">
 <div class="slot">
  <div class="ring" id="{sid}-ring"><div class="ri" id="{sid}-ri" style="position:absolute;inset:0"><div class="disc"></div>
   <svg viewBox="0 0 150 150"><circle cx="75" cy="75" r="64" stroke="rgba(255,255,255,.16)" stroke-width="10" fill="none"/>
   <circle id="{sid}-arc" cx="75" cy="75" r="64" stroke="#ff9a2e" stroke-width="10" fill="none" stroke-linecap="round" stroke-dasharray="402.1" stroke-dashoffset="0" transform="rotate(-90 75 75)"/></svg>
   <div class="num" id="{sid}-c3">3</div><div class="num" id="{sid}-c2">2</div><div class="num" id="{sid}-c1">1</div></div></div>
  <div class="ban" id="{sid}-ban"><div class="bt">{L["banner"]}</div>{notes}</div>
 </div>
 <div class="card" id="{sid}-card">{qhtml}</div>
 <div class="opts">{opts}</div>
</div>'''
    js = parallax_js(sid, dur)
    if L["bg"] == "bendera":
        js += f'tl.fromTo("#{sid}-far",{{x:0}},{{x:-30,duration:{dur:.2f},ease:"none"}},0);\n'
        js += f'tl.fromTo("#bd-flag",{{skewY:0,svgOrigin:"98 500"}},{{skewY:-1.6,duration:.9,yoyo:true,repeat:{int(dur/.9)},ease:"sine.inOut"}},0);\n'
        js += f'tl.fromTo("#{sid}-cam .glowstripe",{{opacity:0}},{{opacity:1,duration:.3,yoyo:true,repeat:5}},{loc(60.0)});\n'
        js += f'tl.to("#{sid}-cam .glowstripe",{{opacity:1,duration:.3}},{loc(L["ans"])});\n'
    if L["bg"] == "istana":
        js += f'tl.fromTo("#{sid}-cam .mnote",{{y:0,opacity:.85}},{{y:-60,opacity:1,duration:{dur/2:.2f},yoyo:true,repeat:1,ease:"sine.inOut",stagger:.3}},0);\n'
    # entrance / exit
    js += f'tl.fromTo("#{sid}-cam",{{opacity:0,scale:1.06}},{{opacity:1,scale:1,duration:.34,ease:"power2.out"}},0);\n'
    js += f'tl.to("#{sid}-cam",{{opacity:0,duration:.18}},{dur - 0.19:.3f});\n'
    # title
    tin = loc(L["lvl"] - 0.08)
    tout = max(loc(L["lvl"] + 0.75), loc(L["qs"] - 0.25))
    js += f'tl.fromTo("#{sid}-ttl",{{opacity:0,scale:.72}},{{opacity:1,scale:1,duration:.34,ease:"back.out(2)"}},{tin});\n'
    js += f'tl.to("#{sid}-ul",{{strokeDashoffset:0,duration:.35,ease:"power2.out"}},{tin + .15:.3f});\n'
    js += f'tl.to("#{sid}-ttl",{{opacity:0,y:-80,scale:.9,duration:.3,ease:"power2.in"}},{tout});\n'
    # card + options
    cin = loc(L["qs"] - 0.22)
    js += f'tl.fromTo("#{sid}-card",{{opacity:0,y:70}},{{opacity:1,y:0,duration:.38,ease:"power3.out"}},{cin});\n'
    for i in range(4):
        js += f'tl.fromTo("#{sid}-o{i}",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:.3,ease:"power3.out"}},{cin + .18 + i*.08:.3f});\n'
    js += f'tl.set("#{sid}-ring,#{sid}-ban,#{sid}-c3,#{sid}-c2,#{sid}-c1",{{opacity:0}},0);\n'
    js += "".join(f'tl.set("#{sid}-n{i}",{{opacity:0}},0);' for i in range(len(L["notes"]))) + "\n"
    # spoken-word highlight
    for i, t in enumerate(qt):
        a = loc(t)
        b = loc(qt[i + 1]) if i + 1 < len(qt) else loc(t1 + .1)
        js += (f'tl.to("#{sid}-w{i}",{{color:"#ffb85c",boxShadow:"inset 0 -6px 0 #ff9a2e",duration:.06}},{a});'
               f'tl.to("#{sid}-w{i}",{{color:"#ffffff",boxShadow:"inset 0 0px 0 rgba(255,154,46,0)",duration:.12}},{b});\n')
    # countdown
    c = [loc(x) for x in L["cnt"]]; ans = loc(L["ans"])
    js += f'tl.fromTo("#{sid}-ring",{{opacity:0,scale:.4}},{{opacity:1,scale:1,duration:.25,ease:"back.out(2.4)"}},{c[0] - .12:.3f});\n'
    js += f'tl.fromTo("#{sid}-arc",{{strokeDashoffset:0}},{{strokeDashoffset:402.1,duration:{ans - c[0]:.3f},ease:"none"}},{c[0]});\n'
    for k, (cid, t) in enumerate(zip(("c3", "c2", "c1"), c)):
        js += f'tl.fromTo("#{sid}-{cid}",{{opacity:0,scale:1.7}},{{opacity:1,scale:1,duration:.2,ease:"back.out(2)"}},{t - .03:.3f});\n'
        end = c[k + 1] - .04 if k < 2 else ans - .06
        js += f'tl.to("#{sid}-{cid}",{{opacity:0,duration:.06}},{end:.3f});\n'
        js += f'tl.fromTo("#{sid}-ri",{{scale:1.12}},{{scale:1,duration:.22,ease:"power2.out"}},{t - .03:.3f});\n'
    js += f'tl.fromTo("#{sid}-card",{{x:-5}},{{x:5,duration:.05,yoyo:true,repeat:{int((ans - c[0]) / .05) // 2 * 2 - 1},ease:"none"}},{c[0]});\n'
    js += f'tl.set("#{sid}-card",{{x:0}},{ans});\n'
    # reveal
    js += f'tl.to("#{sid}-ring",{{opacity:0,scale:.5,duration:.15}},{ans - .06:.3f});\n'
    for i in range(4):
        if i == L["ok"]:
            js += (f'tl.to("#{sid}-o{i}",{{backgroundColor:"{GREEN}",borderColor:"#7fe0a8",duration:.18}},{ans});'
                   f'tl.fromTo("#{sid}-o{i}",{{scale:1}},{{scale:1.05,duration:.14,yoyo:true,repeat:1,ease:"power2.out"}},{ans});'
                   f'tl.fromTo("#{sid}-ck",{{opacity:0,scale:.3}},{{opacity:1,scale:1,duration:.3,ease:"back.out(3)"}},{ans + .08:.3f});\n')
        else:
            js += f'tl.to("#{sid}-o{i}",{{opacity:.32,duration:.25}},{ans});\n'
    js += f'tl.fromTo("#{sid}-ban",{{opacity:0,scale:1.5}},{{opacity:1,scale:1,duration:.34,ease:"back.out(2.2)"}},{ans});\n'
    for i, (t, _) in enumerate(L["notes"]):
        js += f'tl.fromTo("#{sid}-n{i}",{{opacity:0,y:16}},{{opacity:1,y:0,duration:.25,ease:"power2.out"}},{loc(t) - .05:.3f});\n'
    return sid, html, js, dur


def path_scene(sid, front, extra_html="", extra_js="", walk=True, push=1.12):
    st = ST[sid]; dur = dict((s, d) for s, _, d in SCENES)[sid]
    boy = person_back(540, 1720, 1.0)
    html = f'''<div class="bgw" id="{sid}-bgw">{bg_block(sid, bg_path(front))}</div>
<svg class="bgsvg" viewBox="0 0 1080 1920" width="1080" height="1920" style="position:absolute;left:0;top:0"><g id="{sid}-boy">{boy}</g></svg>
<div class="mark">animoro studio</div>
{extra_html}'''
    js = parallax_js(sid, dur, push)
    if walk:
        js += f'tl.fromTo("#{sid}-boy",{{y:0}},{{y:-10,duration:.24,yoyo:true,repeat:{int(dur/.24) | 1},ease:"sine.inOut"}},0);\n'
        js += f'tl.fromTo("#{sid}-boy",{{scale:1,svgOrigin:"540 1720"}},{{scale:.9,duration:{dur:.2f},ease:"none"}},0);\n'
    if sid != "hook":
        js += f'tl.fromTo("#{sid}-cam",{{opacity:0}},{{opacity:1,duration:.3}},0);\n'
    if sid != "outro":
        js += f'tl.to("#{sid}-cam",{{opacity:0,duration:.18}},{dur - .19:.3f});\n'
    return sid, html, js + extra_js, dur


def scene_file(sid, html, js, dur):
    return f"""<template>
<style>{BASE_CSS}</style>
<div id="root" data-composition-id="{sid}" data-width="1080" data-height="1920" data-start="0" data-duration="{dur:.2f}">
<div class="cam" id="{sid}-cam" data-layout-allow-overlap data-layout-allow-overflow>
{html}
</div>
</div>
<script>
(function(){{
const tl = gsap.timeline({{ paused: true }});
{js}
window.__timelines["{sid}"] = tl;
}})();
</script>
</template>
"""


BUILT = [path_scene("hook", 1)]
for L in LEVELS:
    BUILT.append(level_scene(L))
    if L["n"] == 4:
        BUILT.append(path_scene("rehat", 4, hud(4, 4)))
o_st = ST["outro"]
bubble = '''<div id="outro-bub" style="position:absolute;left:650px;top:700px;width:240px;height:150px;border-radius:34px;background:#fff;color:#1a1208;
font:900 84px/150px 'Inter';text-align:center;box-shadow:0 18px 50px rgba(0,0,0,.4)">?/7<div style="position:absolute;left:30px;bottom:-26px;width:0;height:0;border-left:22px solid transparent;border-right:22px solid transparent;border-top:34px solid #fff"></div></div>'''
BUILT.append(path_scene("outro", 7, hud(7, 7) + bubble,
                        f'tl.fromTo("#outro-bub",{{opacity:0,scale:.3,rotation:-12}},{{opacity:1,scale:1,rotation:0,duration:.45,ease:"back.out(2.6)"}},{84.40 - o_st:.2f});\n'
                        f'tl.fromTo("#outro-bub",{{y:0}},{{y:-14,duration:.7,yoyo:true,repeat:9,ease:"sine.inOut"}},{84.9 - o_st:.2f});\n',
                        walk=False, push=1.08))

# ------------------------------------------------------------------ CAPTIONS (hook, break, outro): phrase groups, word-by-word
CAPS = [  # (text, start of each word) from the transcript
    [("Ramai", 0.0), ("orang", .42), ("Malaysia", .56)],
    [("tersangkut", .86), ("kat", 1.54), ("soalan", 1.68), ("4", 1.96)],
    [("dan", 2.34), ("hampir", 2.78), ("takde", 3.12), ("siapa", 3.48)],
    [("dapat", 3.88), ("soalan", 4.08), ("7", 4.42)],
    [("Jom", 5.28), ("uji,", 5.46)],
    [("berapa", 6.06), ("kenal", 6.26), ("kau", 6.66)],
    [("dengan", 6.82), ("negara", 7.04), ("sendiri?", 7.32)],
    [("Masih", 43.04), ("betul", 43.3), ("semua?", 43.5)],
    [("Tiga", 44.06), ("soalan", 44.3), ("terakhir", 44.56), ("ni,", 45.0)],
    [("hampir", 45.48), ("takde", 45.84), ("siapa", 46.18), ("dapat.", 46.4)],
    [("Tulis", 84.14), ("markah", 84.4), ("kau", 84.76)],
    [("dengan", 84.96), ("jujur", 85.16), ("kat", 85.68), ("komen", 85.84)],
    [("dan", 86.1), ("hantar", 86.74), ("video", 87.24), ("ni", 87.46)],
    [("kat", 87.66), ("kawan", 87.78), ("yang", 88.14), ("rasa", 88.42)],
    [("dia", 88.72), ("boleh", 89.04), ("kalahkan", 89.26), ("kau.", 89.68)],
]
KEY = {"4", "7", "negara", "sendiri?", "terakhir", "markah", "komen", "kawan", "kalahkan"}
ENDS = {6: 7.75, 9: 46.85, 14: 91.9}
cap_html, cap_js = [], []
for gi, g in enumerate(CAPS):
    g0 = max(0.02, g[0][1] - 0.06)
    g1 = ENDS.get(gi, CAPS[gi + 1][0][1] - 0.06 if gi + 1 < len(CAPS) else TOTAL - .05)
    spans = " ".join(f'<span class="w{" k" if w in KEY else ""}" id="cap-{gi}-{wi}">{w}</span>' for wi, (w, _) in enumerate(g))
    cap_html.append(f'<div class="grp" id="cap-{gi}" data-layout-allow-overlap>{spans}</div>')
    js = [f'tl.fromTo("#cap-{gi}",{{opacity:0,scale:.9}},{{opacity:1,scale:1,duration:.14,ease:"back.out(2)"}},{g0:.3f});']
    for wi, (w, t) in enumerate(g):
        js.append(f'tl.fromTo("#cap-{gi}-{wi}",{{opacity:.35}},{{opacity:1,duration:.08}},{max(g0, t - .03):.3f});')
        if w in KEY:
            js.append(f'tl.fromTo("#cap-{gi}-{wi}",{{scale:1.3}},{{scale:1,duration:.22,ease:"back.out(3)"}},{max(g0, t - .03):.3f});')
    js.append(f'tl.to("#cap-{gi}",{{opacity:0,duration:.1}},{g1 - .1:.3f});')
    cap_js.append("".join(js))
CAP = f"""<template>
<style>
#root {{ position:absolute; inset:0; }}
#root .grp {{ position:absolute; left:70px; right:70px; top:1080px; text-align:center; font:900 82px/1.1 "Inter"; color:#fff; letter-spacing:-1px;
  text-shadow:0 6px 0 rgba(0,0,0,.45),0 0 24px rgba(0,0,0,.9),0 0 60px rgba(0,0,0,.7); }}
#root .w {{ display:inline-block; }}
#root .w.k {{ color:#ffb85c; text-decoration:underline; text-decoration-color:#ff9a2e; text-decoration-thickness:8px; text-underline-offset:10px; }}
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
html, body {{ width:1080px; height:1920px; overflow:hidden; background:#0b0c10; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; font-family:"Inter",sans-serif; background:#0b0c10; }}
#captions {{ z-index:15; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920" data-fps="30">
{hosts}
  <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}" data-track-index="3" data-track-kind="captions" data-width="1080" data-height="1920"></div>
  <audio id="vo" class="clip" src="assets/voiceover.mp3" data-start="0" data-duration="{VO_LEN}" data-track-index="4" data-volume="1"></audio>
  <audio id="music" class="clip" src="assets/music.wav" data-start="0" data-duration="{TOTAL}" data-track-index="5" data-volume="0.32"></audio>
  <audio id="sfx" class="clip" src="assets/sfx.wav" data-start="0" data-duration="{TOTAL}" data-track-index="6" data-volume="0.55"></audio>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""

os.makedirs(os.path.join(ROOT, "compositions"), exist_ok=True)
for sid, html, js, dur in BUILT:
    open(os.path.join(ROOT, "compositions", f"{sid}.html"), "w").write(scene_file(sid, html, js, dur))
open(os.path.join(ROOT, "compositions", "captions.html"), "w").write(CAP)
open(os.path.join(ROOT, "index.html"), "w").write(INDEX)
json.dump(dict(scenes=SCENES, levels=[{k: L[k] for k in ("n", "lvl", "qs", "cnt", "ans", "notes")} for L in LEVELS]),
          open(os.path.join(ROOT, "tools", "timing.json"), "w"), indent=1)
print("\n".join(f"{s:7s} {a:6.2f} {d:6.2f}" for s, a, d in SCENES))

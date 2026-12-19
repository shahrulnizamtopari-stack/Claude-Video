#!/usr/bin/env python3
"""Build index.html + compositions/*.html for kuiz-quran-video ("Kau Kenal Al-Quran?", kuiz 7 level, animoro studio).

Look: flat 2D illustrated backgrounds that change per level, a little boy in baju Melayu walking a path of
seven numbered arches, dark glass question card, A-D option pills, orange 3-2-1 ring, green correct answer.
All times come from the voiceover transcript (assets/transcript.json, absolute seconds).
"""
import json, os, math

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))  # [start, end, word]
VO_LEN = 92.66
TOTAL = 94.5
OR, OR2, GREEN = "#ff9a2e", "#ffb85c", "#2fb36b"


def words_between(t0, t1):
    return [w for w in W if t0 - 0.01 <= w[0] < t1 - 0.01]


# ------------------------------------------------------------------ level data (times from the transcript)
LEVELS = [
    dict(n=1, lvl=7.00, qs=8.04, qe=9.6, cnt=(9.80, 11.13, 12.47), ans=13.80, bg="rehal",
         q="Ada berapa surah dalam Al-Quran?",
         opts=["99 surah", "114 surah", "120 surah", "144 surah"], ok=1, banner="114 SURAH", notes=[]),
    dict(n=2, lvl=15.36, qs=16.30, qe=18.4, cnt=(18.62, 19.95, 21.29), ans=22.62, bg="lampu",
         q="Surah mana paling panjang dalam Al-Quran?",
         opts=["Yasin", "Ali 'Imran", "Al-Baqarah", "An-Nisa'"], ok=2,
         banner="Al-Baqarah", notes=[(24.08, "286 ayat")]),
    dict(n=3, lvl=25.44, qs=26.18, qe=29.0, cnt=(29.22, 30.55, 31.89), ans=33.22, bg="mushaf",
         q="Surah mana satu-satunya yang tak bermula dengan Bismillah?",
         opts=["Al-Fatihah", "Al-Ikhlas", "At-Taubah", "Yasin"], ok=2, banner="At-Taubah", notes=[]),
    dict(n=4, lvl=34.20, qs=34.80, qe=38.0, cnt=(38.18, 39.51, 40.85), ans=42.18, bg="gurun",
         q="Nabi mana paling banyak disebut namanya dalam Al-Quran?",
         opts=["Nabi Muhammad", "Nabi Ibrahim", "Nabi Musa", "Nabi Isa"], ok=2,
         banner="Nabi Musa", notes=[(43.14, "Lebih 130 kali"), (44.88, "Nama “Muhammad” disebut 4 kali")]),
    dict(n=5, lvl=51.60, qs=52.52, qe=54.5, cnt=(54.64, 55.97, 57.31), ans=58.64, bg="sejadah",
         q="Surah mana paling pendek dalam Al-Quran?",
         opts=["Al-Ikhlas", "An-Nas", "Al-Kauthar", "Al-Falaq"], ok=2,
         banner="Al-Kauthar", notes=[(59.66, "Cuma 3 ayat"), (60.74, "Bukan Al-Ikhlas (4 ayat)")]),
    dict(n=6, lvl=62.04, qs=63.04, qe=65.0, cnt=(65.18, 66.51, 67.85), ans=69.18, bg="qalam",
         q="Ayat mana paling panjang dalam Al-Quran?",
         opts=["Ayat Kursi", "Al-Baqarah ayat 282", "Ali 'Imran ayat 190", "An-Nur ayat 35"], ok=1,
         banner="Al-Baqarah : 282", notes=[(72.20, "Ayat tentang hutang"), (73.68, "Bukan Ayat Kursi")]),
    dict(n=7, lvl=74.92, qs=75.88, qe=77.6, cnt=(77.84, 79.17, 80.51), ans=81.84, bg="istana_saba",
         q="Surah mana ada Bismillah dua kali?",
         opts=["Al-Fatihah", "At-Taubah", "An-Naml", "Al-Baqarah"], ok=2,
         banner="An-Naml", notes=[(82.64, "Awal surah + ayat 30"), (85.66, "Dalam surat Nabi Sulaiman")]),
]
REHAT_ST, OUTRO_ST = 47.06, 86.72

SCENES = [("hook", 0.0)]
for L in LEVELS:
    SCENES.append((f"l{L['n']}", round(L["lvl"] - 0.24, 2)))
    if L["n"] == 4:
        SCENES.append(("rehat", REHAT_ST))
SCENES.append(("outro", OUTRO_ST))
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


def bg_kulit():
    defs = lin("kl-bg", [(0, "#ffd9c2"), (1, "#f4a98a")])
    far = '<rect width="1080" height="1920" fill="url(#kl-bg)"/>' + ''.join(
        f'<circle cx="{(i*173)%1080}" cy="{(i*251)%1100}" r="{30 + (i*13)%50}" fill="#fff" opacity=".18"/>' for i in range(14))
    # human silhouette (front)
    mid = ('<g transform="translate(300,180)" fill="#e58a6a" opacity=".55"><circle cx="0" cy="80" r="70"/>'
           '<path d="M-90,170 Q0,140 90,170 L110,470 L60,480 L50,800 L10,800 L0,520 L-10,800 L-50,800 L-60,480 L-110,470 Z"/>'
           '<path d="M-90,180 L-170,430 L-140,445 L-70,260 Z"/><path d="M90,180 L170,430 L140,445 L70,260 Z"/></g>')
    # magnified skin layers in a circle
    near = '<g transform="translate(680,640) scale(.82) translate(-720,-520)"><defs><clipPath id="kl-c"><circle cx="720" cy="520" r="290"/></clipPath></defs>'
    near += '<circle cx="720" cy="520" r="300" fill="#fff" opacity=".9"/><g clip-path="url(#kl-c)">'
    near += '<rect x="420" y="220" width="600" height="160" fill="#f6c2a6"/><rect x="420" y="372" width="600" height="18" fill="#e9a183"/>'
    near += '<rect x="420" y="390" width="600" height="190" fill="#f08f8f"/><rect x="420" y="580" width="600" height="260" fill="#ffe08a"/>'
    near += ''.join(f'<circle cx="{450 + (i*67)%560}" cy="{620 + (i*41)%200}" r="{26 + i%3*6}" fill="#ffd25e" stroke="#f0b63c" stroke-width="3"/>' for i in range(16))
    for i in range(5):
        x = 480 + i * 120
        near += f'<path d="M{x},230 Q{x+10},170 {x-10},120" stroke="#5a3a2a" stroke-width="6" fill="none"/><ellipse cx="{x+4}" cy="440" rx="14" ry="40" fill="#c96a6a"/><line x1="{x+4}" y1="400" x2="{x}" y2="230" stroke="#5a3a2a" stroke-width="5"/>'
    near += ''.join(f'<path d="M420,{430 + k*40} q60,-20 120,0 t120,0 t120,0 t120,0 t120,0" stroke="#d65a6a" stroke-width="5" fill="none" opacity=".7"/>' for k in range(3))
    near += '</g><circle cx="720" cy="520" r="296" fill="none" stroke="#fff" stroke-width="12"/><line x1="500" y1="740" x2="400" y2="860" stroke="#fff" stroke-width="22" stroke-linecap="round"/></g>'
    neu = '<g transform="translate(680,640) scale(.82) translate(-720,-520)">' + qlens(720, 520, 290) + '</g>'
    return defs, far, mid, '', neu, near


def bg_telinga():
    defs = lin("tl-bg", [(0, "#2a2f6b"), (1, "#6a5acd")])
    far = '<rect width="1080" height="1920" fill="url(#tl-bg)"/>' + ''.join(
        f'<circle cx="540" cy="520" r="{140 + k*90}" fill="none" stroke="#fff" stroke-width="3" opacity="{.18 - k*.025:.2f}"/>' for k in range(6))
    mid = ('<g transform="translate(330,520)"><path d="M60,-300 C-120,-300 -180,-120 -140,10 C-110,110 -40,140 -40,230 C-40,330 60,360 110,300 '
           'C150,250 90,200 120,140 C160,60 230,-20 230,-120 C230,-230 160,-300 60,-300 Z" fill="#f2b89a"/>'
           '<path d="M60,-220 C-60,-220 -90,-110 -60,-30 C-30,40 40,40 40,110" stroke="#d98d70" stroke-width="26" fill="none" stroke-linecap="round"/>'
           '<circle cx="80" cy="0" r="34" fill="#7a3f33"/></g>')
    mid += '<path d="M410,520 Q520,500 600,520" stroke="#e8c9a8" stroke-width="40" fill="none" stroke-linecap="round"/>'
    near = '<circle cx="770" cy="520" r="200" fill="#fff8ec" stroke="#ffcc4d" stroke-width="10"/>'
    near += '<line x1="900" y1="680" x2="990" y2="790" stroke="#ffcc4d" stroke-width="24" stroke-linecap="round"/>'
    near += ('<g transform="translate(770,520)" fill="#e8b04a" stroke="#a8721e" stroke-width="4">'
             '<path d="M-120,-30 Q-90,-80 -50,-40 L-40,40 Q-70,60 -90,30 Z"/>'
             '<path d="M-40,-20 Q0,-70 30,-20 L20,40 Q-10,60 -30,30 Z"/>'
             '<path d="M40,-40 L120,-50 L120,40 L40,30 Z" fill="none" stroke-width="14"/><rect x="110" y="-60" width="20" height="110" rx="8"/></g>')
    neu = ('<g transform="translate(300,180)" fill="#8f86e0" opacity=".45"><circle cx="0" cy="80" r="70"/>'
           '<path d="M-90,170 Q0,140 90,170 L110,470 L60,480 L50,800 L10,800 L0,520 L-10,800 L-50,800 L-60,480 L-110,470 Z"/></g>') + qlens(720, 520, 250)
    return defs, far, '', '', neu, mid + near


def bg_air():
    defs = lin("ar-bg", [(0, "#cfeffa"), (1, "#7cc6e0")]) + lin("ar-w", [(0, "#5fb3d6"), (1, "#1f6f9a")])
    far = '<rect width="1080" height="1920" fill="url(#ar-bg)"/>'
    far += ''.join(f'<rect x="{x}" y="{y}" width="132" height="132" fill="none" stroke="#fff" stroke-width="4" opacity=".6"/>' for x in range(-20, 1080, 135) for y in range(-20, 760, 135))
    mid = '<rect y="700" width="1080" height="1220" fill="url(#ar-w)"/><path d="M0,700 q90,-26 180,0 t180,0 t180,0 t180,0 t180,0 t180,0 V740 H0 Z" fill="#8fd3ec"/>'
    # hand rising out of the water, fingertips wrinkled
    hand = '<g transform="translate(540,760)" fill="#f2b89a" stroke="#d48b6c" stroke-width="4">'
    hand += '<rect x="-150" y="-140" width="300" height="300" rx="70"/>'
    for i, (x, h) in enumerate(((-140, 300), (-68, 380), (4, 400), (76, 360))):
        hand += f'<rect x="{x}" y="{-140 - h}" width="64" height="{h + 40}" rx="32"/>'
        for k in range(5):
            yy = -140 - h + 30 + k * 18
            hand += f'<path d="M{x + 12},{yy} q10,-8 20,0 t20,0" fill="none" stroke="#c4785a" stroke-width="4"/>'
    hand += '<rect x="150" y="-70" width="150" height="62" rx="31" transform="rotate(-30 150 -40)"/></g>'
    mid += hand
    near = ''.join(f'<circle cx="{(i*97)%1080}" cy="{820 + (i*61)%300}" r="{8 + i%4*6}" fill="none" stroke="#fff" stroke-width="4" opacity=".7"/>' for i in range(18))
    near += '<path d="M0,760 q90,-20 180,0 t180,0 t180,0 t180,0 t180,0 t180,0 V1920 H0 Z" fill="#3b8fbf" opacity=".55"/>'
    return defs, far, mid, near


def bg_jantung():
    defs = rad("jt-bg", [(0, "#ff8a8a", 1), (1, "#7a1426", 1)], .5, .3, .8)
    far = '<rect width="1080" height="1920" fill="url(#jt-bg)"/>'
    mid = ('<g transform="translate(540,580) scale(.82)"><g id="jt-heart"><path d="M0,200 C-260,40 -300,-160 -160,-230 C-70,-270 -10,-210 0,-160 C10,-210 70,-270 160,-230 '
           'C300,-160 260,40 0,200 Z" fill="#e0323f"/><path d="M-160,-200 C-230,-160 -240,-60 -190,10" stroke="#ff8f96" stroke-width="22" fill="none" stroke-linecap="round" opacity=".8"/>'
           '<rect x="-40" y="-330" width="40" height="120" rx="18" fill="#b8202d"/><rect x="20" y="-310" width="34" height="100" rx="16" fill="#3a6fd8"/></g></g>')
    ecg = "M0,860 L300,860 L340,800 L380,940 L420,700 L470,1000 L510,860 L1080,860"
    near = f'<path d="{ecg}" stroke="#fff" stroke-width="10" fill="none" stroke-linejoin="round" opacity=".9"/>'
    near += '<text x="800" y="440" text-anchor="middle" font-family="Inter" font-weight="900" font-size="80" fill="#fff" opacity=".9" transform="rotate(-10 800 440)">HACHUM!</text>'
    near += ''.join(f'<circle cx="{700 + (i*53)%300}" cy="{480 + (i*37)%120}" r="{6 + i%3*4}" fill="#fff" opacity=".6"/>' for i in range(10))
    return defs, far, mid, near


def bg_sendi():
    defs = lin("sd-bg", [(0, "#3a1f5c"), (1, "#8a4fbf")])
    far = '<rect width="1080" height="1920" fill="url(#sd-bg)"/>' + stars(30, 4, 900, .35)
    # knuckle joint cross-section: two bone ends, capsule with fluid and gas bubbles
    mid = '<g transform="translate(540,560)">'
    mid += '<path d="M-520,-90 L-120,-90 Q-40,-90 -40,0 Q-40,90 -120,90 L-520,90 Z" fill="#f4ead8" stroke="#c9b79a" stroke-width="6"/>'
    mid += '<path d="M520,-90 L140,-90 Q60,-90 60,0 Q60,90 140,90 L520,90 Z" fill="#f4ead8" stroke="#c9b79a" stroke-width="6"/>'
    mid += '</g>'
    rev = '<ellipse cx="540" cy="560" rx="330" ry="210" fill="#5ec8e0" opacity=".35" stroke="#bdf0ff" stroke-width="8"/>'
    rev += ''.join(f'<circle class="bubble" cx="{530 + (i*29)%60 - 30}" cy="{470 + (i*47)%180}" r="{10 + (i*7)%18}" fill="#fff" opacity=".85" stroke="#bdf0ff" stroke-width="3"/>' for i in range(9))
    near = '<text x="540" y="560" text-anchor="middle" font-family="Inter" font-weight="900" font-size="150" fill="#fff" opacity=".9">?</text>'
    near += '<text x="770" y="430" text-anchor="middle" font-family="Inter" font-weight="900" font-size="100" fill="#ffd25e" transform="rotate(-8 770 430)">KRAK!</text>'
    return defs, far, mid, near, '', rev


def bg_hati():
    defs = rad("ht-bg", [(0, "#1f5a5a", 1), (1, "#0a1f24", 1)], .5, .3, .8) + rad("ht-gl", [(0, "#ffb36b", .55), (1, "#ffb36b", 0)])
    far = '<rect width="1080" height="1920" fill="url(#ht-bg)"/><ellipse cx="540" cy="520" rx="520" ry="380" fill="url(#ht-gl)"/>'
    mid = ('<g transform="translate(540,520)"><path d="M-330,-60 C-320,-200 -80,-230 120,-200 C280,-180 340,-120 320,-60 C290,40 120,120 -40,180 '
           'C-180,230 -320,140 -330,-60 Z" fill="#9b3b2f"/><path d="M-330,-60 C-320,-200 -80,-230 120,-200 C60,-120 0,20 -40,180 C-180,230 -320,140 -330,-60 Z" fill="#b5493a"/>'
           '<path d="M-260,-120 C-200,-170 -80,-180 20,-170" stroke="#e07a5f" stroke-width="18" fill="none" stroke-linecap="round" opacity=".7"/></g>')
    near = ''.join(f'<path d="M{540 + 430*__import__("math").cos(a/6*6.283):.0f},{520 + 330*__import__("math").sin(a/6*6.283):.0f} l30,-14 l-6,34 Z" fill="#7fe0a8" opacity=".9"/>' for a in range(6))
    near += '<circle cx="540" cy="520" r="420" fill="none" stroke="#7fe0a8" stroke-width="6" stroke-dasharray="30 24" opacity=".7"/>'
    near += '<text x="540" y="1000" text-anchor="middle" font-family="Inter" font-weight="900" font-size="60" fill="#7fe0a8" letter-spacing="6">25% &#8594; 100%</text>'
    neu = '<text x="540" y="600" text-anchor="middle" font-family="Inter" font-weight="900" font-size="260" fill="#7fe0a8" opacity=".9">?</text>'
    return defs, far, '', near, neu, mid


def bg_mata():
    defs = lin("mt-bg", [(0, "#0f1d3a"), (1, "#2f4a7a")]) + rad("mt-ir", [(0, "#1d1a14", 1), (.35, "#3b2a1a", 1), (.75, "#7a5a2e", 1), (1, "#4a3418", 1)])
    far = '<rect width="1080" height="1920" fill="url(#mt-bg)"/>' + stars(60, 8, 1000, .6)
    mid = ('<g transform="translate(540,540)"><path d="M-400,0 Q0,-300 400,0 Q0,300 -400,0 Z" fill="#f7f4ee"/>'
           '<circle cx="0" cy="0" r="150" fill="url(#mt-ir)"/><circle cx="0" cy="0" r="62" fill="#0b0a08"/><circle cx="-50" cy="-56" r="30" fill="#fff" opacity=".9"/>'
           '<path d="M-400,0 Q0,-300 400,0" stroke="#2a1d16" stroke-width="16" fill="none"/>'
           + ''.join(f'<line x1="{-300 + i*75}" y1="{-150 + abs(i-4)*28}" x2="{-330 + i*82}" y2="{-230 + abs(i-4)*24}" stroke="#2a1d16" stroke-width="10" stroke-linecap="round"/>' for i in range(9))
           + '<clipPath id="mt-clip"><path d="M-400,0 Q0,-300 400,0 Q0,300 -400,0 Z"/></clipPath>'
           + '<g clip-path="url(#mt-clip)"><path id="mt-lid" d="M-410,-150 Q0,-330 410,-150 L410,-320 L-410,-320 Z" fill="#c98f62"/></g></g>')
    near = ''
    return defs, far, mid, near


def qlens(cx, cy, r):
    """Neutral 'magnifier with a question mark' shown while the question is open."""
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff" opacity=".92"/><circle cx="{cx}" cy="{cy}" r="{r-4}" fill="none" stroke="#fff" stroke-width="12"/>'
            f'<line x1="{cx - r*.72:.0f}" y1="{cy + r*.72:.0f}" x2="{cx - r*1.05:.0f}" y2="{cy + r*1.1:.0f}" stroke="#fff" stroke-width="22" stroke-linecap="round"/>'
            f'<text x="{cx}" y="{cy + r*.36:.0f}" text-anchor="middle" font-family="Inter" font-weight="900" font-size="{r*1.05:.0f}" fill="#ff9a2e">?</text>')


def arches_row(y, n, w, h, col, x0=0):
    """A row of pointed (Islamic) arches."""
    out = []
    for i in range(n):
        x = x0 + i * w
        out.append(f'<path d="M{x+w*.12:.0f},{y} L{x+w*.12:.0f},{y-h*.55:.0f} Q{x+w*.12:.0f},{y-h*.9:.0f} {x+w*.5:.0f},{y-h:.0f} '
                   f'Q{x+w*.88:.0f},{y-h*.9:.0f} {x+w*.88:.0f},{y-h*.55:.0f} L{x+w*.88:.0f},{y} Z" fill="{col}"/>')
    return "".join(out)


def star8(cx, cy, r, fill, op=1):
    pts = []
    for i in range(16):
        a = i * math.pi / 8
        rr = r if i % 2 == 0 else r * .72
        pts.append(f"{cx + rr*math.cos(a):.1f},{cy + rr*math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}" opacity="{op}"/>'


def girih(y0, y1, step, col, op):
    """Faint 8-point star lattice (geometric pattern, no script)."""
    return "".join(star8(x, y, step * .32, col, op) + f'<circle cx="{x + step/2:.0f}" cy="{y + step/2:.0f}" r="{step*.08:.0f}" fill="{col}" opacity="{op}"/>'
                   for x in range(0, 1081, step) for y in range(y0, y1, step))


def mushaf(cx, cy, w, open_=True, col="#1f6b4f", page="#f7efd9"):
    """Closed or open mushaf: gold frame and abstract lines only (no script)."""
    if not open_:
        h = w * 1.35
        return (f'<rect x="{cx - w/2}" y="{cy - h/2}" width="{w}" height="{h}" rx="10" fill="{col}"/>'
                f'<rect x="{cx - w/2 + 14}" y="{cy - h/2 + 14}" width="{w - 28}" height="{h - 28}" rx="6" fill="none" stroke="#e7c36a" stroke-width="5"/>'
                + star8(cx, cy, w * .2, "#e7c36a"))
    h = w * .7; out = f'<path d="M{cx},{cy - h/2 + 20} Q{cx - w*.25},{cy - h/2 - 10} {cx - w/2},{cy - h/2 + 6} L{cx - w/2},{cy + h/2} Q{cx - w*.25},{cy + h/2 - 20} {cx},{cy + h/2} Z" fill="{page}" stroke="#c9a45a" stroke-width="5"/>'
    out += f'<path d="M{cx},{cy - h/2 + 20} Q{cx + w*.25},{cy - h/2 - 10} {cx + w/2},{cy - h/2 + 6} L{cx + w/2},{cy + h/2} Q{cx + w*.25},{cy + h/2 - 20} {cx},{cy + h/2} Z" fill="{page}" stroke="#c9a45a" stroke-width="5"/>'
    for side in (-1, 1):
        for k in range(7):
            yy = cy - h/2 + 50 + k * (h - 90) / 7
            x1, x2 = cx + side * 30, cx + side * (w/2 - 30)
            out += f'<path d="M{min(x1,x2):.0f},{yy:.0f} q{abs(x2-x1)*.25:.0f},-8 {abs(x2-x1)*.5:.0f},0 t{abs(x2-x1)*.5:.0f},0" stroke="#8a6a3a" stroke-width="5" fill="none" opacity=".55"/>'
    return out


def bg_rehal():
    defs = lin("rh-bg", [(0, "#0e2a2a"), (1, "#1f4d45")]) + rad("rh-gl", [(0, "#ffd27a", .5), (1, "#ffd27a", 0)])
    far = '<rect width="1080" height="1920" fill="url(#rh-bg)"/>' + girih(0, 1200, 135, "#e7c36a", .07)
    far += arches_row(1100, 4, 270, 700, "#123832")
    mid = '<ellipse cx="540" cy="560" rx="520" ry="380" fill="url(#rh-gl)"/>'
    # rehal (X-shaped book stand) with an open mushaf
    mid += '<g transform="translate(540,600)"><path d="M-260,160 L200,-40 L230,0 L-230,200 Z" fill="#7a4a24"/><path d="M260,160 L-200,-40 L-230,0 L230,200 Z" fill="#8f5a2c"/></g>'
    mid += mushaf(540, 470, 520)
    near = ''.join(f'<circle cx="{(i*151)%1080}" cy="{150 + (i*97)%700}" r="{3 + i%3}" fill="#ffd27a" opacity=".5"/>' for i in range(24))
    return defs, far, mid, near


def bg_lampu():
    defs = lin("lp-bg", [(0, "#0b1530"), (1, "#24386b")]) + rad("lp-gl", [(0, "#ffcf6a", .85), (1, "#ffcf6a", 0)])
    far = '<rect width="1080" height="1920" fill="url(#lp-bg)"/>' + girih(0, 1300, 160, "#9fb4ff", .06)
    mid = arches_row(1200, 3, 360, 900, "#18264f")
    near = ''
    for i, (x, y, s) in enumerate(((220, 420, 1), (540, 330, 1.3), (860, 420, 1))):
        near += f'<line x1="{x}" y1="0" x2="{x}" y2="{y - 90*s:.0f}" stroke="#c9a45a" stroke-width="4"/>'
        near += f'<circle cx="{x}" cy="{y}" r="{170*s:.0f}" fill="url(#lp-gl)"/>'
        near += (f'<g transform="translate({x},{y}) scale({s})"><path d="M-30,-90 L30,-90 L50,-40 Q70,20 0,80 Q-70,20 -50,-40 Z" fill="#e7b04a"/>'
                 f'<path d="M-36,-40 L36,-40 Q46,15 0,60 Q-46,15 -36,-40 Z" fill="#fff1c4"/>' + star8(0, 10, 16, "#e7b04a") + '</g>')
    return defs, far, mid, near


def bg_mushaf():
    defs = lin("ms-bg", [(0, "#2a1a10"), (1, "#5a3a20")]) + rad("ms-gl", [(0, "#ffe2a0", .6), (1, "#ffe2a0", 0)])
    far = '<rect width="1080" height="1920" fill="url(#ms-bg)"/>' + girih(0, 1300, 150, "#e7c36a", .06)
    mid = '<ellipse cx="540" cy="560" rx="560" ry="400" fill="url(#ms-gl)"/>' + mushaf(540, 560, 760)
    near = '<rect x="120" y="840" width="840" height="40" rx="10" fill="#3a2414"/>'
    return defs, far, mid, near


def bg_gurun():
    """Desert night (neutral). Reveal: the sea split in two walls of water, a dry path between (no figures)."""
    defs = lin("gr-bg", [(0, "#0c1030"), (.6, "#3a2f6a"), (1, "#c98a5a")]) + lin("gr-sea", [(0, "#2f8fc0"), (1, "#0f3f6a")])
    far = '<rect width="1080" height="1920" fill="url(#gr-bg)"/>' + stars(90, 2, 800, .9)
    far += '<path d="M700,190 a90,90 0 1,0 60,170 a110,110 0 1,1 -60,-170 Z" fill="#f6eac2"/>'
    mid = ridge(900, 160, 1.7, "#7a4f36") + ridge(980, 120, 4.2, "#5c3a28")
    near = '<rect y="1000" width="1080" height="920" fill="#4a2e20"/>'
    neu = ''
    rev = ('<path d="M0,1000 L0,560 Q120,520 200,600 Q300,700 420,1000 Z" fill="url(#gr-sea)"/>'
           '<path d="M1080,1000 L1080,560 Q960,520 880,600 Q780,700 660,1000 Z" fill="url(#gr-sea)"/>'
           '<path d="M420,1000 L540,560 L660,1000 Z" fill="#c9a06a"/>'
           + ''.join(f'<path d="M{20 + k*30},{620 + k*60} q60,-30 120,0" stroke="#bfe6ff" stroke-width="6" fill="none" opacity=".7"/>' for k in range(6))
           + ''.join(f'<path d="M{1060 - k*30},{620 + k*60} q-60,-30 -120,0" stroke="#bfe6ff" stroke-width="6" fill="none" opacity=".7"/>' for k in range(6)))
    return defs, far, mid, near, neu, rev


def bg_sejadah():
    defs = lin("sj-bg", [(0, "#13263a"), (1, "#2c4a5a")])
    far = '<rect width="1080" height="1920" fill="url(#sj-bg)"/>' + girih(0, 1300, 140, "#e7c36a", .05)
    mid = '<g transform="translate(540,560) rotate(-8)">'
    mid += '<rect x="-260" y="-330" width="520" height="700" rx="16" fill="#8a1f2b"/><rect x="-230" y="-300" width="460" height="640" rx="10" fill="none" stroke="#e7c36a" stroke-width="8"/>'
    mid += '<path d="M-150,-120 L-150,-200 Q-150,-280 0,-300 Q150,-280 150,-200 L150,-120 Z" fill="#5a1520" stroke="#e7c36a" stroke-width="6"/>'
    mid += ''.join(f'<rect x="{-230 + i*46}" y="280" width="20" height="60" fill="#e7c36a" opacity=".7"/>' for i in range(11)) + '</g>'
    beads = ''.join(f'<circle cx="{860 + 120*math.cos(a/33*6.283):.0f}" cy="{980 + 70*math.sin(a/33*6.283):.0f}" r="13" fill="#6ad1b0"/>' for a in range(33))
    near = beads + '<circle cx="860" cy="1060" r="16" fill="#e7c36a"/>'
    return defs, far, mid, near


def bg_qalam():
    defs = lin("ql-bg", [(0, "#1d1a2e"), (1, "#3d3355")])
    far = '<rect width="1080" height="1920" fill="url(#ql-bg)"/>' + girih(0, 1300, 150, "#e7c36a", .05)
    # long unrolled scroll with abstract lines, reed pen and inkwell
    mid = '<g transform="translate(540,560) rotate(-6)"><rect x="-300" y="-380" width="600" height="760" fill="#f4e7c8"/>'
    mid += '<rect x="-330" y="-410" width="660" height="50" rx="25" fill="#c9a45a"/><rect x="-330" y="360" width="660" height="50" rx="25" fill="#c9a45a"/>'
    mid += ''.join(f'<path d="M-250,{-320 + k*40} q60,-10 120,0 t120,0 t120,0 t120,0" stroke="#5a4a3a" stroke-width="5" fill="none" opacity=".5"/>' for k in range(17)) + '</g>'
    near = '<g transform="translate(860,900) rotate(35)"><rect x="-10" y="-260" width="20" height="300" rx="8" fill="#b07a3a"/><path d="M-10,40 L0,80 L10,40 Z" fill="#2a1a10"/></g>'
    near += '<path d="M150,940 Q150,860 210,860 Q270,860 270,940 Z" fill="#1a1428"/><ellipse cx="210" cy="862" rx="40" ry="10" fill="#0a0810"/>'
    return defs, far, mid, near


def hoopoe(x, y, s=1.0):
    """Stylised hoopoe bird (hud-hud) carrying a rolled letter."""
    return (f'<g transform="translate({x},{y}) scale({s})">'
            '<ellipse cx="0" cy="0" rx="110" ry="60" fill="#d9925a"/><path d="M-60,-10 Q-170,-60 -230,10 Q-150,0 -70,30 Z" fill="#2a1d16"/>'
            + ''.join(f'<path d="M{-80 + k*26},-20 L{-60 + k*26},30" stroke="#fff" stroke-width="10"/>' for k in range(4))
            + '<circle cx="90" cy="-50" r="42" fill="#d9925a"/><circle cx="104" cy="-58" r="8" fill="#1a1208"/>'
            + '<path d="M128,-48 L220,-30 L128,-36 Z" fill="#2a1d16"/>'
            + ''.join(f'<path d="M{60 + k*14},-84 L{40 + k*18},-150" stroke="#e0a060" stroke-width="12" stroke-linecap="round"/><circle cx="{40 + k*18}" cy="-152" r="7" fill="#1a1208"/>' for k in range(5))
            + '<rect x="160" y="-20" width="90" height="30" rx="15" fill="#f4e7c8" stroke="#c9a45a" stroke-width="4" transform="rotate(20 160 -20)"/>'
            '</g>')


def bg_istana_saba():
    """Night sky with crescent (neutral). Reveal: a hoopoe flying in with a rolled letter."""
    defs = lin("sb-bg", [(0, "#081028"), (1, "#2a3a6a")])
    far = '<rect width="1080" height="1920" fill="url(#sb-bg)"/>' + stars(110, 6, 900, .9)
    far += '<path d="M260,220 a110,110 0 1,0 70,210 a135,135 0 1,1 -70,-210 Z" fill="#f6eac2"/>'
    mid = ridge(980, 140, 2.6, "#1a2244") + girih(1000, 1300, 120, "#e7c36a", .05)
    near = ''
    neu = '<text x="560" y="640" text-anchor="middle" font-family="Inter" font-weight="900" font-size="260" fill="#e7c36a" opacity=".9">?</text>'
    rev = hoopoe(600, 520, 1.3)
    return defs, far, mid, near, neu, rev


BGS = dict(rehal=bg_rehal, lampu=bg_lampu, mushaf=bg_mushaf, gurun=bg_gurun, sejadah=bg_sejadah, qalam=bg_qalam, istana_saba=bg_istana_saba)
BGS_BADAN = dict(kulit=bg_kulit, telinga=bg_telinga, air=bg_air, jantung=bg_jantung, sendi=bg_sendi, hati=bg_hati, mata=bg_mata)


def bg_block(sid, art):
    """art = (defs, far, mid, near) or (defs, far, mid, near, neutral, reveal): the reveal art (which would give the
    answer away) stays hidden until the answer; the neutral art shows while the question is open."""
    defs, far, mid, near = art[:4]
    if len(art) == 6:
        near += f'<g id="{sid}-neu">{art[4]}</g><g id="{sid}-rev" opacity="0">{art[5]}</g>'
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
#root .card .qw { padding:0 2px; border-radius:4px; white-space:nowrap; display:inline-block; }
#root .opts { margin-top:26px; display:flex; flex-direction:column; gap:16px; }
#root .opt { position:relative; display:flex; align-items:center; gap:22px; height:84px; padding:0 22px; border-radius:44px;
  background:rgba(14,15,22,.86); border:2px solid rgba(255,255,255,.16); font:700 38px "Inter"; }
#root .opt .lt { width:52px; height:52px; border-radius:50%; background:#ff9a2e; color:#1a1208; font:900 30px/52px "Inter"; text-align:center; flex:none; }
#root .opt .ck { position:absolute; right:22px; top:16px; width:52px; height:52px; border-radius:50%; background:#fff; color:#2fb36b; font:900 34px/52px "Inter"; text-align:center; opacity:0; }
#root .mark { position:absolute; right:52px; top:126px; padding:12px 14px 10px; border-radius:24px; background:rgba(10,10,16,.55); border:2px solid rgba(255,255,255,.12); }
#root .mark img { display:block; width:118px; height:auto; }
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
<div class="mark"><img src="assets/animoro-logo.png" alt="animoro studio"></div>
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
    if L["bg"] == "mata":  # blink: lid closes and opens a few times
        for k in range(int(dur / 1.6)):
            js += f'tl.fromTo("#mt-lid",{{scaleY:1,svgOrigin:"540 220"}},{{scaleY:4.3,duration:.09,yoyo:true,repeat:1,ease:"power1.in"}},{.6 + k*1.6:.2f});\n'
    if L["bg"] == "jantung":
        js += f'tl.fromTo("#jt-heart",{{scale:1,svgOrigin:"540 580"}},{{scale:1.06,duration:.35,yoyo:true,repeat:{int(dur/.35) | 1},ease:"sine.inOut"}},0);\n'
    if L["bg"] == "sendi":
        js += f'tl.fromTo("#{sid}-cam .bubble",{{y:0,scale:1,transformOrigin:"50% 50%"}},{{y:-30,scale:1.25,duration:.8,yoyo:true,repeat:{int(dur/.8) | 1},ease:"sine.inOut",stagger:.12}},0);\n'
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
    if len(BGS[L["bg"]]()) == 6:  # answer art appears only on the reveal
        js += f'tl.to("#{sid}-neu",{{opacity:0,scale:.8,svgOrigin:"540 560",duration:.2,ease:"power2.in"}},{ans - .05:.3f});\n'
        js += f'tl.fromTo("#{sid}-rev",{{opacity:0,scale:.7,svgOrigin:"540 560"}},{{opacity:1,scale:1,duration:.4,ease:"back.out(2)"}},{ans + .05:.3f});\n'
    for i, (t, _) in enumerate(L["notes"]):
        js += f'tl.fromTo("#{sid}-n{i}",{{opacity:0,y:16}},{{opacity:1,y:0,duration:.25,ease:"power2.out"}},{loc(t) - .05:.3f});\n'
    return sid, html, js, dur


def path_scene(sid, front, extra_html="", extra_js="", walk=True, push=1.12):
    st = ST[sid]; dur = dict((s, d) for s, _, d in SCENES)[sid]
    boy = person_back(540, 1720, 1.0)
    html = f'''<div class="bgw" id="{sid}-bgw">{bg_block(sid, bg_path(front))}</div>
<svg class="bgsvg" viewBox="0 0 1080 1920" width="1080" height="1920" style="position:absolute;left:0;top:0"><g id="{sid}-boy">{boy}</g></svg>
<div class="mark"><img src="assets/animoro-logo.png" alt="animoro studio"></div>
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
                        f'tl.fromTo("#outro-bub",{{opacity:0,scale:.3,rotation:-12}},{{opacity:1,scale:1,rotation:0,duration:.45,ease:"back.out(2.6)"}},{.45:.2f});\n'
                        f'tl.fromTo("#outro-bub",{{y:0}},{{y:-14,duration:.7,yoyo:true,repeat:9,ease:"sine.inOut"}},{.95:.2f});\n',
                        walk=False, push=1.08))

# ------------------------------------------------------------------ CAPTIONS (hook, break, outro): phrase groups, word-by-word
CAPS = [  # (text, start of each word) from the transcript
    [("Ramai", 0.0), ("orang", .38)],
    [("tersangkut", .5), ("kat", 1.02), ("soalan", 1.14), ("4", 1.38)],
    [("dan", 1.7), ("hampir", 2.12), ("takde", 2.44), ("siapa", 2.8)],
    [("dapat", 3.18), ("soalan", 3.36), ("7", 3.68)],
    [("Jom", 4.42), ("uji,", 4.64)],
    [("berapa", 5.28), ("kenal", 5.48), ("kau", 5.82)],
    [("dengan", 5.96), ("Al-Quran?", 6.14)],
    [("Masih", 47.28), ("betul", 47.46), ("semua?", 47.64)],
    [("Tiga", 48.2), ("soalan", 48.52), ("terakhir", 48.8), ("ni,", 49.34)],
    [("hampir", 49.54), ("takde", 50.24), ("siapa", 50.62), ("dapat.", 50.82)],
    [("Tulis", 86.94), ("markah", 87.24), ("kau", 87.64)],
    [("dengan", 87.8), ("jujur", 88.0), ("kat", 88.42), ("komen", 88.54)],
    [("dan", 88.78), ("hantar", 89.46), ("video", 89.94), ("ni", 90.18)],
    [("kat", 90.36), ("kawan", 90.52), ("yang", 90.86), ("rasa", 91.04)],
    [("dia", 91.42), ("boleh", 91.6), ("kalahkan", 91.78), ("kau.", 92.24)],
]
KEY = {"4", "7", "Al-Quran?", "terakhir", "markah", "komen", "kawan", "kalahkan"}
ENDS = {6: 6.85, 9: 51.35, 14: TOTAL - .1}  # last caption of hook / break / outro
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
json.dump(dict(total=TOTAL, rehat=REHAT_ST, outro=OUTRO_ST, hook_keys=[g[-1][1] for g in CAPS[:7] if g[-1][0] in KEY],
               send=CAPS[12][1][1], scenes=SCENES, levels=[{k: L[k] for k in ("n", "lvl", "qs", "cnt", "ans", "notes")} for L in LEVELS]),
          open(os.path.join(ROOT, "tools", "timing.json"), "w"), indent=1)
print("\n".join(f"{s:7s} {a:6.2f} {d:6.2f}" for s, a, d in SCENES))

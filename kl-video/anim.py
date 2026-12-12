"""anim.py - KL 87 pelombong as a function of time. Every shot, colour, label, card, prop is keyed on ws()."""
import math
import numpy as np
import render as R, geo
from render import Cam, GOLD, RED, CREAM, SOFTRED
from align import ws

KUALA, AMPANG, KLANG, MOUTH = geo.KUALA, geo.AMPANG, geo.KLANG, geo.MOUTH
AMBER = (236, 190, 90); REDA = (226, 92, 80); CREAMA = (240, 226, 196)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def smoother(u): u = clamp(u); return u * u * u * (u * (u * 6 - 15) + 10)
def ease_out(u): u = clamp(u); return 1 - (1 - u) ** 3
def back(u):
    u = clamp(u); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2
def ramp(t, t0, d=0.5): return smoother((t - t0) / d)
def popk(t, t0, d=0.4): return back((t - t0) / d) if t >= t0 else 0.0
def _win(t, a, b, fi=0.45, fo=0.35): return ramp(t, a, fi) * (1 - ramp(t, b - fo, fo))

_T = {}
def T(name):
    if not _T:
        _T.update(
            juta=ws("juta"), orang1=ws("orang"), tapi1=ws("Tapi"), lapan1=ws("lapan"), pelombong=ws("pelombong"),
            dan1=ws("Dan"), sebulan1=ws("sebulan"), enam=ws("enam"), mati=ws("mati"), mati_e=ws("mati", end=True),
            t1857=ws("Lapan", 2), raja1=ws("Raja"), abdullah1=ws("Abdullah"), hantar1=ws("hantar"), sungai1=ws("Sungai"),
            klang1=ws("Klang"), cari=ws("cari"), timah1=ws("timah"),
            mereka3=ws("Mereka", 3), mendarat=ws("mendarat"), kuala2=ws("kuala", 2), berlumpur=ws("berlumpur"),
            gombak=ws("Gombak"), bertemu=ws("bertemu"), klang2=ws("Klang", 2), lalu=ws("lalu"), ampang=ws("Ampang"),
            hutan2=ws("Hutan", 2), malaria=ws("malaria"), tapi2=ws("Tapi", 2), seratus=ws("seratus"), lagi=ws("lagi"),
            dua2=ws("Dua", 2), timah2=ws("timah", 2), keluar=ws("keluar"), peniaga=ws("Peniaga"), kedai=ws("kedai"),
            tumbuh=ws("tumbuh"), dikenali=ws("dikenali"), kl3=ws("Kuala", 3),
            kemudian2=ws("Kemudian", 2), perang=ws("perang"), t1872=ws("Lapan", 3), kl4=ws("Kuala", 4), ditawan=ws("ditawan"),
            dibakar=ws("dibakar"), yap=ws("Yap"), bina=ws("bina"),
            t1880=ws("Lapan", 4), jadi=ws("jadi"), selangor=ws("Selangor"), setahun=ws("Setahun"), terbakar=ws("terbakar"),
            banjir=ws("banjir"), british=ws("British"), paksa=ws("paksa"), batu=ws("batu"),
            l87=ws("Lapan", 6), masuk2=ws("masuk", 2), sebulan2=ws("Sebulan", 2), cuma=ws("cuma"), l18=ws("lapan", 7),
            tinggal=ws("tinggal"), dan4=ws("Dan", 4), lumpur4=ws("lumpur", 4), lahir=ws("lahir"), malaysia=ws("Malaysia"),
            malaysia_e=ws("Malaysia", end=True))
        _T["end"] = _T["malaysia_e"] + 1.6
    return _T[name]

# ------------------------------------------------------------------ cameras: (lon, lat, width km, tilt, heading)
HOOK_START = (101.75, 3.6, 2600, 12, -14)
def shots():
    return [
        dict(t=0.0, keys=[(0.0, HOOK_START), (T("orang1") - 0.3, (101.66, 3.12, 95, 29, -8)), (T("tapi1"), (101.67, 3.125, 70, 32, -5)),
                          (T("pelombong"), (101.763, 3.148, 4.8, 45, -6)), (T("dan1") - 0.1, (101.763, 3.149, 4.2, 46, -2))]),
        dict(t=T("dan1"), keys=[(T("dan1"), (101.763, 3.149, 4.0, 46, 0)), (T("mati"), (101.763, 3.149, 3.2, 49, 8))]),
        dict(t=T("t1857"), keys=[(T("t1857"), (101.47, 3.035, 30, 37, 52)), (T("raja1"), (101.48, 3.04, 24, 40, 58)),
                                 (T("cari"), (101.54, 3.05, 22, 42, 64)), (T("mereka3") - 0.1, (101.58, 3.07, 24, 41, 60))]),
        dict(t=T("mereka3"), keys=[(T("mereka3"), (101.6965, 3.1505, 4.4, 45, 6)), (T("bertemu"), (101.6965, 3.1510, 3.0, 48, 14)),
                                   (T("lalu") - 0.1, (101.6985, 3.1515, 3.2, 47, 8))]),
        dict(t=T("lalu"), keys=[(T("lalu"), (101.725, 3.153, 9.5, 42, -2)), (T("ampang") + 0.4, (101.740, 3.152, 8.0, 44, -8))]),
        dict(t=T("hutan2"), keys=[(T("hutan2"), (101.757, 3.151, 3.8, 46, -10)), (T("lagi"), (101.757, 3.150, 3.0, 49, -2))]),
        dict(t=T("dua2"), keys=[(T("dua2"), (101.760, 3.151, 3.6, 46, -8)), (T("keluar") + 0.3, (101.758, 3.152, 4.4, 45, -3))]),
        dict(t=T("peniaga"), keys=[(T("peniaga"), (101.6962, 3.1500, 3.0, 45, -6)), (T("kl3"), (101.6962, 3.1492, 2.2, 48, 2))]),
        dict(t=T("kemudian2"), keys=[(T("kemudian2"), (101.6962, 3.1500, 2.8, 46, 8)), (T("dibakar"), (101.6962, 3.1498, 2.1, 48, 12))]),
        dict(t=T("yap"), keys=[(T("yap"), (101.6962, 3.1497, 2.3, 46, -4)), (T("t1880") - 0.1, (101.6962, 3.1495, 2.0, 48, -8))]),
        dict(t=T("t1880"), keys=[(T("t1880"), (101.57, 3.095, 50, 35, 10)), (T("selangor") + 0.3, (101.58, 3.10, 42, 38, 4))]),
        dict(t=T("setahun"), keys=[(T("setahun"), (101.6962, 3.1497, 2.9, 46, 6)), (T("batu"), (101.6962, 3.1495, 2.3, 48, 0))]),
        dict(t=T("l87"), keys=[(T("l87"), (101.763, 3.149, 4.6, 46, 6)), (T("tinggal"), (101.763, 3.149, 3.4, 48, 0))]),
        dict(t=T("dan4"), keys=[(T("dan4"), (101.70, 3.16, 30, 32, 0)), (T("malaysia"), (101.80, 3.55, 520, 24, -6)),
                                (T("end"), (101.90, 3.70, 640, 22, -10))]),
    ]

SH = None
def _shots():
    global SH
    if SH is None:
        SH = shots()
        for i, s in enumerate(SH):
            s["end"] = SH[i + 1]["t"] if i + 1 < len(SH) else T("end")
    return SH

def _lerp_cam(a, b, u):
    lon = a[0] + (b[0] - a[0]) * u; lat = a[1] + (b[1] - a[1]) * u
    w = math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * u)
    return [lon, lat, w, a[3] + (b[3] - a[3]) * u, a[4] + (b[4] - a[4]) * u]

def _in_shot(s, t):
    K = s["keys"]
    if t <= K[0][0]:
        return list(K[0][1])
    for (ta, ca), (tb, cb) in zip(K[:-1], K[1:]):
        if t <= tb:
            u = (t - ta) / max(1e-3, tb - ta)
            # zoom keys: interpolate position in the zoom's own log-space so big dives stay centred
            return _lerp_cam(ca, cb, ease_out(u) if ta == 0.0 else smoother(u))
    (ta, ca), (tb, cb) = K[-2], K[-1]
    u = 1 + (t - tb) / max(1e-3, tb - ta) * 0.25
    return _lerp_cam(ca, cb, min(u, 1.4))

def cam_params(t):
    S = _shots()
    i = max((k for k, s in enumerate(S) if s["t"] <= t + 1e-6), default=0)
    for j in (i, i + 1):
        if j <= 0 or j >= len(S): continue
        prev, nxt = S[j - 1], S[j]
        pa, na = _in_shot(prev, t), _in_shot(nxt, t)
        dist = math.hypot((pa[0] - na[0]) * 111, (pa[1] - na[1]) * 111)
        span = max(pa[2], na[2])
        half = 0.3 + 0.3 * clamp(dist / span)
        u = (t - (nxt["t"] - half * 0.6)) / (half * 1.6)
        if 0.0 < u < 1.0:
            k = smoother(u)
            c = _lerp_cam(pa, na, k)
            need = dist * 1.25
            if need > span:
                c[2] *= math.exp(math.log(need / span) * math.sin(math.pi * k))
                c[3] -= 6 * math.sin(math.pi * k)
            return c
    return _in_shot(S[i], t)

def impacts():
    return [T(k) for k in ("juta", "pelombong", "mati", "t1857", "bertemu", "seratus", "timah2", "kl3", "dibakar", "jadi", "banjir",
                           "batu", "tinggal", "malaysia")]

def camera(t, W, H):
    lon, lat, w, tilt, hd = cam_params(t)
    for ti in impacts():
        d = t - ti
        if 0 <= d < 0.8:
            e = math.exp(-d * 7)
            w *= 1 - 0.08 * math.sin(min(d, 0.12) / 0.12 * math.pi / 2) * e
            hd += 1.2 * math.sin(d * 55) * e
            lat += w * 0.0011 * math.sin(d * 43) * e / 111 * 10
            tilt += 0.7 * math.sin(d * 37) * e
    return Cam(lon, lat, w, tilt, hd, W=W, H=H)

# ------------------------------------------------------------------ map state
def today(t):
    return (1 - ramp(t, T("tapi1"), 0.7)) if t < T("dan4") else ramp(t, T("dan4") + 0.2, 0.9)

def map_state(t):
    L = []; glow = None; rg = []; fire = None; flood = None
    td = today(t)
    if td > 0.01:
        L.append(("wpkl", GOLD, 0.32 * td)); glow = ("wpkl", (255, 200, 60), 1.0 * td + (0.8 * math.exp(-(t - T("malaysia")) * 3) if t > T("malaysia") else 0))
    # the river journey
    if T("raja1") - 0.3 <= t < T("hutan2"):
        k = ramp(t, T("sungai1") - 0.2, 0.5) * (1 - ramp(t, T("ampang") + 0.3, 0.6))
        rg.append(("riv_klang", k))
        if t >= T("gombak") - 0.2: rg.append(("riv_gombak", ramp(t, T("gombak") - 0.2, 0.4) * (1 - ramp(t, T("ampang") + 0.3, 0.6))))
    if T("peniaga") <= t < T("t1880"):
        rg += [("riv_klang", 0.35), ("riv_gombak", 0.35)]
    # 1872 fire, 1881 fire + flood
    if T("ditawan") - 0.1 <= t < T("yap") + 0.6:
        fire = (KUALA, 0.5 * ease_out((t - T("ditawan") + 0.1) / 1.0), 0.9 * (1 - ramp(t, T("yap") + 0.1, 0.5)))
    if T("terbakar") - 0.1 <= t < T("banjir") + 0.2:
        fire = (KUALA, 0.45 * ease_out((t - T("terbakar") + 0.1) / 0.8), 0.85 * (1 - ramp(t, T("banjir") - 0.2, 0.4)))
    if T("banjir") - 0.15 <= t < T("l87"):
        flood = (KUALA, 0.65 * ease_out((t - T("banjir") + 0.15) / 0.9), 0.85 * (1 - ramp(t, T("batu"), 0.8)))
    if T("t1880") - 0.2 <= t < T("setahun") + 0.3:
        a = ramp(t, T("jadi") - 0.2, 0.5) * (1 - ramp(t, T("setahun") - 0.2, 0.4))
        L.append(("selangor_old", GOLD, 0.2 * a)); glow = ("selangor_old", (255, 200, 60), 0.8 * a)
        rg.append(("riv_klang", 0.6))
    return dict(layers=L, waves=[], glow=glow, empire_ghost=0.0, river_glow=rg, today=td, fire=fire, flood=flood)

# ------------------------------------------------------------------ years
YEARS = None
def year_at(t):
    global YEARS
    if YEARS is None:
        YEARS = [(0.0, "Hari ini", 2026), (T("tapi1") + 0.3, "1857", 1857), (T("hutan2"), "1858", 1858), (T("dua2"), "1859", 1859),
                 (T("peniaga"), "1860-an", 1862), (T("t1872"), "1872", 1872), (T("yap"), "1873", 1873), (T("t1880"), "1880", 1880),
                 (T("setahun"), "1881", 1881), (T("l87"), "1857", 1857), (T("dan4") + 0.3, "Hari ini", 2026)]
    prev = cur = YEARS[0]
    for y in YEARS:
        if y[0] <= t: prev, cur = cur, y
    k = ramp(t, cur[0], 0.7)
    return cur[1], prev[1], ramp(t, cur[0], 0.35), prev[2] + (cur[2] - prev[2]) * k

def era(t):
    past = 1 - today(t)
    fl = 0.0
    for tt in (T("tapi1"), T("dan4") + 0.2, T("dibakar"), T("terbakar")):
        d = t - tt
        if 0 <= d < 0.35: fl = max(fl, (1 - d / 0.35) ** 2 * (0.6 if tt in (T("dibakar"), T("terbakar")) else 1))
    return past, fl

# ------------------------------------------------------------------ names on the ground (perspective)
def ground(img, cam, t):
    wkm = cam.km_per_px * cam.W
    G = R.ground_text
    w = _win(t, 0.3, T("tapi1") + 0.3)
    if w > 0:
        img = G(img, cam, "Kuala Lumpur", 101.66, 3.06, wkm * 0.05, 0.9 * ramp(t, 0.6, 0.5) * w)
        img = G(img, cam, "Selat Melaka", 101.33, 2.95, wkm * 0.04, 0.75 * w, serif=True, track=0.06)
    w = _win(t, T("t1857"), T("mereka3") + 0.2)
    if w > 0:
        img = G(img, cam, "Sungai Klang", 101.585, 3.040, wkm * 0.04, 0.85 * ramp(t, T("sungai1"), 0.4) * w, serif=True, track=0.05, color=(225, 245, 255))
        img = G(img, cam, "Selat Melaka", 101.30, 3.02, wkm * 0.04, 0.7 * w, serif=True, track=0.06)
    w = _win(t, T("mereka3"), T("lalu") + 0.3)
    if w > 0:
        img = G(img, cam, "Sg. Gombak", 101.6855, 3.1655, wkm * 0.075, 0.85 * ramp(t, T("gombak"), 0.4) * w, serif=True, track=0.05, color=(225, 245, 255))
        img = G(img, cam, "Sg. Klang", 101.7095, 3.1655, wkm * 0.075, 0.85 * ramp(t, T("klang2"), 0.4) * w, serif=True, track=0.05, color=(225, 245, 255))
    w = _win(t, T("dikenali"), T("kemudian2") + 0.2)
    if w > 0:
        img = G(img, cam, "Kuala Lumpur", 101.6962, 3.1445, wkm * 0.055, 0.92 * ramp(t, T("kl3"), 0.5) * w)
    w = _win(t, T("t1880"), T("setahun") + 0.2)
    if w > 0:
        img = G(img, cam, "Selangor", 101.567, 3.20, wkm * 0.07, 0.9 * ramp(t, T("selangor"), 0.5) * w)
        img = G(img, cam, "Selat Melaka", 101.22, 2.95, wkm * 0.045, 0.7 * w, serif=True, track=0.06)
    w = ramp(t, T("lahir"), 0.6)
    if w > 0:
        img = G(img, cam, "Semenanjung", 102.15, 4.35, wkm * 0.045, 0.85 * w)
        img = G(img, cam, "Selat Melaka", 100.5, 2.9, wkm * 0.045, 0.7 * w, serif=True, track=0.06)
    return img

# ------------------------------------------------------------------ overlays (sharp, after blur)
PATH_AMPANG = [KUALA, (101.712, 3.158), (101.728, 3.160), (101.744, 3.156), AMPANG]

def path_point(pts, u):
    seg = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    L = sum(seg); d = clamp(u) * L
    for i, s in enumerate(seg):
        if d <= s or i == len(seg) - 1:
            k = d / s if s else 0
            return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k)
        d -= s

def dashed_path(o, cam, pts, k=1.0, color=(255, 236, 190)):
    import skia
    P = [path_point(pts, u) for u in np.linspace(0, clamp(k), max(2, int(60 * k)))]
    path = skia.Path(); first = True
    for ll in P:
        x, y = cam.ll(*ll)
        if x is None: continue
        if first: path.moveTo(x, y); first = False
        else: path.lineTo(x, y)
    o.c.drawPath(path, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5, Color=skia.Color(0, 0, 0, 60),
                                  MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 3)))
    o.c.drawPath(path, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.2, Color=skia.Color(*color),
                                  PathEffect=skia.DashPathEffect.Make([7, 5], 0)))

def arrow(o, cam, a, b, k=1.0, color=(255, 214, 102)):
    import skia
    xa, ya = cam.ll(*a); xb, yb = cam.ll(*b)
    if xa is None or xb is None or k <= 0.01: return
    mx, my = (xa + xb) / 2, (ya + yb) / 2 - 0.25 * math.hypot(xb - xa, yb - ya)
    pts = []
    for u in np.linspace(0, clamp(k), 30):
        pts.append(((1 - u) ** 2 * xa + 2 * (1 - u) * u * mx + u * u * xb, (1 - u) ** 2 * ya + 2 * (1 - u) * u * my + u * u * yb))
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    o.c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6, Color=skia.Color(*color, 90),
                               MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 4)))
    o.c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.6, Color=skia.Color(*color), StrokeCap=skia.Paint.kRound_Cap))
    (x1, y1), (x2, y2) = pts[-2], pts[-1]; ang = math.atan2(y2 - y1, x2 - x1)
    h = skia.Path(); h.moveTo(x2, y2)
    for s in (-1, 1): h.lineTo(x2 - 11 * math.cos(ang + s * 0.45), y2 - 11 * math.sin(ang + s * 0.45))
    h.close(); o.c.drawPath(h, skia.Paint(AntiAlias=True, Color=skia.Color(*color)))

def _name_tag(o, cam, ll, t0, text, px, t, until, accent=AMBER):
    x, y = cam.ll(*ll)
    if x is None: return
    k = ramp(t, t0, 0.3) * (1 - ramp(t, until - 0.3, 0.3))
    s = cam.km_per_px / (cam.W / 360) if hasattr(cam, "c") else 1
    R.place_label(o, x, y - px - 4, text, scale=k, pin=False, accent=accent)

def overlays(o, cam, t, events):
    P = lambda ll: cam.ll(*ll)
    def fade(t0, d=0.35): return ramp(t, t0, d)
    CW = o.W / 2
    # hook: KL today, count-up to 2,075,600
    w = 1 - ramp(t, T("tapi1") - 0.1, 0.3)
    if w > 0 and t >= T("juta") - 0.6:
        n = 2075600 * ease_out((t - (T("juta") - 0.6)) / 1.0)
        R.stat_card(o, CW, 128, f"{int(round(n)):,}", "penduduk KL hari ini", k=fade(T("juta") - 0.6, 0.3) * w)
    w = _win(t, T("lapan1"), T("dan1") + 0.1, 0.25, 0.25)
    if w > 0: R.stat_card(o, CW, 128, "87", "pelombong cina", k=w)
    w = _win(t, T("enam"), T("t1857") + 0.1, 0.25, 0.3)
    if w > 0:
        n = 69 * ease_out((t - T("enam")) / (T("mati") - T("enam") + 0.2))
        R.stat_card(o, CW, 128, f"{int(round(n))}", "mati dalam sebulan", k=w)
    # the river journey
    w = _win(t, T("t1857"), T("mereka3"), 0.3, 0.25)
    if w > 0:
        x, y = P(KLANG); R.place_label(o, x, y, "Klang", scale=fade(T("t1857") + 0.2) * w)
        _name_tag(o, cam, (KLANG[0] - 0.012, KLANG[1] + 0.014), T("abdullah1"), "Raja Abdullah", 70, t, T("mereka3"))
    w = _win(t, T("mereka3"), T("lalu") + 0.2, 0.3, 0.25)
    if w > 0:
        x, y = P(KUALA)
        if t >= T("bertemu"): R.ripple(o, x, y, (t - T("bertemu")) * 0.8)
        R.place_label(o, x, y, "Kuala", scale=fade(T("kuala2")) * w, accent=AMBER)
    w = _win(t, T("lalu"), T("hutan2"), 0.3, 0.25)
    if w > 0:
        dashed_path(o, cam, PATH_AMPANG, k=ease_out((t - T("lalu")) / 1.0) * w)
        x, y = P(KUALA); R.place_label(o, x, y, "Kuala", scale=w)
        x, y = P(AMPANG)
        if t >= T("ampang"): R.ripple(o, x, y, (t - T("ampang")) * 0.8)
        R.place_label(o, x, y, "Ampang", scale=fade(T("ampang")) * w, accent=AMBER)
    w = _win(t, T("seratus"), T("dua2") + 0.1, 0.25, 0.3)
    if w > 0: R.stat_card(o, CW, 128, "+150", "orang lagi dihantar", k=w)
    w = _win(t, T("timah2"), T("peniaga") + 0.1, 0.25, 0.3)
    if w > 0:
        R.stat_card(o, CW, 128, "Timah", "pertama dieksport", k=w)
        x, y = P(AMPANG); R.place_label(o, x + 40, y + 60, "Ampang", scale=w, accent=AMBER, pin=False)
    w = _win(t, T("perang"), T("ditawan"), 0.25, 0.3)
    if w > 0: R.stat_card(o, CW, 128, "1867–74", "perang saudara selangor", k=w)
    _name_tag(o, cam, (101.6966, 3.1484), T("yap"), "Yap Ah Loy", 70, t, T("t1880"))
    w = _win(t, T("t1880"), T("setahun"), 0.3, 0.25)
    if w > 0:
        arrow(o, cam, KLANG, KUALA, k=ease_out((t - T("t1880") - 0.2) / 0.9) * w)
        x, y = P(KLANG); R.place_label(o, x, y, "Klang", scale=w)
        x, y = P(KUALA); R.place_label(o, x - 6, y + 34, "Kuala Lumpur", scale=fade(T("jadi")) * w, accent=AMBER, pin=False)
        R.stat_card(o, CW, 128, "Ibu negeri", "selangor", k=_win(t, T("jadi"), T("setahun") + 0.1, 0.25, 0.3))
    _name_tag(o, cam, (101.6990, 3.1478), T("british"), "Swettenham", 70, t, T("l87"), accent=CREAMA)
    w = _win(t, T("batu"), T("l87") + 0.1, 0.25, 0.3)
    if w > 0: R.stat_card(o, CW, 128, "Batu bata", "lepas kebakaran + banjir", k=w)
    w = _win(t, T("l18"), T("dan4") + 0.1, 0.25, 0.3)
    if w > 0: R.stat_card(o, CW, 128, "18", "yang tinggal", k=w)
    if t >= T("lahir") - 0.2:
        w = ramp(t, T("lahir") - 0.2, 0.4)
        x, y = P(KUALA)
        R.ripple(o, x, y, (t - T("lahir")) * 0.7, color=(255, 226, 160))
        R.place_label(o, x + 4, y + 40, "Kuala Lumpur", scale=w, accent=AMBER, pin=False)
        R.stat_card(o, CW, 128, "87 → 2 juta", "dari lumpur ke ibu kota", k=fade(T("malaysia") - 0.2, 0.3))
    cur, prev, k, dot = year_at(t)
    R.year_title(o, cur, prev=prev, k=k)
    R.timeline2(o, dot)

# ------------------------------------------------------------------ 3D props
def _group(c, n, r_km, seed):
    rng = np.random.default_rng(seed); out = []
    for i in range(n):
        a = rng.random() * 6.283; d = r_km * math.sqrt(rng.random())
        out.append((c[0] + d * math.cos(a) / 111.0, c[1] + d * math.sin(a) / 111.0 * 0.85, float(rng.uniform(-40, 40))))
    return out

G14 = None
def _drop(t, t0, h=1.2):
    d = t - t0
    if d < 0: return None
    return max(0.0, 1 - ease_out(d / 0.35)) * h + abs(math.sin(d * 14)) * 0.05 * h * math.exp(-d * 6)

def _miners87(t, t_in, t_die, t_gone):
    out = []
    grp = _group((AMPANG[0] + 0.002, AMPANG[1] + 0.001), 14, 0.8, 1)
    dies = [0, 1, 2, 4, 5, 7, 8, 9, 11, 12, 13]
    for i, (lo, la, yaw) in enumerate(grp):
        z = _drop(t, t_in + 0.06 * i, 0.35)
        if z is None: continue
        down = i in dies and t >= t_die + 0.11 * dies.index(i)
        sc = 1.0
        if down and t_gone is not None: sc = 1 - ramp(t, t_gone - 0.1, 0.4)
        if sc <= 0.02: continue
        pose = "down" if down else ["stand", "carry", "dig", "stand"][i % 4]
        out.append(dict(type="person", char=("miner", "miner2")[i % 2], pose=pose, lon=lo, lat=la, px=48 * sc, phase=i * 0.7, yaw_deg=yaw, z_km=z))
    return out

RIVER_UP = [KLANG, (101.48, 3.052), (101.515, 3.045), (101.545, 3.035), (101.575, 3.045), (101.60, 3.065), (101.625, 3.080),
            (101.650, 3.090), (101.668, 3.103), (101.678, 3.117), (101.688, 3.131), (101.694, 3.142), KUALA]

def props(t):
    out = []
    # hook -> 87 miners drop in at Ampang, then most of them fall
    if T("tapi1") + 0.2 <= t < T("t1857") + 0.3:
        out += _miners87(t, T("lapan1"), T("enam"), None)
        if t >= T("sebulan1") - 0.2:
            out.append(dict(type="mosquito", lon=AMPANG[0] + 0.002, lat=AMPANG[1] + 0.003, px=100 * ramp(t, T("sebulan1") - 0.2, 0.4) + 0.01, n=40))
    # 1857: Raja Abdullah at Klang, sampan up the Klang river to the confluence
    if T("t1857") - 0.2 <= t < T("lalu") + 0.2:
        if t < T("mereka3") + 0.2:
            z = _drop(t, T("raja1") - 0.1, 3.0)
            if z is not None:
                out.append(dict(type="person", char="abdullah", pose="point" if t >= T("hantar1") else "stand",
                                lon=KLANG[0] - 0.012, lat=KLANG[1] + 0.014, px=70, yaw_deg=30, z_km=z))
        u = 0.04 + 0.92 * ramp(t, T("hantar1"), T("mendarat") + 0.6 - T("hantar1"))
        if t >= T("hantar1") - 0.3:
            # position along the river; heading follows the river
            a = path_point(RIVER_UP, u); b = path_point(RIVER_UP, min(1, u + 0.01))
            yaw = math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))
            px = 28 if t < T("mereka3") else 32
            out.append(dict(type="sampan", lon=a[0], lat=a[1], px=px, crew=4, yaw_deg=0, abs_yaw=yaw))
    # walking to Ampang
    if T("lalu") - 0.1 <= t < T("hutan2") + 0.2:
        u = ease_out((t - T("lalu")) / 1.4)
        for i in range(5):
            p = path_point(PATH_AMPANG, max(0, 0.15 + 0.7 * u - i * 0.08))
            out.append(dict(type="person", char=("miner", "miner2")[i % 2], pose="carry", lon=p[0], lat=p[1], px=34, phase=i, yaw_deg=-80))
    # malaria + 150 more
    if T("hutan2") - 0.2 <= t < T("dua2") + 0.2:
        for i, (lo, la, yaw) in enumerate(_group(AMPANG, 8, 0.6, 3)):
            out.append(dict(type="person", char=("miner", "miner2")[i % 2], pose=["down", "stand", "down", "dig"][i % 4], lon=lo, lat=la, px=46, phase=i, yaw_deg=yaw))
        out.append(dict(type="mosquito", lon=AMPANG[0], lat=AMPANG[1] + 0.003, px=120, n=40))
        for i, (lo, la, yaw) in enumerate(_group((AMPANG[0] - 0.006, AMPANG[1] - 0.006), 9, 0.4, 4)):
            z = _drop(t, T("seratus") + 0.07 * i, 0.35)
            if z is not None:
                out.append(dict(type="person", char=("miner", "miner2")[i % 2], pose=["carry", "stand"][i % 2], lon=lo, lat=la, px=46, phase=i, yaw_deg=yaw, z_km=z))
    # 1859 tin
    if T("dua2") - 0.2 <= t < T("peniaga") + 0.2:
        for i, (lo, la, yaw) in enumerate(_group((AMPANG[0] + 0.001, AMPANG[1] + 0.002), 6, 0.45, 5)):
            out.append(dict(type="person", char=("miner", "miner2")[i % 2], pose=["dig", "carry"][i % 2], lon=lo, lat=la, px=46, phase=i, yaw_deg=yaw))
        k = popk(t, T("timah2"))
        if k > 0.01: out.append(dict(type="ingot", lon=AMPANG[0] - 0.003, lat=AMPANG[1] - 0.002, px=40 * k, n=6))
    # shops at the confluence: grow, burn, rebuilt, burn again, brick
    SHOPS = [(101.6948, 3.1512, 3, 10), (101.6981, 3.1503, 2, -15), (101.6962, 3.1468, 3, 0)]
    if T("peniaga") - 0.2 <= t < T("l87") + 0.1:
        for j, (lo, la, n, yaw) in enumerate(SHOPS):
            if t < T("kemudian2"):
                k = popk(t, T("kedai") + 0.15 * j)
            elif t < T("yap"):
                k = 1.0
            elif t < T("setahun"):
                k = popk(t, T("bina") - 0.1 + 0.12 * j) if j < 2 else 0.0
            else:
                k = 1.0 if j < 2 else 0.0
            if k <= 0.01: continue
            burn = (T("dibakar") - 0.1 <= t < T("yap")) or (T("terbakar") - 0.1 <= t < T("banjir"))
            brick = t >= T("batu") - 0.1
            if brick: k = popk(t, T("batu") - 0.1 + 0.15 * j)
            out.append(dict(type="shop", lon=lo, lat=la, px=(34 if brick else 30) * max(k, 0.01), n=n, yaw_deg=yaw, burn=burn, brick=brick))
    if T("yap") - 0.2 <= t < T("t1880") + 0.1:
        z = _drop(t, T("yap"), 0.4)
        if z is not None: out.append(dict(type="person", char="yap", pose="wave", lon=101.6966, lat=3.1484, px=70, z_km=z))
    if T("t1880") - 0.2 <= t < T("setahun") + 0.2:
        k = popk(t, T("jadi"))
        if k > 0.01: out.append(dict(type="flag", kind="uk", lon=KUALA[0], lat=KUALA[1], px=62 * k))
    if T("setahun") - 0.2 <= t < T("l87") + 0.1:
        z = _drop(t, T("british"), 0.4)
        if z is not None: out.append(dict(type="person", char="swettenham", pose="point", lon=101.6990, lat=3.1478, px=70, yaw_deg=-20, z_km=z))
        out.append(dict(type="flag", kind="uk", lon=101.6930, lat=3.1480, px=56))
    # 87 -> 18 left: the same group falls again, the fallen fade away, three stand
    if T("l87") - 0.2 <= t < T("dan4") + 0.3:
        out += _miners87(t, T("l87"), T("sebulan2"), T("l18"))
    if t >= T("malaysia") - 0.2:
        k = popk(t, T("malaysia") - 0.1)
        if k > 0.01: out.append(dict(type="flag", kind="malaysia", lon=KUALA[0], lat=KUALA[1] + 0.05, px=72 * k))
    return out

def sfx_events():
    ev = [("pop", 0.6), ("boom", T("juta"))]
    t0, t1 = T("juta") - 0.6, T("juta") + 0.4
    ev += [("tick", t0 + (t1 - t0) * k / 10) for k in range(10)]
    ev += [("thud", T("tapi1")), ("boom", T("pelombong"))]
    ev += [("pop", T("lapan1") + 0.06 * i) for i in range(0, 14, 2)]
    t0, t1 = T("enam"), T("mati")
    ev += [("tick", t0 + (t1 - t0) * k / 10) for k in range(10)]
    ev += [("boom", T("mati")), ("boom", T("t1857")), ("pop", T("raja1")), ("pop", T("kuala2")), ("boom", T("bertemu")),
           ("pop", T("ampang")), ("thud", T("malaria")), ("boom", T("seratus"))]
    ev += [("pop", T("seratus") + 0.07 * i) for i in range(0, 9, 3)]
    ev += [("chime", T("timah2")), ("coin", T("keluar")), ("pop", T("kedai")), ("pop", T("kedai") + 0.15), ("pop", T("kedai") + 0.3),
           ("boom", T("kl3")), ("thud", T("perang")), ("boom", T("dibakar")), ("pop", T("yap")), ("pop", T("bina")),
           ("boom", T("jadi")), ("pop", T("jadi") + 0.1), ("boom", T("terbakar")), ("thud", T("banjir")), ("pop", T("british")),
           ("thud", T("batu")), ("thud", T("sebulan2") + 0.3), ("boom", T("tinggal")), ("pop", T("lahir")), ("boom", T("malaysia")), ("chime", T("malaysia") + 0.1)]
    return ev

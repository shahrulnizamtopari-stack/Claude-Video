"""anim.py - Siam: tak pernah dijajah, tapi lepaskan tanah hampir seluas Malaysia. Everything is keyed on ws()."""
import math
import numpy as np
import render as R, geo
from render import Cam, GOLD, RED, CREAM
from align import ws

B, PAKNAM, ANGKOR = geo.BANGKOK, geo.PAKNAM, geo.ANGKOR
AMBER = (236, 190, 90); CREAMA = (240, 226, 196)
UKPINK = (214, 118, 140); FRBLUE = (88, 108, 196); RGLOW = (255, 90, 60); GGLOW = (255, 200, 60)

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
            thai0=ws("Thailand"), tak1=ws("tak"), dijajah=ws("dijajah"), tapi1=ws("Tapi"), lepaskan=ws("lepaskan"), hampir=ws("hampir"),
            seluas=ws("seluas"), malaysia1=ws("Malaysia"), dan1=ws("Dan"), sebahagian=ws("sebahagian"), sekarang=ws("sekarang"),
            malaysia2=ws("Malaysia", 2),
            t1893=ws("Lapan"), dua1=ws("Dua"), kapal=ws("kapal"), perancis1=ws("Perancis"), rempuh=ws("rempuh"), muara=ws("muara"),
            dan2=ws("dan", 2), halakan=ws("halakan"), meriam=ws("meriam"), bangkok1=ws("Bangkok"), raja=ws("Raja"), chula=ws("Chulalongkorn"),
            pilihan=ws("pilihan"), siam2=ws("Siam", 2), serahkan=ws("serahkan"), tebing1=ws("tebing"), timur=ws("timur"), mekong1=ws("Mekong"),
            hari1=ws("Hari"), laos=ws("Laos"),
            tiga2=ws("Tiga", 2), british1=ws("British"), perancis2=ws("Perancis", 2), berjanji=ws("berjanji"), lembah=ws("Lembah"),
            disentuh=ws("disentuh"), siam3=ws("Siam", 3), penampan=ws("penampan"), empayar=ws("empayar"), tapi2=ws("Tapi", 2),
            pinggir=ws("pinggir"), diambil=ws("diambil"),
            t1904=ws("Sembilan", 2), tebing2=ws("tebing", 2), mekong2=ws("Mekong", 2),
            t1907=ws("Sembilan", 3), battambang=ws("Battambang"), siem=ws("Siem"), angkor=ws("Angkor"), berdiri=ws("berdiri"),
            t1909=ws("Sembilan", 4), giliran=ws("giliran"), british2=ws("British", 2), kedah1=ws("Kedah"), perlis=ws("Perlis"),
            kelantan1=ws("Kelantan"), terengganu=ws("Terengganu"), diserahkan=ws("diserahkan"), sebagai=ws("Sebagai"),
            siam4=ws("Siam", 4), pinjaman=ws("pinjaman"), landasan=ws("landasan"), kereta=ws("kereta"), patani=ws("Patani"), kekal=ws("kekal"),
            siam5=ws("Siam", 5),
            lebih=ws("Lebih"), ratus=ws("ratus"), kilometer=ws("kilometer"), terlepas=ws("terlepas"), tapi3=ws("Tapi", 3),
            bangkok2=ws("Bangkok", 2), jatuh=ws("jatuh"), dan6=ws("Dan", 6), perjanjian=ws("perjanjian"), kedah2=ws("Kedah", 2),
            kelantan2=ws("Kelantan", 2), thailand2=ws("Thailand", 2), last_e=ws("ni", 2, end=True))
        _T["end"] = _T["last_e"] + 1.5
    return _T[name]

WIDE = (101.8, 13.2, 2300, 18, 0)
def shots():
    return [
        dict(t=0.0, keys=[(0.0, (101.6, 12.6, 3400, 8, -8)), (T("tak1"), WIDE), (T("dijajah") + 0.6, (101.8, 13.1, 2200, 19, 0))]),
        dict(t=T("tapi1"), keys=[(T("tapi1"), (101.9, 13.0, 2250, 18, 0)), (T("malaysia1") + 0.6, (102.0, 13.0, 2050, 20, 2))]),
        dict(t=T("dan1"), keys=[(T("dan1"), (101.6, 4.7, 800, 24, 0)), (T("malaysia2") + 0.6, (101.5, 5.0, 680, 26, 0))]),
        dict(t=T("t1893"), keys=[(T("t1893"), (100.585, 13.565, 8.5, 54, 0)), (T("muara"), (100.584, 13.580, 6.6, 56, 4)),
                                 (T("dan2") - 0.1, (100.582, 13.588, 6.2, 57, 6))]),
        dict(t=T("dan2"), keys=[(T("dan2"), (100.499, 13.735, 11.0, 46, -6)), (T("pilihan") + 0.4, (100.497, 13.740, 8.0, 50, 2))]),
        dict(t=T("siam2"), keys=[(T("siam2"), (103.2, 16.4, 1350, 28, 0)), (T("laos") + 0.4, (103.6, 16.9, 1100, 32, 0))]),
        dict(t=T("tiga2"), keys=[(T("tiga2"), (101.0, 16.0, 1800, 24, 0)), (T("empayar") + 0.4, (100.9, 16.0, 1550, 28, 0))]),
        dict(t=T("tapi2"), keys=[(T("tapi2"), (102.4, 16.2, 1150, 28, 0)), (T("mekong2") + 0.4, (102.6, 16.9, 920, 31, 0))]),
        dict(t=T("t1907"), keys=[(T("t1907"), (103.3, 13.1, 360, 36, 0)), (T("berdiri") + 0.4, (103.45, 13.25, 280, 40, 0))]),
        dict(t=T("t1909"), keys=[(T("t1909"), (101.4, 6.2, 640, 28, 0)), (T("diserahkan") + 0.4, (101.5, 5.9, 540, 31, 0))]),
        dict(t=T("sebagai"), keys=[(T("sebagai"), (100.25, 7.75, 210, 40, 0)), (T("kereta") + 0.5, (100.36, 7.15, 180, 42, 0))]),
        dict(t=T("patani"), keys=[(T("patani"), (101.15, 6.55, 330, 34, 0)), (T("siam5") + 0.3, (101.2, 6.6, 300, 36, 0))]),
        dict(t=T("lebih"), keys=[(T("lebih"), (101.9, 13.0, 2400, 17, 0)), (T("jatuh") + 0.5, (101.6, 13.2, 2150, 19, 0))]),
        dict(t=T("dan6"), keys=[(T("dan6"), (101.3, 6.1, 760, 25, 0)), (T("thailand2"), (101.3, 6.0, 660, 27, 0)),
                                (T("end"), (101.3, 6.05, 700, 26, 0))]),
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
    return [T(k) for k in ("tak1", "lepaskan", "sebahagian", "t1893", "rempuh", "meriam", "timur", "laos", "penampan", "t1904",
                           "battambang", "t1909", "diserahkan", "patani", "terlepas", "jatuh", "kedah2")]

def camera(t, W, H):
    lon, lat, w, tilt, hd = cam_params(t)
    for ti in impacts():
        d = t - ti
        if 0 <= d < 0.8:
            e = math.exp(-d * 7)
            w *= 1 - 0.06 * math.sin(min(d, 0.12) / 0.12 * math.pi / 2) * e
            hd += 1.0 * math.sin(d * 55) * e
            tilt += 0.6 * math.sin(d * 37) * e
    return Cam(lon, lat, w, tilt, hd, W=W, H=H)

# ------------------------------------------------------------------ map state
def today(t):
    if T("dan1") <= t < T("t1893"): return ramp(t, T("dan1") + 0.1, 0.5) * (1 - ramp(t, T("t1893") - 0.3, 0.3))
    if t >= T("dan6"): return ramp(t, T("dan6") + 0.1, 0.6)
    return 0.0

def colonies(a, uk=1.0, fr=1.0):
    return [("burma", UKPINK, a * uk), ("malaya_brit", UKPINK, a * uk), ("indochina", FRBLUE, a * fr)]

def map_state(t):
    L = []; glow = None; rg = []
    if t < T("dan1"):
        a = ramp(t, 0.4, 0.8)
        L += colonies(0.5 * ramp(t, 0.9, 0.8))
        lost = ramp(t, T("lepaskan"), 0.6)
        L.append(("thailand", GOLD, 0.58 * a))
        L.append(("lost", GOLD, 0.58 * a * (1 - lost)))
        if lost > 0: L.append(("lost", RED, 0.75 * lost))
        glow = ("lost", RGLOW, lost * 1.1) if lost > 0.05 else ("siam_old", GGLOW, 0.9 * ramp(t, T("tak1") - 0.3, 0.6))
    elif t < T("t1893"):
        L += [("malaysia", CREAM, 0.25), ("malay4", RED, 0.72 * ramp(t, T("sebahagian"), 0.5))]
        glow = ("malay4", RGLOW, 1.1 * ramp(t, T("sebahagian"), 0.5))
    elif t < T("siam2"):
        rg.append(("riv_chao", 0.55))
    elif t < T("tiga2"):
        k = ramp(t, T("timur"), 0.5)
        L += [("thailand", GOLD, 0.45), ("west_bank", GOLD, 0.45), ("cam1907", GOLD, 0.45), ("east_bank", GOLD, 0.45 * (1 - k))]
        if k > 0: L.append(("east_bank", RED, 0.72 * k))
        glow = ("east_bank", RGLOW, 1.1 * k)
        rg.append(("riv_mekong", ramp(t, T("mekong1") - 0.2, 0.5)))
    elif t < T("tapi2"):
        L += colonies(0.6, ramp(t, T("british1") - 0.1, 0.4), ramp(t, T("perancis2") - 0.1, 0.4))
        L += [("east_bank", FRBLUE, 0.6 * ramp(t, T("perancis2") - 0.1, 0.4)), ("thailand", GOLD, 0.35), ("west_bank", GOLD, 0.35),
              ("cam1907", GOLD, 0.35), ("malay4", GOLD, 0.35)]
        m = ramp(t, T("lembah"), 0.5)
        L.append(("menam", GOLD, 0.55 * m)); glow = ("menam", (255, 236, 170), 1.2 * m)
    elif t < T("t1907"):
        k = ramp(t, T("tebing2") - 0.1, 0.5)
        L += [("east_bank", FRBLUE, 0.55), ("thailand", GOLD, 0.45), ("cam1907", GOLD, 0.45), ("west_bank", GOLD, 0.45 * (1 - k))]
        if k > 0: L.append(("west_bank", RED, 0.75 * k))
        if t < T("t1904"):
            p = 0.5 + 0.5 * math.sin((t - T("tapi2")) * 7)
            glow = ("west_bank", GGLOW, (0.5 + 0.6 * p) * ramp(t, T("pinggir") - 0.2, 0.4))
        else:
            glow = ("west_bank", RGLOW, 1.1 * k)
        rg.append(("riv_mekong", 0.7 * ramp(t, T("mekong2") - 0.2, 0.4)))
    elif t < T("t1909"):
        k = ramp(t, T("battambang") - 0.1, 0.5)
        L += [("indochina", FRBLUE, 0.5), ("east_bank", FRBLUE, 0.5), ("thailand", GOLD, 0.45), ("cam1907", GOLD, 0.45 * (1 - k))]
        if k > 0: L.append(("cam1907", RED, 0.72 * k))
        glow = ("cam1907", RGLOW, 1.1 * k)
    elif t < T("lebih"):
        L += [("malaya_brit", UKPINK, 0.5), ("thailand", GOLD, 0.45), ("patani", GOLD, 0.55)]
        for st, key in (("kedah", "kedah1"), ("perlis", "perlis"), ("kelantan", "kelantan1"), ("terengganu", "terengganu")):
            k = ramp(t, T(key) - 0.1, 0.4)
            L.append((st, GOLD, 0.5 * (1 - k)))
            if k > 0: L.append((st, RED, 0.72 * k))
        if t < T("patani"):
            glow = ("malay4", RGLOW, 1.1 * ramp(t, T("kedah1") - 0.1, 0.5))
        else:
            glow = ("patani", GGLOW, 1.2 * ramp(t, T("patani"), 0.4))
    elif t < T("dan6"):
        L += colonies(0.35) + [("thailand", GOLD, 0.6), ("lost", RED, 0.68 * ramp(t, T("lebih"), 0.6))]
        glow = ("lost", RGLOW, 1.1 * (1 - ramp(t, T("tapi3"), 0.5))) if t < T("tapi3") + 0.5 else ("thailand", GGLOW, 1.3 * ramp(t, T("tapi3"), 0.5))
    else:
        k = ramp(t, T("kedah2") - 0.2, 0.5)
        L += [("malaysia", (232, 214, 170), 0.35), ("thailand", (120, 150, 210), 0.25), ("malay4", GOLD, 0.62 * k)]
        glow = ("malay4", GGLOW, 1.2 * k)
    return dict(layers=L, waves=[], glow=glow, empire_ghost=0.0, river_glow=rg, today=0.0, fire=None, flood=None)

# ------------------------------------------------------------------ years
YEARS = None
def year_at(t):
    global YEARS
    if YEARS is None:
        YEARS = [(0.0, "1893–1909", 1900), (T("dan1") + 0.2, "Hari ini", 2026), (T("t1893"), "1893", 1893), (T("tiga2"), "1896", 1896),
                 (T("t1904"), "1904", 1904), (T("t1907"), "1907", 1907), (T("t1909"), "1909", 1909), (T("dan6") + 0.2, "Hari ini", 2026)]
    prev = cur = YEARS[0]
    for y in YEARS:
        if y[0] <= t: prev, cur = cur, y
    k = ramp(t, cur[0], 0.7)
    return cur[1], prev[1], ramp(t, cur[0], 0.35), prev[2] + (cur[2] - prev[2]) * k

def era(t):
    past = 1 - today(t)
    fl = 0.0
    for tt in (T("dan1") + 0.1, T("t1893"), T("dan6") + 0.1, T("meriam")):
        d = t - tt
        if 0 <= d < 0.35: fl = max(fl, (1 - d / 0.35) ** 2 * (0.5 if tt == T("meriam") else 1))
    return past, fl

# ------------------------------------------------------------------ names on the ground (perspective)
def ground(img, cam, t):
    wkm = cam.km_per_px * cam.W
    G = R.ground_text
    w = _win(t, 0.6, T("dan1"))
    if w > 0:
        img = G(img, cam, "Siam", 100.6, 15.8, wkm * 0.055, 0.9 * ramp(t, T("thai0") + 0.5, 0.5) * w)
        img = G(img, cam, "Burma", 96.0, 21.5, wkm * 0.04, 0.8 * ramp(t, 1.2, 0.5) * w)
        img = G(img, cam, "Indochina", 106.2, 14.8, wkm * 0.035, 0.8 * ramp(t, 1.4, 0.5) * w)
    w = _win(t, T("dan1"), T("t1893"))
    if w > 0:
        img = G(img, cam, "Kedah", 100.65, 5.85, wkm * 0.032, 0.9 * w)
        img = G(img, cam, "Kelantan", 101.95, 5.45, wkm * 0.03, 0.9 * w)
        img = G(img, cam, "Terengganu", 103.05, 4.55, wkm * 0.028, 0.9 * w)
    w = _win(t, T("t1893"), T("dan2"))
    if w > 0: img = G(img, cam, "Teluk Siam", 100.60, 13.47, wkm * 0.06, 0.8 * w, serif=True, track=0.06)
    w = _win(t, T("siam2"), T("tiga2"))
    if w > 0:
        img = G(img, cam, "Laos", 104.2, 18.6, wkm * 0.06, 0.95 * ramp(t, T("laos") - 0.1, 0.4) * w)
        img = G(img, cam, "Siam", 101.4, 15.2, wkm * 0.05, 0.85 * w)
    w = _win(t, T("tiga2"), T("tapi2"))
    if w > 0:
        img = G(img, cam, "Burma", 96.0, 21.5, wkm * 0.04, 0.8 * ramp(t, T("british1"), 0.4) * w)
        img = G(img, cam, "Laos", 103.8, 19.4, wkm * 0.04, 0.8 * ramp(t, T("perancis2"), 0.4) * w)
    w = _win(t, T("tapi2"), T("t1907"))
    if w > 0: img = G(img, cam, "Laos", 104.0, 18.9, wkm * 0.05, 0.85 * w)
    w = _win(t, T("t1907"), T("t1909"))
    if w > 0: img = G(img, cam, "Tonle Sap", 104.0, 12.75, wkm * 0.035, 0.8 * w, serif=True, track=0.06)
    w = _win(t, T("t1909"), T("sebagai"))
    if w > 0:
        img = G(img, cam, "Kedah", 100.7, 5.75, wkm * 0.034, 0.9 * ramp(t, T("kedah1"), 0.3) * w)
        img = G(img, cam, "Kelantan", 101.95, 5.4, wkm * 0.034, 0.9 * ramp(t, T("kelantan1"), 0.3) * w)
        img = G(img, cam, "Terengganu", 103.0, 4.6, wkm * 0.03, 0.9 * ramp(t, T("terengganu"), 0.3) * w)
    w = ramp(t, T("dan6") + 0.2, 0.6)
    if w > 0:
        img = G(img, cam, "Kedah", 100.65, 5.85, wkm * 0.032, 0.9 * ramp(t, T("kedah2"), 0.3) * w)
        img = G(img, cam, "Kelantan", 102.0, 5.25, wkm * 0.032, 0.9 * ramp(t, T("kelantan2"), 0.3) * w)
        img = G(img, cam, "Thailand", 101.6, 7.15, wkm * 0.034, 0.9 * ramp(t, T("thailand2"), 0.3) * w)
    return img

# ------------------------------------------------------------------ overlays (sharp, after blur)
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
    R.place_label(o, x, y - px - 4, text, scale=k, pin=False, accent=accent)

def _label(o, cam, ll, text, k, accent=(255, 255, 255), dx=0, dy=0, pin=True):
    if k <= 0.01: return
    x, y = cam.ll(*ll)
    if x is not None: R.place_label(o, x + dx, y + dy, text, scale=k, accent=accent, pin=pin)

RAIL = [(99.95, 8.05), (100.12, 7.70), (100.30, 7.35), (100.47, 7.01), (100.40, 6.84), (100.32, 6.66)]   # south line to Padang Besar
RIVER_DOWN = None
def _river_up():
    global RIVER_DOWN
    if RIVER_DOWN is None:
        RIVER_DOWN = list(reversed(geo.RIVERS["riv_chao"][0]))       # from the mouth upstream
    return RIVER_DOWN

def overlays(o, cam, t, events):
    P = lambda ll: cam.ll(*ll)
    CW = o.W / 2
    w = _win(t, T("tak1") - 0.2, T("tapi1") + 0.1, 0.3, 0.3)
    if w > 0: R.stat_card(o, CW, 128, "Tak dijajah", "satu-satunya di asia tenggara", k=w)
    w = _win(t, T("hampir") - 0.2, T("dan1") + 0.1, 0.3, 0.3)
    if w > 0:
        n = 310000 * ease_out((t - T("hampir") + 0.2) / 1.0)
        R.stat_card(o, CW, 128, f"{int(round(n / 1000) * 1000):,} km²", "anggaran · hampir seluas malaysia", k=w)
    w = _win(t, T("dan1"), T("t1893"), 0.3, 0.3)
    if w > 0: _label(o, cam, (100.2, 6.47), "Perlis", w * ramp(t, T("sebahagian"), 0.3), accent=CREAMA)
    w = _win(t, T("t1893"), T("dan2"), 0.3, 0.25)
    if w > 0: _label(o, cam, PAKNAM, "Kubu Paknam", w * ramp(t, T("muara") - 0.3, 0.3), accent=AMBER, dx=-70)
    w = _win(t, T("dan2"), T("siam2"), 0.3, 0.25)
    if w > 0:
        _label(o, cam, (B[0] - 0.012, B[1] - 0.008), "Bangkok", w * ramp(t, T("bangkok1") - 0.2, 0.3), accent=CREAMA)
        _name_tag(o, cam, (B[0] - 0.006, B[1] + 0.004), T("chula") - 0.1, "Raja Chulalongkorn", 96, t, T("siam2"))
    w = _win(t, T("serahkan"), T("hari1") + 0.2, 0.3, 0.3)
    if w > 0: R.stat_card(o, CW, 128, "Tebing timur", "sungai mekong → perancis", k=w)
    w = _win(t, T("penampan") - 0.15, T("tapi2") + 0.1, 0.3, 0.3)
    if w > 0: R.stat_card(o, CW, 128, "Penampan", "lembah chao phraya dilindungi", k=w)
    w = _win(t, T("tebing2") - 0.1, T("t1907"), 0.3, 0.25)
    if w > 0:
        _label(o, cam, (101.6, 18.4), "Sainyabuli", w, accent=CREAMA)
        _label(o, cam, (105.6, 14.6), "Champasak", w, accent=CREAMA, dx=-40)
    w = _win(t, T("t1907"), T("t1909"), 0.3, 0.25)
    if w > 0:
        _label(o, cam, (103.2, 13.1), "Battambang", w * ramp(t, T("battambang") - 0.1, 0.3), accent=CREAMA)
        _name_tag(o, cam, ANGKOR, T("angkor") - 0.1, "Angkor Wat", 60, t, T("t1909"))
    w = _win(t, T("diserahkan") - 0.1, T("sebagai") + 0.1, 0.3, 0.3)
    if w > 0: R.stat_card(o, CW, 128, "4 negeri", "ke british · 10 mac 1909", k=w)
    w = _win(t, T("perlis") - 0.1, T("sebagai"), 0.3, 0.3)
    if w > 0: _label(o, cam, (100.2, 6.47), "Perlis", w, accent=CREAMA)
    w = _win(t, T("sebagai"), T("patani"), 0.3, 0.25)
    if w > 0:
        dashed_path(o, cam, RAIL, k=ease_out((t - T("sebagai")) / 1.6) * w, color=(240, 226, 196))
        if t >= T("pinjaman") - 0.2: R.stat_card(o, CW, 128, "Pinjaman", "untuk landasan kereta api selatan", k=ramp(t, T("pinjaman") - 0.2, 0.3) * w)
    w = _win(t, T("patani") - 0.1, T("lebih"), 0.3, 0.25)
    if w > 0:
        x, y = P(geo.PATANI)
        if x is not None:
            R.ripple(o, x, y, (t - T("patani")) * 0.8)
            R.place_label(o, x, y, "Patani", scale=w, accent=AMBER)
        R.stat_card(o, CW, 128, "Kekal", "patani dalam siam", k=_win(t, T("kekal") - 0.1, T("lebih"), 0.3, 0.3))
    w = _win(t, T("lebih") - 0.1, T("tapi3") + 0.05, 0.3, 0.3)
    if w > 0:
        n = 300000 * ease_out((t - T("lebih") + 0.1) / (T("terlepas") - T("lebih") + 0.2))
        R.stat_card(o, CW, 128, f"{int(round(n / 1000) * 1000):,}+ km²", "terlepas, 1893–1909", k=w)
    w = _win(t, T("tapi3"), T("dan6") + 0.1, 0.3, 0.3)
    if w > 0:
        x, y = P(B)
        if x is not None:
            R.ripple(o, x, y, (t - T("bangkok2")) * 0.8)
            R.place_label(o, x - 60, y + 30, "Bangkok", scale=w * ramp(t, T("bangkok2") - 0.1, 0.3), accent=AMBER, pin=False)
        R.stat_card(o, CW, 128, "Merdeka", "bangkok tak pernah jatuh", k=w * ramp(t, T("jatuh") - 0.4, 0.3))
    w = ramp(t, T("perjanjian") - 0.1, 0.3)
    if w > 0: R.stat_card(o, CW, 128, "1909", "perjanjian yang ubah sempadan", k=w)
    cur, prev, k, dot = year_at(t)
    R.year_title(o, cur, prev=prev, k=k)
    R.timeline2(o, dot)

# ------------------------------------------------------------------ 3D props
def _drop(t, t0, h=1.2):
    d = t - t0
    if d < 0: return None
    return max(0.0, 1 - ease_out(d / 0.35)) * h + abs(math.sin(d * 14)) * 0.05 * h * math.exp(-d * 6)

def _flag(out, t, t0, kind, ll, px, t_end=None):
    if t_end is not None and t >= t_end: return
    k = popk(t, t0)
    if k > 0.01: out.append(dict(type="flag", kind=kind, lon=ll[0], lat=ll[1], px=px * k))

def _boat(t, u, px, fire=False):
    pts = _river_up()
    a = path_point(pts, u); b = path_point(pts, min(1, u + 0.01))
    yaw = math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))
    return dict(type="gunboat", lon=a[0], lat=a[1], px=px, abs_yaw=yaw - 90, fire=fire, flag="france")

def props(t):
    out = []
    if t < T("dan1") + 0.1:
        _flag(out, t, T("thai0") + 0.6, "siam", B, 58)
        _flag(out, t, 1.3, "uk", (97.4, 17.0), 48); _flag(out, t, 1.5, "france", (106.6, 12.0), 48)
    if T("t1893") - 0.2 <= t < T("dan2") + 0.2:
        u1 = 0.02 + 0.16 * ramp(t, T("dua1"), T("dan2") - T("dua1"))
        fire = any(0 <= t - x < 0.18 for x in (T("rempuh"), T("rempuh") + 0.5, T("muara") + 0.3))
        out.append(_boat(t, u1, 78, fire))
        out.append(_boat(t, max(0.0, u1 - 0.09), 70, False))
    if T("dan2") - 0.2 <= t < T("siam2") + 0.2:
        z = _drop(t, T("raja") - 0.1, 0.4)
        if z is not None: out.append(dict(type="person", char="king", pose="stand", lon=B[0] - 0.006, lat=B[1] + 0.004, px=96, yaw_deg=10, z_km=z))
        out.append(dict(type="flag", kind="siam", lon=B[0] - 0.024, lat=B[1] + 0.006, px=62))
        fire = any(0 <= t - x < 0.2 for x in (T("meriam"), T("meriam") + 0.45))
        out.append(dict(type="gunboat", lon=100.4925, lat=13.7395, px=46, abs_yaw=-60 - 90 + 90, fire=fire, flag="france"))
    if T("siam2") - 0.2 <= t < T("tiga2") + 0.2:
        _flag(out, t, T("laos") - 0.1, "france", (105.3, 16.6), 56)
    if T("tiga2") - 0.2 <= t < T("tapi2") + 0.2:
        _flag(out, t, T("british1"), "uk", (97.4, 17.0), 54); _flag(out, t, T("perancis2"), "france", (105.0, 17.0), 54)
        _flag(out, t, T("lembah"), "siam", (100.4, 15.6), 50)
    if T("tapi2") - 0.2 <= t < T("t1907") + 0.2:
        _flag(out, t, T("tebing2"), "france", (101.55, 18.95), 48)
    if T("t1907") - 0.2 <= t < T("t1909") + 0.2:
        k = popk(t, T("angkor") - 0.15)
        if k > 0.01: out.append(dict(type="angkor", lon=ANGKOR[0], lat=ANGKOR[1], px=60 * k))
        _flag(out, t, T("battambang"), "france", (103.0, 13.6), 46)
    if T("t1909") - 0.2 <= t < T("sebagai") + 0.2:
        _flag(out, t, T("diserahkan"), "uk", geo.ALOR_SETAR, 52); _flag(out, t, T("diserahkan") + 0.12, "uk", geo.KOTA_BHARU, 52)
    if T("sebagai") - 0.2 <= t < T("patani") + 0.2:
        u = 0.05 + 0.85 * ramp(t, T("siam4"), T("patani") - T("siam4") + 0.2)
        a = path_point(RAIL, u); b = path_point(RAIL, min(1, u + 0.02))
        yaw = math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))
        k = popk(t, T("siam4") - 0.3)
        if k > 0.01: out.append(dict(type="train", lon=a[0], lat=a[1], px=24 * k, abs_yaw=yaw - 90, cars=2))
    if T("patani") - 0.2 <= t < T("lebih") + 0.2:
        _flag(out, t, T("kekal"), "siam", (geo.PATANI[0] + 0.25, geo.PATANI[1] + 0.05), 54)
    if T("lebih") - 0.2 <= t < T("dan6") + 0.2:
        _flag(out, t, T("bangkok2") - 0.1, "siam", B, 60)
    if t >= T("dan6"):
        _flag(out, t, T("kedah2"), "malaysia", (101.9, 5.4), 60)
        _flag(out, t, T("thailand2") - 0.1, "thailand", (101.0, 6.75), 56)
    return out

def sfx_events():
    ev = [("pop", T("thai0") + 0.6), ("boom", T("tak1")), ("thud", T("lepaskan"))]
    t0, t1 = T("hampir") - 0.2, T("hampir") + 0.8
    ev += [("tick", t0 + (t1 - t0) * k / 10) for k in range(10)]
    ev += [("boom", T("sebahagian")), ("boom", T("t1893")), ("thud", T("rempuh")), ("thud", T("muara") + 0.3), ("boom", T("meriam")),
           ("pop", T("raja")), ("boom", T("timur")), ("pop", T("laos")), ("pop", T("british1")), ("pop", T("perancis2")),
           ("chime", T("lembah")), ("boom", T("penampan")), ("thud", T("t1904")), ("boom", T("tebing2")), ("thud", T("t1907")),
           ("boom", T("battambang")), ("chime", T("angkor")), ("boom", T("t1909"))]
    ev += [("pop", T(k)) for k in ("kedah1", "perlis", "kelantan1", "terengganu")]
    ev += [("boom", T("diserahkan")), ("coin", T("pinjaman")), ("pop", T("patani"))]
    t0, t1 = T("lebih") - 0.1, T("terlepas") + 0.1
    ev += [("tick", t0 + (t1 - t0) * k / 12) for k in range(12)]
    ev += [("boom", T("terlepas")), ("boom", T("jatuh")), ("chime", T("jatuh") + 0.1), ("pop", T("kedah2")), ("boom", T("perjanjian")),
           ("chime", T("thailand2"))]
    return ev

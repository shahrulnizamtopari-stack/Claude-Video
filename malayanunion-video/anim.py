"""anim.py - "Malayan Union: 9 Raja hilang kuasa" as a function of time. Every shot, colour, label, card, prop is keyed on ws()."""
import math
import numpy as np
import skia
import render as R
from render import Cam, GOLD, RED, CREAM, SOFTRED
from align import ws

KUL = (101.69, 3.14); KGB = (101.705, 3.165); JB = (103.751, 1.457); SIN = (103.82, 1.35)
PENANG = (100.33, 5.40); MELAKA = (102.25, 2.20)
AMBER = (236, 190, 90); CREAMA = (240, 226, 196); REDA = (226, 92, 80)
UNION = (196, 70, 92); GREY = (128, 126, 122)

# the nine Malay states: mask, crown position, label position
STATES = [("perlis", (100.22, 6.47)), ("kedah", (100.62, 5.95)), ("perak", (101.05, 4.65)), ("kelantan", (102.0, 5.35)),
          ("terengganu", (102.95, 5.05)), ("pahang", (102.65, 3.75)), ("selangor", (101.4, 3.35)),
          ("nsembilan", (102.1, 2.8)), ("johor", (103.35, 1.98))]
NAMES = {"perlis": "Perlis", "kedah": "Kedah", "perak": "Perak", "kelantan": "Kelantan", "terengganu": "Terengganu",
         "pahang": "Pahang", "selangor": "Selangor", "nsembilan": "N. Sembilan", "johor": "Johor"}
# signing order shown on the map is only a fan out from Johor (no claim about the real order)
SIGN = ["johor", "nsembilan", "pahang", "selangor", "terengganu", "perak", "kelantan", "kedah", "perlis"]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def smoother(u): u = clamp(u); return u * u * u * (u * (u * 6 - 15) + 10)
def ease_out(u): u = clamp(u); return 1 - (1 - u) ** 3
def back(u):
    u = clamp(u); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2
def ramp(t, t0, d=0.5): return smoother((t - t0) / d)
def popk(t, t0, d=0.4): return back((t - t0) / d) if t >= t0 else 0.0

_T = {}
def T(name):
    """named key times (word starts) used everywhere"""
    if not _T:
        _T.update(
            tahun=ws("Tahun"), sembilan2=ws("sembilan", 2), raja1=ws("Raja"), hilang=ws("hilang"), bukan=ws("Bukan"), perang=ws("perang"),
            tapi1=ws("Tapi"), sehelai=ws("sehelai"), kertas=ws("kertas"),
            oktober=ws("Oktober"), wakil=ws("Wakil"), british1=ws("British"), harold=ws("Harold"), datang=ws("datang"), johor1=ws("Johor"),
            dalam=ws("Dalam"), dua1=ws("dua"), bulan1_e=ws("bulan", end=True), kumpul=ws("kumpul"), raja2=ws("Raja", 2),
            ada=ws("Ada"), tekanan=ws("tekanan"), tandatangan2=ws("tandatangan", 2), atau=ws("atau"), disiasat=ws("disiasat"), jepun=ws("Jepun"),
            satu1=ws("Satu"), april=ws("April"), malayan1=ws("Malayan"), lahir=ws("lahir"), negeri=ws("Sembilan", 6), pulau=ws("Pulau"),
            melaka=ws("Melaka"), disatukan=ws("disatukan"), kuasa2=ws("Kuasa", 2), mahkota=ws("Mahkota"), british2=ws("British", 2),
            tinggal=ws("tinggal"), agama=ws("agama"), adat=ws("adat"),
            tapi2=ws("Tapi", 2), rakyat=ws("rakyat"), sebulan=ws("Sebulan"), empat41=ws("empat", 4), persatuan=ws("persatuan"),
            berhimpun=ws("berhimpun"), kampung=ws("Kampung"), hari=ws("Hari"), gabenor=ws("Gabenor"), dilantik=ws("dilantik"),
            raja5=ws("Raja", 5), boikot=ws("boikot"), orang=ws("Orang"), ikat=ws("ikat"), putih=ws("putih"), berkabung=ws("berkabung"),
            berkabung_e=ws("berkabung", end=True),
            sebelas=ws("Sebelas"), amno=ws("Amno"), johor2=ws("Johor", 2), bahru=ws("Bahru"),
            british_akhir=ws("British", 4), mengalah=ws("mengalah"), satu3=ws("Satu", 3), februari=ws("Februari"), malayan2=ws("Malayan", 2),
            dibubarkan=ws("dibubarkan"), diganti=ws("diganti"), persekutuan=ws("Persekutuan"), kedudukan=ws("Kedudukan"),
            dikembalikan=ws("dikembalikan"),
            dua_end=ws("Dua", 2), saja=ws("saja"), saja_e=ws("saja", end=True), bantahan=ws("bantahan"), itulah=ws("itulah"), jalan=ws("jalan"),
            merdeka=ws("Merdeka"), bermula=ws("bermula"), sembilan8=ws("Sembilan", 8), s1957=ws("sembilan", 9), tujuh_e=ws("tujuh", end=True))
        _T["end"] = _T["tujuh_e"] + 1.7
    return _T[name]

def PULSES():
    return [(T("oktober"), T("satu1") - 0.2, 92, 0.7), (T("tapi2"), T("bahru") + 0.6, 100, 0.8), (T("british_akhir"), T("kedudukan"), 96, 0.7)]

# ------------------------------------------------------------------ cameras: (lon, lat, width km, tilt, heading)
def shots():
    return [
        dict(t=0.0, keys=[(0.0, (102.0, 4.6, 1150, 12, -10)), (T("raja1"), (102.1, 3.8, 780, 22, -3)),
                          (T("hilang"), (102.15, 3.7, 720, 25, 2)), (T("kertas"), (102.3, 3.6, 650, 28, 6)),
                          (T("oktober") - 0.1, (102.3, 3.6, 630, 29, 7))]),
        dict(t=T("oktober"), keys=[(T("oktober"), (103.4, 2.0, 330, 34, -8)), (T("johor1"), (103.45, 1.92, 250, 39, 0)),
                                   (T("kumpul") - 0.1, (103.4, 1.98, 270, 38, 4))]),
        dict(t=T("kumpul"), keys=[(T("kumpul"), (102.1, 3.6, 760, 24, -4)), (T("ada"), (102.1, 3.75, 700, 26, 1)),
                                  (T("satu1") - 0.1, (102.15, 3.8, 670, 27, 4))]),
        dict(t=T("satu1"), keys=[(T("satu1"), (102.0, 3.65, 760, 22, 6)), (T("lahir"), (102.05, 3.6, 720, 24, 1)),
                                 (T("kuasa2"), (102.1, 3.6, 670, 26, -3)), (T("tapi2") - 0.1, (102.15, 3.6, 640, 28, -6))]),
        dict(t=T("tapi2"), keys=[(T("tapi2"), (101.78, 3.3, 300, 34, 8)), (T("sebulan"), (101.71, 3.19, 140, 41, 3)),
                                 (T("hari"), (101.70, 3.17, 125, 43, -1)), (T("orang"), (101.705, 3.17, 112, 45, -5)),
                                 (T("sebelas") - 0.1, (101.705, 3.175, 106, 46, -8))]),
        dict(t=T("sebelas"), keys=[(T("sebelas"), (103.74, 1.5, 160, 41, -6)), (T("amno"), (103.74, 1.52, 130, 44, 0)),
                                   (T("johor2") + 0.2, (103.6, 1.85, 330, 37, 3)), (T("british_akhir") - 0.1, (103.0, 2.6, 600, 30, 5))]),
        dict(t=T("british_akhir"), keys=[(T("british_akhir"), (102.1, 3.7, 720, 24, 2)), (T("februari"), (102.1, 3.68, 690, 25, -2)),
                                         (T("persekutuan"), (102.1, 3.62, 660, 26, -4)), (T("dua_end") - 0.1, (102.1, 3.6, 640, 27, -6))]),
        dict(t=T("dua_end"), keys=[(T("dua_end"), (102.15, 3.6, 660, 26, 4)), (T("merdeka"), (102.2, 3.62, 760, 23, 0)),
                                   (T("end"), (102.3, 3.7, 880, 20, -6))]),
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
    return [T(k) for k in ("hilang", "kertas", "johor1", "tekanan", "lahir", "disatukan", "mahkota", "boikot", "putih",
                           "amno", "mengalah", "dibubarkan", "persekutuan", "dua_end", "merdeka", "s1957")]

def camera(t, W, H):
    lon, lat, w, tilt, hd = cam_params(t)
    for ti in impacts():
        d = t - ti
        if 0 <= d < 0.8:
            e = math.exp(-d * 7)
            w *= 1 - 0.07 * math.sin(min(d, 0.12) / 0.12 * math.pi / 2) * e
            hd += 1.1 * math.sin(d * 55) * e
            lat += w * 0.0011 * math.sin(d * 43) * e / 111 * 10
            tilt += 0.6 * math.sin(d * 37) * e
    return Cam(lon, lat, w, tilt, hd, W=W, H=H)

# ------------------------------------------------------------------ map state
def _mask(name, parts):
    if name not in R.MASK:
        R.MASK[name] = np.maximum.reduce([R.M[p] for p in parts])
    return name

def _union_amt(t):
    """how much of the British 'Union' colour lies over the peninsula"""
    close = _win(t, T("tapi2"), T("british_akhir"), 0.6, 0.6)
    return ramp(t, T("lahir") - 0.1, 0.7) * (1 - ramp(t, T("dibubarkan"), 0.9)) * (1 - 0.5 * close)

def map_state(t):
    nine = _mask("nine", [s for s, _ in STATES])
    L = []; waves = []; glow = None; lines = 1.0
    L.append(("malaya", CREAM, 0.32))
    # ---- hook: nine states gold, then they lose it
    if t < T("oktober") + 0.4:
        f = 1 - ramp(t, T("oktober") - 0.2, 0.5)
        for i, (s, ll) in enumerate(STATES):
            t0 = T("sembilan2") + 0.09 * i
            if t >= t0:
                waves.append((s, GOLD, ll, 260 * ease_out((t - t0) / 0.6), 0.75 * f * (1 - ramp(t, T("hilang"), 0.5))))
        g = ramp(t, T("hilang"), 0.5)
        L.append((nine, GREY, 0.5 * g * f))
        if t < T("hilang"):
            glow = (nine, (255, 200, 60), 0.9 * ramp(t, T("sembilan2"), 0.6))
        else:
            fl = math.exp(-(t - T("hilang")) * 4)
            glow = (nine, (255, 120, 80), f * (0.5 + 1.2 * fl))
    # ---- Okt 1945: MacMichael in Johor, then the nine sign one by one
    if T("oktober") - 0.2 <= t < T("satu1") + 0.4:
        a = ramp(t, T("oktober") - 0.2, 0.5) * (1 - ramp(t, T("satu1") - 0.1, 0.5))
        L.append((nine, GOLD, 0.30 * a * (0.55 + 0.45 * ramp(t, T("kumpul"), 0.5))))
        if t < T("kumpul"):
            fl = math.exp(-(t - T("johor1")) * 3) if t >= T("johor1") else 0
            L.append(("johor", (255, 236, 180), (0.18 + 0.25 * fl) * a * ramp(t, T("johor1") - 0.2, 0.4)))
            glow = ("johor", (255, 220, 150), a * ramp(t, T("johor1") - 0.2, 0.4) * (0.8 + fl))
        for i, s in enumerate(SIGN):
            t0 = _sign_t(i)
            if t >= t0:
                L.append((s, GREY, 0.55 * a * ramp(t, t0, 0.3)))
        if t >= T("ada"):
            glow = (nine, (235, 90, 70), a * (0.6 + 0.9 * math.exp(-max(0, t - T("tekanan")) * 2.5) * (t >= T("tekanan"))))
    # ---- 1 April 1946: Malayan Union
    if t >= T("satu1") - 0.2:
        a = ramp(t, T("satu1") - 0.2, 0.5)
        u = _union_amt(t)
        L.append((nine, GREY, 0.45 * a * (1 - ramp(t, T("johor2"), 0.8))))
        if t >= T("lahir") - 0.1 and t < T("dibubarkan") + 1.0:
            r = 900 * ease_out((t - T("lahir") + 0.1) / 1.1)
            waves.append(("malaya", UNION, KUL, r, 0.62 * u))
        lines = 1 - ramp(t, T("disatukan") - 0.1, 0.6) * (1 - ramp(t, T("persekutuan"), 0.8))
        if T("negeri") <= t < T("pulau"):
            for i, (s, _) in enumerate(STATES):
                k = math.exp(-max(0, t - (T("negeri") + 0.05 * i)) * 5) if t >= T("negeri") + 0.05 * i else 0
                L.append((s, (255, 240, 220), 0.45 * k))
        for nm, t0 in (("penang", T("pulau")), ("melaka", T("melaka"))):
            if t >= t0:
                k = math.exp(-(t - t0) * 2.5)
                L.append((nm, (255, 240, 220), 0.6 * k))
        if T("disatukan") - 0.1 <= t < T("tapi2") + 0.3:
            fl = math.exp(-(t - T("disatukan")) * 2.5) if t >= T("disatukan") else 0
            glow = ("malaya", (255, 150, 160), u * (0.7 + 1.3 * fl))
        # crack at "mengalah", then gold returns
        if t >= T("johor2"):
            k = ramp(t, T("johor2"), 0.6) * (1 - ramp(t, T("british_akhir"), 0.6))
            waves.append(("malaya", GOLD, JB, 1000 * ease_out((t - T("johor2")) / 1.6), 0.45 * k))
        if t >= T("diganti") - 0.1:
            k = ramp(t, T("diganti") - 0.1, 0.6)
            waves.append(("malaya", GOLD, KUL, 900 * ease_out((t - T("diganti") + 0.1) / 1.2), 0.55 * k))
        if t >= T("persekutuan"):
            fl = math.exp(-(t - T("persekutuan")) * 2.0)
            glow = ("malaya", (255, 205, 70), 0.9 + 1.2 * fl)
        if t >= T("kedudukan"):
            for i, (s, ll) in enumerate(STATES):
                t0 = T("kedudukan") + 0.12 * i
                if t >= t0:
                    waves.append((s, GOLD, ll, 260 * ease_out((t - t0) / 0.6), 0.6))
            fl = math.exp(-(t - T("dikembalikan")) * 2.0) if t >= T("dikembalikan") else 0
            glow = (nine, (255, 205, 70), 1.0 + 1.2 * fl)
        if t >= T("merdeka"):
            fl = math.exp(-(t - T("merdeka")) * 1.6)
            glow = ("malaya", (255, 205, 70), 1.0 + 1.0 * fl + 0.8 * math.exp(-max(0, t - T("s1957")) * 1.6) * (t >= T("s1957")))
    return dict(layers=L, waves=waves, glow=glow, empire_ghost=0.0, river_glow=(), state_lines=lines)

def _sign_t(i):
    t0, t1 = T("kumpul") + 0.1, T("ada") - 0.1
    return t0 + (t1 - t0) * i / (len(SIGN) - 1)

# ------------------------------------------------------------------ years
YEARS = None
def year_at(t):
    global YEARS
    if YEARS is None:
        YEARS = [(0.0, "1946", 1946.25), (T("oktober"), "Okt 1945", 1945.8), (T("satu1"), "1.4.1946", 1946.25),
                 (T("sebulan"), "1.3.1946", 1946.17), (T("hari"), "1.4.1946", 1946.25), (T("sebelas"), "11.5.1946", 1946.36),
                 (T("satu3"), "1.2.1948", 1948.08), (T("dua_end"), "1946–1948", 1948.08), (T("s1957"), "1957", 1957.66)]
    prev = cur = YEARS[0]
    for y in YEARS:
        if y[0] <= t: prev, cur = cur, y
    k = ramp(t, cur[0], 0.7)
    return cur[1], prev[1], ramp(t, cur[0], 0.35), prev[2] + (cur[2] - prev[2]) * k

def era(t):
    fl = 0.0
    for tt in (T("oktober"), T("satu1"), T("satu3"), T("s1957")):
        d = t - tt
        if 0 <= d < 0.35: fl = max(fl, (1 - d / 0.35) ** 2 * 0.7)
    return 0.85, fl

# ------------------------------------------------------------------ names on the ground (perspective)
def _win(t, a, b, fi=0.45, fo=0.35):
    return ramp(t, a, fi) * (1 - ramp(t, b - fo, fo))

GLAB = {"perlis": (100.2, 6.62), "kedah": (100.72, 5.72), "perak": (101.0, 4.95), "kelantan": (102.05, 5.6),
        "terengganu": (102.95, 5.3), "pahang": (102.75, 3.55), "selangor": (101.35, 3.05), "nsembilan": (102.2, 2.62), "johor": (103.3, 1.8)}

def ground(img, cam, t):
    wkm = cam.km_per_px * cam.W
    G = R.ground_text
    def wide(img, w, states=1.0):
        img = G(img, cam, "Selat Melaka", 99.6, 3.6, wkm * 0.03, 0.62 * w, serif=True, track=0.05)
        img = G(img, cam, "Laut China Selatan", 104.6, 5.6, wkm * 0.032, 0.62 * w, serif=True, track=0.05)
        img = G(img, cam, "Sumatera", 100.2, 0.8, wkm * 0.032, 0.55 * w)
        img = G(img, cam, "Thailand", 101.4, 7.3, wkm * 0.032, 0.55 * w)
        if states > 0.01:
            for s, (lo, la) in GLAB.items():
                img = G(img, cam, NAMES[s], lo, la, wkm * 0.02, 0.85 * w * states, track=0.12)
        return img
    w = _win(t, 0.3, T("oktober") + 0.3)
    if w > 0: img = wide(img, w)
    w = _win(t, T("oktober"), T("kumpul") + 0.3)
    if w > 0:
        img = G(img, cam, "Johor", 103.2, 2.25, wkm * 0.06, 0.85 * w)
        img = G(img, cam, "Selat Melaka", 102.3, 1.75, wkm * 0.035, 0.6 * w, serif=True, track=0.05)
    w = _win(t, T("kumpul"), T("tapi2") + 0.3)
    if w > 0:
        img = wide(img, w, states=1 - ramp(t, T("disatukan") - 0.1, 0.6))
    w = _win(t, T("tapi2"), T("sebelas") + 0.3)
    if w > 0:
        img = G(img, cam, "Kuala Lumpur", 101.66, 3.115, wkm * 0.05, 0.75 * w)
        img = G(img, cam, "Sungai Klang", 101.64, 3.06, wkm * 0.025, 0.55 * w, serif=True, track=0.05)
    w = _win(t, T("sebelas"), T("british_akhir") + 0.3)
    if w > 0:
        img = G(img, cam, "Selat Johor", 103.68, 1.42, wkm * 0.04, 0.7 * w, serif=True, track=0.05)
        img = G(img, cam, "Singapura", 103.82, 1.31, wkm * 0.04, 0.55 * w)
    w = ramp(t, T("british_akhir") - 0.2, 0.5)
    if w > 0:
        img = wide(img, w, states=ramp(t, T("persekutuan"), 0.8))
    return img

# ------------------------------------------------------------------ overlays (sharp, after blur)
def _crack(o, cam, a, b, k, seed=3, color=(255, 120, 70)):
    """a jagged glowing crack from lon/lat a to b, revealed by k"""
    if k <= 0.01: return
    rng = np.random.default_rng(seed)
    n = 16
    pts = []
    for i in range(n + 1):
        u = i / n
        lon = a[0] + (b[0] - a[0]) * u; lat = a[1] + (b[1] - a[1]) * u
        if 0 < i < n:
            off = (rng.random() - 0.5) * 0.3
            lon += off * (b[1] - a[1]) / 3; lat -= off * (b[0] - a[0]) / 3
        x, y = cam.ll(lon, lat)
        if x is None: return
        pts.append((x, y))
    m = k * n
    p = skia.Path(); p.moveTo(*pts[0])
    for i in range(1, n + 1):
        if i <= m: p.lineTo(*pts[i])
        else:
            f = m - (i - 1)
            if f > 0: p.lineTo(pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f)
            break
    o.c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=10, StrokeJoin=skia.Paint.kRound_Join,
                               Color=skia.Color(*color, 170), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6)))
    o.c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3.5, StrokeJoin=skia.Paint.kRound_Join, Color=skia.Color(*color, 255)))
    o.c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.4, StrokeJoin=skia.Paint.kRound_Join,
                               Color=skia.Color(255, 244, 225, 250)))

def _arc(o, cam, a, b, k, color=(240, 226, 196), alpha=1.0):
    """dashed curved line a -> b (lon/lat), drawn up to k, with a dot at the head"""
    if k <= 0.01 or alpha <= 0.01: return
    pa, pb = cam.ll(*a), cam.ll(*b)
    if pa[0] is None or pb[0] is None: return
    mx, my = (pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2 - 0.22 * math.hypot(pb[0] - pa[0], pb[1] - pa[1])
    N = 40; P = []
    for i in range(int(N * k) + 1):
        u = i / N
        P.append(((1 - u) ** 2 * pa[0] + 2 * (1 - u) * u * mx + u * u * pb[0], (1 - u) ** 2 * pa[1] + 2 * (1 - u) * u * my + u * u * pb[1]))
    if len(P) < 2: return
    p = skia.Path(); p.moveTo(*P[0])
    for q in P[1:]: p.lineTo(*q)
    A = int(230 * alpha)
    o.c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.8, Color=skia.Color(*color, A),
                               PathEffect=skia.DashPathEffect.Make([5, 4], 0)))
    o.c.drawCircle(*P[-1], 2.6, skia.Paint(AntiAlias=True, Color=skia.Color(255, 250, 235, A)))

def _tick(o, x, y, k):
    """a small pen tick (signed) above a point"""
    if x is None or k <= 0.01: return
    s = 7 * min(1.0, k)
    o.c.saveLayerAlpha(None, int(255 * clamp(k)))
    o.c.drawCircle(x, y - 22, 8.5, skia.Paint(AntiAlias=True, Color=skia.Color(20, 18, 16, 190)))
    p = skia.Path(); p.moveTo(x - s * 0.6, y - 22); p.lineTo(x - s * 0.1, y - 22 + s * 0.5); p.lineTo(x + s * 0.7, y - 22 - s * 0.6)
    o.c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.8, StrokeCap=skia.Paint.kRound_Cap,
                               StrokeJoin=skia.Paint.kRound_Join, Color=skia.Color(255, 236, 190)))
    o.c.restore()

def overlays(o, cam, t, events):
    P = lambda ll: cam.ll(*ll)
    def fade(t0, d=0.35): return ramp(t, t0, d)
    # ---- hook
    w = _win(t, 0.0, T("oktober") + 0.2, 0.2, 0.3)
    if w > 0:
        if t >= T("sembilan2") - 0.1:
            R.stat_card(o, cam.W / 2, 128, "9", "Raja Melayu · hilang kuasa" if t >= T("hilang") else "Raja Melayu",
                        k=fade(T("sembilan2") - 0.1, 0.3) * w * (1 - ramp(t, T("tapi1"), 0.3)), w=200)
        if t >= T("tapi1"):
            R.stat_card(o, cam.W / 2, 128, "Kertas", "bukan perang", k=fade(T("sehelai") - 0.2, 0.3) * w, w=200)
    # ---- MacMichael in Johor
    w = _win(t, T("oktober"), T("kumpul"), 0.3, 0.25)
    if w > 0:
        R.stat_card(o, cam.W / 2, 128, "MacMichael", "Sir Harold · wakil British", k=fade(T("harold") - 0.2, 0.3) * w * (1 - ramp(t, T("dalam"), 0.3)), w=246)
        if t >= T("dalam"):
            R.stat_card(o, cam.W / 2, 128, "2 bulan", "Okt – Dis 1945 · 9 tandatangan", k=fade(T("dalam"), 0.3) * w, w=236)
        x, y = P(JB)
        R.place_label(o, x, y, "Johor Bahru", scale=fade(T("johor1") - 0.2) * w, accent=AMBER)
        if t >= T("johor1"): R.ripple(o, x, y, (t - T("johor1")) * 0.8, color=(255, 226, 160))
    # ---- the nine signatures, then the pressure
    w = _win(t, T("kumpul"), T("satu1") + 0.2, 0.3, 0.3)
    if w > 0:
        crowns = dict(STATES)
        for i, s in enumerate(SIGN):
            t0 = _sign_t(i)
            k = ramp(t, t0 - 0.45, 0.45)
            _arc(o, cam, (103.55, 1.75), crowns[s], k, alpha=w * (1 - ramp(t, T("ada"), 0.5)) if s != "johor" else 0)
            x, y = P(crowns[s])
            _tick(o, x, y, popk(t, t0) * w * (1 - ramp(t, T("ada") + 0.3, 0.4)))
        if t < T("ada"):
            n = sum(1 for i in range(len(SIGN)) if t >= _sign_t(i))
            R.stat_card(o, cam.W / 2, 128, f"{n}/9", "tandatangan Raja", k=fade(T("kumpul") + 0.05, 0.3) * w * (1 - ramp(t, T("ada") - 0.1, 0.25)), w=200)
        else:
            R.stat_card(o, cam.W / 2, 128, "Tekanan", "tandatangan, atau disiasat", k=fade(T("ada"), 0.3) * w, w=236)
            if t >= T("disiasat"):
                R.stat_card(o, cam.W / 2, 220, "Jepun", "siasatan kerjasama zaman perang", k=fade(T("jepun") - 0.3, 0.3) * w, w=236, h=74)
    # ---- Malayan Union
    w = _win(t, T("satu1"), T("tapi2"), 0.3, 0.25)
    if w > 0:
        if t < T("kuasa2"):
            R.stat_card(o, cam.W / 2, 128, "Malayan Union", "1 April 1946", k=fade(T("malayan1") - 0.2, 0.3) * w * (1 - ramp(t, T("kuasa2") - 0.2, 0.2)), w=280)
        elif t < T("tinggal"):
            R.stat_card(o, cam.W / 2, 128, "Mahkota British", "kuasa Raja-raja diserah", k=fade(T("mahkota") - 0.2, 0.3) * w * (1 - ramp(t, T("tinggal") - 0.2, 0.2)), w=290)
        else:
            R.stat_card(o, cam.W / 2, 128, "Agama & adat", "yang tinggal pada Raja", k=fade(T("tinggal"), 0.3) * w, w=270)
        lw = 1 - ramp(t, T("kuasa2") - 0.2, 0.3)
        R.place_label(o, *P(PENANG), "Pulau Pinang", scale=fade(T("pulau")) * w * lw, accent=(255, 170, 180))
        R.place_label(o, *P(MELAKA), "Melaka", scale=fade(T("melaka")) * w * lw, accent=(255, 170, 180))
        R.place_label(o, *P(SIN), "Singapura · koloni berasingan", scale=fade(T("disatukan") + 0.2) * w, accent=CREAMA, size=9)
        for ll, t0 in ((PENANG, T("pulau")), (MELAKA, T("melaka"))):
            if t >= t0: R.ripple(o, *P(ll), (t - t0) * 0.8, color=(255, 200, 210))
    # ---- protest in Kuala Lumpur
    w = _win(t, T("tapi2"), T("sebelas"), 0.3, 0.25)
    if w > 0:
        x, y = P(KGB)
        R.place_label(o, x, y, "Kampung Baru", scale=fade(T("sebulan")) * w, accent=AMBER)
        if t >= T("berhimpun"): R.ripple(o, x, y, (t - T("berhimpun")) * 0.8, color=(255, 226, 160))
        if t < T("hari"):
            n = 41 * ease_out((t - T("empat41")) / max(0.3, T("persatuan") - T("empat41") + 0.3))
            R.stat_card(o, cam.W / 2, 128, f"{int(round(max(0, n)))}", "persatuan Melayu · Kongres", k=fade(T("empat41") - 0.15, 0.3) * w * (1 - ramp(t, T("hari") - 0.15, 0.2)), w=220)
        elif t < T("orang"):
            R.stat_card(o, cam.W / 2, 128, "Boikot", "Raja-raja tak hadir · pelantikan Gabenor", k=fade(T("raja5") - 0.1, 0.3) * w * (1 - ramp(t, T("orang") - 0.15, 0.2)), w=262)
        else:
            R.stat_card(o, cam.W / 2, 128, "Kain putih", "tanda berkabung", k=fade(T("ikat"), 0.3) * w, w=230)
    # ---- UMNO in Johor Bahru
    w = _win(t, T("sebelas"), T("british_akhir"), 0.3, 0.25)
    if w > 0:
        x, y = P(JB)
        R.place_label(o, x, y, "Istana Besar · Johor Bahru", scale=fade(T("amno") - 0.2) * w, accent=AMBER, size=10)
        if t >= T("amno"): R.ripple(o, x, y, (t - T("amno")) * 0.7, color=(255, 226, 160))
        R.stat_card(o, cam.W / 2, 128, "UMNO", "ditubuhkan · 11 Mei 1946", k=fade(T("amno") - 0.2, 0.3) * w, w=220)
    # ---- the British give way
    w = _win(t, T("british_akhir"), T("dua_end"), 0.3, 0.25)
    if w > 0:
        _crack(o, cam, (100.35, 6.2), (103.6, 1.6), ramp(t, T("mengalah") - 0.1, 0.6) * w * (1 - ramp(t, T("dibubarkan") + 0.2, 0.5)), color=(240, 90, 90))
        _crack(o, cam, (102.4, 5.6), (101.4, 2.9), ramp(t, T("mengalah") + 0.15, 0.6) * w * (1 - ramp(t, T("dibubarkan") + 0.2, 0.5)), seed=8, color=(240, 90, 90))
        if t < T("diganti"):
            R.stat_card(o, cam.W / 2, 128, "Dibubarkan", "Malayan Union", k=fade(T("malayan2") - 0.1, 0.3) * w * (1 - ramp(t, T("diganti") - 0.1, 0.2)), w=250)
        else:
            R.stat_card(o, cam.W / 2, 128, "Persekutuan", "Tanah Melayu · 1 Feb 1948", k=fade(T("diganti"), 0.3) * w, w=262)
    # ---- ending
    w = ramp(t, T("dua_end") - 0.2, 0.4)
    if w > 0:
        if t < T("s1957") - 0.1:
            n = 22 * ease_out((t - T("dua_end")) / max(0.3, T("saja_e") - T("dua_end")))
            R.stat_card(o, cam.W / 2, 128, f"{int(round(max(0, n)))}", "bulan · Malayan Union", k=w * (1 - ramp(t, T("s1957") - 0.3, 0.25)), w=210)
        else:
            R.stat_card(o, cam.W / 2, 128, "Merdeka", "31 Ogos 1957", k=fade(T("s1957") - 0.1, 0.3), w=230)
        R.place_label(o, *P(KUL), "Kuala Lumpur", scale=fade(T("merdeka") - 0.2, 0.4), accent=AMBER)
    cur, prev, k, dot = year_at(t)
    R.year_title(o, cur, prev=prev, k=k)
    R.timeline2(o, dot, y0=1944, y1=1958, ticks=(1945, 1948, 1951, 1954, 1957))

# ------------------------------------------------------------------ 3D props
def _drop(t, t0, h=160):
    d = t - t0
    return max(0.0, 1 - ease_out(d / 0.45)) * h + abs(math.sin(d * 14)) * 10 * math.exp(-d * 5) if d >= 0 else h

def _crowns(t, px, lit, glow=0.0, t_in=None, stagger=0.0, spin=0.0):
    out = []
    for i, (s, (lo, la)) in enumerate(STATES):
        k = popk(t, t_in + stagger * i) if t_in is not None else 1.0
        if k > 0.01:
            L = lit[s] if isinstance(lit, dict) else lit
            out.append(dict(type="crown", lon=lo, lat=la, px=px * k, lit=L, glow=glow, spin=spin))
    return out

def props(t):
    out = []
    # hook: nine gold crowns, they go grey on "hilang"; a sheet of paper drops on "kertas"
    if t < T("oktober") + 0.2:
        g = 1 - ramp(t, T("hilang"), 0.5)
        out += _crowns(t, 30, g, glow=g, t_in=T("sembilan2"), stagger=0.09)
        k = popk(t, T("kertas") - 0.15)
        if k > 0.01: out.append(dict(type="treaty", lon=102.35, lat=3.9, px=64 * k, z_km=_drop(t, T("kertas") - 0.15, 160)))
    # MacMichael arrives in Johor
    if T("oktober") - 0.2 <= t < T("kumpul") + 0.3:
        k = popk(t, T("wakil") - 0.1)
        if k > 0.01:
            out.append(dict(type="person", char="british", pose="wave" if T("datang") < t < T("dalam") else "stand", lon=103.28, lat=2.02, px=86,
                            z_km=_drop(t, T("wakil") - 0.1, 70)))
            out.append(dict(type="flag", kind="uk", lon=103.02, lat=2.12, px=72 * k))
        k = popk(t, T("dalam"))
        if k > 0.01: out.append(dict(type="treaty", lon=103.62, lat=1.86, px=54 * k))
        out.append(dict(type="crown", lon=103.42, lat=1.78, px=50 * popk(t, T("johor1") - 0.1), lit=1.0, glow=0.6))
    # the nine sign, one by one their crowns go dull
    if T("kumpul") - 0.2 <= t < T("satu1") + 0.2:
        lit = {s: 1 - ramp(t, _sign_t(i), 0.35) for i, s in enumerate(SIGN)}
        out += _crowns(t, 30, lit, glow=0.3, t_in=T("kumpul") - 0.2, stagger=0.0)
        out.append(dict(type="person", char="british", pose="stand", lon=103.75, lat=2.35, px=50))
        out.append(dict(type="flag", kind="uk", lon=104.05, lat=2.55, px=46))
    # Malayan Union: Union Jack in KL, crowns shrink on "Mahkota British"
    if T("satu1") - 0.2 <= t < T("tapi2") + 0.3:
        k = popk(t, T("lahir") - 0.1)
        if k > 0.01: out.append(dict(type="flag", kind="uk", lon=101.75, lat=4.1, px=62 * k))
        sh = 1 - 0.45 * ramp(t, T("mahkota"), 0.6)
        out += _crowns(t, 30 * sh, 0.0)
    # Kampung Baru: Malays gather; they tie white bands on "ikat kain putih"
    if T("tapi2") - 0.2 <= t < T("sebelas") + 0.3:
        band = t >= T("ikat") + 0.1
        spots = [(101.672, 3.195, "rakyat1"), (101.735, 3.19, "rakyat2"), (101.705, 3.145, "rakyat3"), (101.655, 3.16, "rakyat4"),
                 (101.752, 3.158, "rakyat3"), (101.68, 3.128, "rakyat2"), (101.735, 3.128, "rakyat1")]
        spots = [(lo + 0.07, la + 0.045, ch) for lo, la, ch in spots]
        for i, (lo, la, ch) in enumerate(spots):
            t0 = T("berhimpun") - 0.3 + 0.07 * i
            k = popk(t, t0)
            if k > 0.01:
                q = dict(type="person", char=ch, pose="sad" if t >= T("berkabung") else ("wave" if T("rakyat") < t < T("hari") and i % 3 == 0 else "stand"),
                         lon=lo, lat=la, px=58 * k, z_km=_drop(t, t0, 6))
                if not band: q["hat"] = "songkok"
                out.append(q)
        k = popk(t, T("hari") - 0.1) * (1 - ramp(t, T("orang") - 0.1, 0.3))
        if k > 0.01: out.append(dict(type="flag", kind="uk", lon=101.64, lat=3.10, px=56 * k))
    # UMNO at Istana Besar, Johor Bahru
    if T("sebelas") - 0.2 <= t < T("british_akhir") + 0.3:
        for i, (lo, la, ch) in enumerate(((103.70, 1.50, "rakyat2"), (103.80, 1.495, "rakyat1"), (103.75, 1.535, "rakyat3"))):
            k = popk(t, T("amno") - 0.2 + 0.08 * i)
            if k > 0.01: out.append(dict(type="person", char=ch, pose="wave" if i == 1 else "stand", lon=lo, lat=la, px=58 * k))
    # the British give way; crowns light up again; Merdeka flag
    if t >= T("british_akhir") - 0.2:
        k = popk(t, T("british_akhir") - 0.1) * (1 - ramp(t, T("dibubarkan"), 0.4))
        if k > 0.01:
            out.append(dict(type="person", char="british", pose="sad" if t >= T("mengalah") else "stand", lon=103.6, lat=2.5, px=56 * k))
            out.append(dict(type="flag", kind="uk", lon=103.9, lat=2.7, px=50 * k, z_km=-40 * ramp(t, T("mengalah"), 1.2)))
        if t < T("kedudukan"):
            out += _crowns(t, 16.5, 0.0)
        else:
            lit = {s: ramp(t, T("kedudukan") + 0.12 * i, 0.35) for i, (s, _) in enumerate(STATES)}
            for i, (s, (lo, la)) in enumerate(STATES):
                t0 = T("kedudukan") + 0.12 * i
                k = 16.5 + (32 - 16.5) * back((t - t0) / 0.4) if t >= t0 else 16.5
                out.append(dict(type="crown", lon=lo, lat=la, px=k, lit=lit[s], glow=lit[s]))
        k = popk(t, T("merdeka") - 0.1)
        if k > 0.01: out.append(dict(type="flag", kind="malaya", lon=101.55, lat=3.0, px=78 * k))
    return [p for p in out if p["px"] > 0.5]

def sfx_events():
    ev = [("pop", T("sembilan2") + 0.09 * i) for i in range(9)]
    ev += [("thud", T("hilang")), ("boom", T("kertas") - 0.1)]
    ev += [("pop", T("wakil")), ("pop", T("harold")), ("chime", T("johor1")), ("pop", T("dalam"))]
    ev += [("tick", _sign_t(i)) for i in range(9)] + [("pop", _sign_t(i) + 0.02) for i in range(0, 9, 2)]
    ev += [("thud", T("tekanan")), ("thud", T("disiasat"))]
    ev += [("boom", T("lahir")), ("pop", T("pulau")), ("pop", T("melaka")), ("thud", T("disatukan")), ("thud", T("mahkota")), ("pop", T("tinggal"))]
    ev += [("pop", T("sebulan"))]
    t0, t1 = T("empat41"), T("persatuan") + 0.3
    ev += [("tick", t0 + (t1 - t0) * k / 10) for k in range(10)] + [("pop", T("berhimpun") - 0.3 + 0.07 * i) for i in range(0, 7, 2)]
    ev += [("thud", T("boikot")), ("chime", T("putih")), ("thud", T("berkabung"))]
    ev += [("pop", T("sebelas")), ("boom", T("amno")), ("chime", T("johor2"))]
    ev += [("thud", T("mengalah")), ("boom", T("dibubarkan")), ("chime", T("persekutuan"))]
    ev += [("pop", T("kedudukan") + 0.12 * i) for i in range(9)] + [("chime", T("dikembalikan"))]
    t0, t1 = T("dua_end"), T("saja_e")
    ev += [("tick", t0 + (t1 - t0) * k / 10) for k in range(10)]
    ev += [("boom", T("merdeka")), ("chime", T("merdeka") + 0.1), ("boom", T("s1957")), ("chime", T("s1957") + 0.15)]
    return ev

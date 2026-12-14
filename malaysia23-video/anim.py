"""anim.py - "Malaysia asal cuma hidup 23 bulan" as a function of time. Every shot, colour, label, card, prop is keyed on ws()."""
import math
import numpy as np
import skia
import render as R
from render import Cam, GOLD, RED, CREAM, SOFTRED
from align import ws

KUL = (101.69, 3.14); SIN = (103.82, 1.35); KCH = (110.35, 1.55); KK = (116.07, 5.98); BSB = (114.94, 4.89)
SERIA = (114.33, 4.60); JKT = (106.85, -6.2); LABIS = (103.02, 2.38); SULU = (121.0, 6.0); ZAM = (122.07, 6.92)
AMBER = (236, 190, 90); CREAMA = (240, 226, 196); REDA = (226, 92, 80)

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
            dua=ws("dua"), bulan_e=ws("bulan", end=True), lepas=ws("Lepas"), hilang=ws("hilang"), malaysia2=ws("Malaysia", 2),
            tahun=ws("Tahun"), british=ws("British"), rancangan=ws("Rancangannya"), satu2=ws("satu", 2), lima1=ws("lima"), wilayah1=ws("wilayah"),
            tapi1=ws("Tapi"), brunei=ws("Brunei"), tarik=ws("tarik"), antara=ws("Antara"), minyak=ws("minyak"), sultan=ws("Sultan"),
            enam_sep=ws("Enam", 2), september=ws("September"), malaya=ws("Malaya"), sg1=ws("Singapura"), sabah1=ws("Sabah"),
            sarawak=ws("Sarawak"), bergabung1=ws("bergabung"), lahirlah=ws("Lahirlah"), malaysia3=ws("Malaysia", 3),
            tapi2=ws("Tapi", 2), diserang=ws("diserang"), indonesia1=ws("Indonesia"), konfrontasi=ws("Konfrontasi"),
            filipina=ws("Filipina"), sabah2=ws("Sabah", 2), askar=ws("Askar"), payung=ws("payung"), mendarat=ws("mendarat"), johor=ws("Johor"),
            dalam=ws("Dalam"), kuala=ws("Kuala"), sg2=ws("Singapura", 2), bertelagah=ws("bertelagah"), ekonomi_e=ws("ekonomi", end=True),
            rusuhan=ws("rusuhan"), sg3=ws("Singapura", 3), tiga36=ws("Tiga", 4), terkorban=ws("terkorban"), terkorban_e=ws("terkorban", end=True),
            jun=ws("Jun"), tunku=ws("Tunku"), london=ws("London"), keputusan=ws("keputusan"), perit=ws("perit"),
            sg4=ws("Singapura", 4), keluar=ws("keluar"),
            ogos=ws("Ogos"), sembilan_ogos=ws("Sembilan", 4), parlimen=ws("Parlimen"), sebulat=ws("sebulat"), sg5=ws("Singapura", 5),
            lee=ws("Lee"), menangis=ws("menangis"), kamera=ws("kamera"), dia=ws("Dia", 2), berjuang=ws("berjuang"), penggabungan=ws("penggabungan"),
            lima3=ws("Lima", 3), dirancang=ws("dirancang"), empat=ws("Empat"), bergabung2=ws("bergabung", 2), tiga_end=ws("Tiga", 5),
            kekal=ws("kekal"), hari=ws("hari"), itulah=ws("Itulah"), malaysia4=ws("Malaysia", 4), kenal_e=ws("kenal", end=True))
        _T["end"] = _T["kenal_e"] + 1.3
    return _T[name]

def PULSES():
    return [(T("dua") - 0.2, T("tahun"), 100, 1.0), (T("tapi2"), T("johor") + 0.6, 92, 0.85), (T("dalam"), T("terkorban_e") + 0.4, 84, 0.75)]

# ------------------------------------------------------------------ cameras: (lon, lat, width km, tilt, heading)
WIDE = (109.0, 3.6, 2750, 22, 0)
def shots():
    return [
        dict(t=0.0, keys=[(0.0, (110.0, 5.5, 4600, 10, -14)), (T("dua") + 0.2, (109.4, 3.9, 2400, 22, -4)),
                          (T("hilang") + 0.1, (108.4, 3.3, 2150, 26, 4)), (T("tahun") - 0.1, (107.9, 3.1, 1950, 28, 8))]),
        dict(t=T("tahun"), keys=[(T("tahun"), (109.6, 3.9, 2350, 22, -8)), (T("lima1"), (109.4, 3.7, 2200, 25, 0)),
                                 (T("tapi1") - 0.1, (109.6, 3.7, 2100, 27, 6))]),
        dict(t=T("tapi1"), keys=[(T("tapi1"), (114.75, 4.7, 560, 36, -10)), (T("tarik") + 0.2, (114.75, 4.62, 420, 41, -3)),
                                 (T("minyak"), (114.6, 4.55, 330, 44, 4)), (T("enam_sep") - 0.1, (114.7, 4.55, 300, 45, 10))]),
        dict(t=T("enam_sep"), keys=[(T("enam_sep"), (109.4, 4.0, 2500, 20, 6)), (T("malaya"), (109.2, 3.8, 2300, 23, 2)),
                                    (T("lahirlah"), (109.1, 3.7, 2150, 25, -4)), (T("tapi2") - 0.1, (109.2, 3.6, 2050, 27, -8))]),
        dict(t=T("tapi2"), keys=[(T("tapi2"), (111.5, 1.2, 2700, 20, -6)), (T("filipina"), (113.0, 2.4, 2500, 22, 2)),
                                 (T("askar") - 0.05, (113.8, 3.2, 2300, 24, 6))]),
        dict(t=T("askar"), keys=[(T("askar"), (103.15, 2.2, 420, 38, -12)), (T("mendarat"), (103.05, 2.35, 260, 44, -4)),
                                 (T("dalam") - 0.1, (103.05, 2.4, 220, 46, 4))]),
        dict(t=T("dalam"), keys=[(T("dalam"), (102.9, 2.45, 640, 40, 14)), (T("bertelagah"), (102.85, 2.35, 560, 43, 8)),
                                 (T("rusuhan"), (103.4, 1.75, 360, 46, 0)), (T("jun") - 0.1, (103.45, 1.8, 330, 47, -6))]),
        dict(t=T("jun"), keys=[(T("jun"), (103.6, 4.6, 1200, 32, -10)), (T("keputusan"), (103.0, 4.7, 900, 36, -2)),
                               (T("sg4"), (103.4, 3.4, 760, 38, 4)), (T("ogos") - 0.1, (103.8, 1.6, 420, 42, 0))]),
        dict(t=T("ogos"), keys=[(T("ogos"), (103.82, 1.36, 150, 45, -6)), (T("lee"), (103.84, 1.36, 105, 48, 2)),
                                (T("lima3") - 0.1, (103.85, 1.38, 95, 49, 8))]),
        dict(t=T("lima3"), keys=[(T("lima3"), (108.9, 3.5, 2100, 23, 10)), (T("tiga_end"), (109.2, 3.7, 2250, 22, 0)),
                                 (T("end"), (109.6, 3.9, 2400, 21, -10))]),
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
    return [T(k) for k in ("dua", "hilang", "lima1", "tarik", "minyak", "lahirlah", "konfrontasi", "johor", "tiga36", "keluar", "ogos", "tiga_end")]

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
def _mask(name, parts):
    if name not in R.MASK:
        R.MASK[name] = np.maximum.reduce([R.M[p] for p in parts])
    return name

def map_state(t):
    m4 = _mask("m4", ("malaya", "singapura", "sabah", "sarawak"))
    m3 = _mask("m3", ("malaya", "sabah", "sarawak"))
    five = _mask("five", ("malaya", "singapura", "sabah", "sarawak", "brunei"))
    L = []; waves = []; glow = None
    th = T("hilang")
    # ---- hook: four gold, Singapore drops out
    if t < T("tahun") + 0.4:
        f = 1 - ramp(t, T("tahun") - 0.1, 0.5)
        r = 2400 * ease_out((t - 0.0) / 1.2)
        waves.append((m3, GOLD, KUL, r, 0.8 * f))
        sg_out = ramp(t, th, 0.45)
        L.append(("singapura", GOLD, 0.92 * (1 - sg_out) * f)); L.append(("singapura", CREAM, 0.9 * sg_out * f))
        L.append(("brunei", CREAM, 0.7 * f))
        fl = math.exp(-max(0, t - th) * 5) if t >= th else 0
        glow = (m3 if t >= th else m4, (255, 200, 60), f * (1 + 1.2 * fl))
    # ---- the British plan: five pieces, all cream
    if T("tahun") - 0.1 <= t < T("enam_sep") + 0.4:
        a = ramp(t, T("tahun") - 0.1, 0.5) * (1 - ramp(t, T("enam_sep") - 0.1, 0.5))
        L.append((five, CREAM, 0.6 * a))
        if t >= T("lima1"):
            glow = (five, (255, 236, 180), a * (0.8 + 0.8 * math.exp(-(t - T("lima1")) * 3)))
        if t >= T("tarik"):                                   # Brunei steps out
            k = ramp(t, T("tarik"), 0.5)
            glow = (m4, (255, 236, 180), a * 0.9)
            L.append(("brunei", (170, 160, 140), 0.55 * k * a))
            fl = math.exp(-(t - T("minyak")) * 2.5) if t >= T("minyak") else 0
            L.append(("brunei", (255, 214, 102), 0.6 * fl * a))
    # ---- 16 Sept 1963: four become gold one by one
    if T("enam_sep") - 0.2 <= t < T("lima3") + 0.5:
        a = ramp(t, T("enam_sep") - 0.2, 0.5) * (1 - ramp(t, T("lima3") - 0.1, 0.5))
        L.append((five, CREAM, 0.55 * a))
        for name, t0, ctr, rad in (("malaya", T("malaya"), KUL, 700), ("singapura", T("sg1"), SIN, 120),
                                   ("sabah", T("sabah1"), KK, 520), ("sarawak", T("sarawak"), KCH, 900)):
            if t >= t0:
                waves.append((name, GOLD, ctr, rad * ease_out((t - t0) / 0.7), 0.78 * a))
        if t >= T("lahirlah"):
            fl = math.exp(-(t - T("malaysia3")) * 2.5) if t >= T("malaysia3") else 0
            glow = (m4, (255, 200, 60), a * (1 + 1.4 * fl))
        # Konfrontasi: Indonesia red, Philippines soft red
        if t >= T("indonesia1"):
            waves.append(("indonesia", RED, JKT, 2600 * ease_out((t - T("indonesia1")) / 1.4), 0.62 * a * (1 - ramp(t, T("dalam") - 0.2, 0.8))))
        if t >= T("filipina"):
            waves.append(("filipina", SOFTRED, (121.0, 12.0), 1500 * ease_out((t - T("filipina")) / 1.2), 0.55 * a * (1 - ramp(t, T("dalam") - 0.2, 0.8))))
        # Singapore leaves on "keluar" / "Ogos"
        if t >= T("ogos") - 0.15:
            k = ramp(t, T("ogos") - 0.15, 0.6)
            L.append(("singapura", CREAM, 0.95 * k * a))
            glow = (m3, (255, 200, 60), a)
    # ---- ending: 5 -> 4 -> 3, then today's Malaysia
    if t >= T("lima3") - 0.2:
        a = ramp(t, T("lima3") - 0.2, 0.5)
        L.append((five, CREAM, 0.6 * a))
        if t < T("empat"):
            glow = (five, (255, 236, 180), a)
        else:
            if t >= T("empat"):
                waves.append((m4, GOLD, KUL, 2600 * ease_out((t - T("empat")) / 1.0), 0.9 * a * (1 - ramp(t, T("tiga_end"), 0.4))))
            if t >= T("tiga_end"):
                waves.append((m3, GOLD, KUL, 2600, 0.9 * a))
                L.append(("singapura", CREAM, 0.9 * a))
            fl = math.exp(-(t - T("malaysia4")) * 2.0) if t >= T("malaysia4") else 0
            glow = (m4 if t < T("tiga_end") else m3, (255, 200, 60), a * (1 + 1.2 * fl))
    return dict(layers=L, waves=waves, glow=glow, empire_ghost=0.0, river_glow=())

# ------------------------------------------------------------------ years
YEARS = None
def year_at(t):
    global YEARS
    if YEARS is None:
        YEARS = [(0.0, "1963–1965", 1964), (T("tahun"), "1963", 1963), (T("enam_sep"), "16.9.1963", 1963.7),
                 (T("askar"), "1964", 1964.7), (T("jun"), "Jun 1965", 1965.45), (T("ogos"), "9.8.1965", 1965.6),
                 (T("hari"), "Hari ini", 2026)]
    prev = cur = YEARS[0]
    for y in YEARS:
        if y[0] <= t: prev, cur = cur, y
    k = ramp(t, cur[0], 0.7)
    return cur[1], prev[1], ramp(t, cur[0], 0.35), prev[2] + (cur[2] - prev[2]) * k

def era(t):
    past = ramp(t, T("tahun") - 0.2, 0.35) * (1 - ramp(t, T("hari") - 0.1, 0.35))
    fl = 0.0
    for tt in (T("tahun") - 0.15, T("hari") - 0.1):
        d = t - tt
        if 0 <= d < 0.35: fl = max(fl, (1 - d / 0.35) ** 2)
    return past, fl

# ------------------------------------------------------------------ names on the ground (perspective)
def _win(t, a, b, fi=0.45, fo=0.35):
    return ramp(t, a, fi) * (1 - ramp(t, b - fo, fo))

def ground(img, cam, t):
    wkm = cam.km_per_px * cam.W
    G = R.ground_text
    def wide(img, w, sea=True, malaya=1.0):
        if sea:
            img = G(img, cam, "Laut China Selatan", 111.6, 8.3, wkm * 0.045, 0.72 * w, serif=True, track=0.06)
            img = G(img, cam, "Selat Melaka", 100.2, 3.3, wkm * 0.03, 0.65 * w, serif=True, track=0.05)
        img = G(img, cam, "Malaya", 102.3, 4.6, wkm * 0.045, 0.9 * w * malaya)
        img = G(img, cam, "Sarawak", 112.6, 2.05, wkm * 0.045, 0.9 * w)
        img = G(img, cam, "Sabah", 117.0, 5.25, wkm * 0.04, 0.9 * w)
        return img
    w = _win(t, 0.6, T("tahun") + 0.3)
    if w > 0: img = wide(img, w)
    w = _win(t, T("tahun"), T("tapi1") + 0.3)
    if w > 0: img = wide(img, w)
    w = _win(t, T("tapi1"), T("enam_sep") + 0.3)
    if w > 0:
        img = G(img, cam, "Laut China Selatan", 114.2, 5.6, wkm * 0.045, 0.7 * w, serif=True, track=0.05)
        img = G(img, cam, "Sarawak", 114.1, 3.7, wkm * 0.06, 0.85 * w)
        img = G(img, cam, "Sabah", 115.9, 5.05, wkm * 0.05, 0.85 * w)
    w = _win(t, T("enam_sep"), T("tapi2") + 0.3)
    if w > 0: img = wide(img, ramp(t, T("malaya"), 0.5) * w)
    w = _win(t, T("tapi2"), T("askar") + 0.3)
    if w > 0:
        img = wide(img, w, sea=False)
        img = G(img, cam, "Indonesia", 112.5, -1.0, wkm * 0.05, 0.9 * ramp(t, T("indonesia1"), 0.5) * w)
        img = G(img, cam, "Filipina", 122.3, 9.6, wkm * 0.045, 0.9 * ramp(t, T("filipina"), 0.5) * w)
        img = G(img, cam, "Laut China Selatan", 112.0, 8.0, wkm * 0.04, 0.65 * w, serif=True, track=0.06)
    w = _win(t, T("askar"), T("dalam") + 0.3)
    if w > 0:
        img = G(img, cam, "Johor", 103.35, 1.95, wkm * 0.07, 0.9 * w)
        img = G(img, cam, "Selat Melaka", 102.2, 1.85, wkm * 0.04, 0.65 * w, serif=True, track=0.05)
    w = _win(t, T("dalam"), T("jun") + 0.3)
    if w > 0:
        img = G(img, cam, "Selat Melaka", 101.6, 2.2, wkm * 0.04, 0.65 * w, serif=True, track=0.05)
        img = G(img, cam, "Johor", 103.4, 2.05, wkm * 0.06, 0.8 * w)
    w = _win(t, T("jun"), T("ogos") + 0.3)
    if w > 0:
        img = G(img, cam, "Malaya", 102.4, 4.2, wkm * 0.05, 0.85 * w)
        img = G(img, cam, "Selat Melaka", 100.6, 2.9, wkm * 0.035, 0.6 * w, serif=True, track=0.05)
    w = _win(t, T("ogos"), T("lima3") + 0.3)
    if w > 0:
        img = G(img, cam, "Selat Johor", 103.75, 1.475, wkm * 0.045, 0.7 * w, serif=True, track=0.05)
        img = G(img, cam, "Selat Singapura", 103.95, 1.2, wkm * 0.045, 0.7 * w, serif=True, track=0.05)
    w = ramp(t, T("lima3") - 0.2, 0.5)
    if w > 0:
        img = wide(img, w, malaya=1 - ramp(t, T("itulah") - 0.2, 0.4))
        img = G(img, cam, "Malaysia", 109.2, 6.2, wkm * 0.06, 0.95 * ramp(t, T("itulah"), 0.6))
    return img

# ------------------------------------------------------------------ overlays (sharp, after blur)
def _crack(o, cam, a, b, k, seed=3, color=(255, 120, 70)):
    """a jagged glowing crack from lon/lat a to b, revealed by k"""
    if k <= 0.01: return
    rng = np.random.default_rng(seed)
    n = 14
    pts = []
    for i in range(n + 1):
        u = i / n
        lon = a[0] + (b[0] - a[0]) * u; lat = a[1] + (b[1] - a[1]) * u
        if 0 < i < n:
            off = (rng.random() - 0.5) * 0.22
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
    o.c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=11, StrokeJoin=skia.Paint.kRound_Join,
                               Color=skia.Color(*color, 190), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6)))
    o.c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4, StrokeJoin=skia.Paint.kRound_Join, Color=skia.Color(*color, 255)))
    o.c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.6, StrokeJoin=skia.Paint.kRound_Join,
                               Color=skia.Color(255, 244, 225, 250)))

def _claim_arrow(o, cam, a, b, k, color=(236, 120, 100)):
    """dashed curved arrow a -> b (lon/lat), drawn up to k"""
    if k <= 0.01: return
    pa, pb = cam.ll(*a), cam.ll(*b)
    if pa[0] is None or pb[0] is None: return
    mx, my = (pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2 - 0.25 * math.hypot(pb[0] - pa[0], pb[1] - pa[1])
    N = 40; P = []
    for i in range(int(N * k) + 1):
        u = i / N
        P.append(((1 - u) ** 2 * pa[0] + 2 * (1 - u) * u * mx + u * u * pb[0], (1 - u) ** 2 * pa[1] + 2 * (1 - u) * u * my + u * u * pb[1]))
    if len(P) < 2: return
    p = skia.Path(); p.moveTo(*P[0])
    for q in P[1:]: p.lineTo(*q)
    o.c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.2, Color=skia.Color(*color, 230),
                               PathEffect=skia.DashPathEffect.Make([7, 5], 0)))
    if k > 0.97:
        (x0, y0), (x1, y1) = P[-2], P[-1]
        ang = math.atan2(y1 - y0, x1 - x0)
        h = skia.Path(); h.moveTo(x1, y1)
        h.lineTo(x1 - 9 * math.cos(ang - 0.45), y1 - 9 * math.sin(ang - 0.45)); h.lineTo(x1 - 9 * math.cos(ang + 0.45), y1 - 9 * math.sin(ang + 0.45)); h.close()
        o.c.drawPath(h, skia.Paint(AntiAlias=True, Color=skia.Color(*color)))

def overlays(o, cam, t, events):
    P = lambda ll: cam.ll(*ll)
    def fade(t0, d=0.35): return ramp(t, t0, d)
    # ---- hook
    w = _win(t, 0.0, T("tahun") + 0.2, 0.2, 0.3)
    if w > 0:
        if t >= T("dua"):
            n = 23 * ease_out((t - T("dua")) / max(0.3, T("bulan_e") - T("dua")))
            R.stat_card(o, cam.W / 2, 128, f"{int(round(n))}", "bulan · Malaysia asal", k=fade(T("dua"), 0.3) * w, w=190)
        x, y = P(SIN)
        R.place_label(o, x, y, "Singapura", scale=fade(T("lepas")) * w, accent=CREAMA)
        if t >= T("hilang"): R.ripple(o, x, y, (t - T("hilang")) * 0.7, color=(255, 226, 160))
    # ---- the plan
    w = _win(t, T("tahun"), T("tapi1"), 0.3, 0.25)
    if w > 0:
        R.place_label(o, *P(KUL), "Kuala Lumpur", scale=fade(T("british")) * w, accent=CREAMA)
        for i, (ll, name) in enumerate(((SIN, "Singapura"), (KCH, "Kuching"), (BSB, "Brunei"), (KK, "Jesselton"))):
            R.place_label(o, *P(ll), name, scale=fade(T("lima1") - 0.25 + 0.12 * i, 0.3) * w, accent=CREAMA)
        if t >= T("lima1") - 0.2:
            R.stat_card(o, cam.W / 2, 128, "5", "wilayah dalam rancangan", k=fade(T("lima1") - 0.2, 0.3) * w, w=200)
    # ---- Brunei
    w = _win(t, T("tapi1"), T("enam_sep"), 0.3, 0.25)
    if w > 0:
        x, y = P(BSB)
        R.place_label(o, x, y, "Brunei", scale=fade(T("brunei")) * w, accent=AMBER)
        if t >= T("tarik"): R.ripple(o, x, y, (t - T("tarik")) * 0.8, color=(240, 226, 196))
        R.place_label(o, *P(SERIA), "Seria", scale=fade(T("minyak")) * w, accent=AMBER)
    # ---- 1963
    w = _win(t, T("enam_sep"), T("tapi2"), 0.3, 0.25)
    if w > 0:
        for ll, name, t0 in ((KUL, "Kuala Lumpur", T("malaya")), (SIN, "Singapura", T("sg1")), (KK, "Jesselton", T("sabah1")), (KCH, "Kuching", T("sarawak"))):
            x, y = P(ll); R.place_label(o, x, y, name, scale=fade(t0) * w, accent=AMBER)
            if t >= t0: R.ripple(o, x, y, (t - t0) * 0.9, color=(255, 226, 160))
    # ---- outside pressure
    w = _win(t, T("tapi2"), T("askar"), 0.3, 0.25)
    if w > 0:
        R.place_label(o, *P(JKT), "Jakarta", scale=fade(T("indonesia1")) * w, accent=REDA)
        _claim_arrow(o, cam, SULU, (117.4, 5.6), ramp(t, T("sabah2") - 0.3, 0.6) * w)
        R.place_label(o, *P(SULU), "Sulu", scale=fade(T("filipina") + 0.2) * w, accent=REDA)
    w = _win(t, T("askar"), T("dalam"), 0.3, 0.25)
    if w > 0:
        x, y = P(LABIS)
        R.place_label(o, x, y, "Labis", scale=fade(T("johor") - 0.2) * w, accent=REDA)
        if t >= T("johor"): R.ripple(o, x, y, (t - T("johor")) * 0.8, color=(255, 150, 130))
    # ---- the rift
    w = _win(t, T("dalam"), T("jun"), 0.3, 0.25)
    if w > 0:
        R.place_label(o, *P(KUL), "Kuala Lumpur", scale=fade(T("kuala")) * w, accent=AMBER)
        x, y = P(SIN); R.place_label(o, x, y, "Singapura", scale=fade(T("sg2")) * w, accent=AMBER)
        _crack(o, cam, (101.85, 3.0), (103.75, 1.5), ramp(t, T("bertelagah") - 0.3, max(0.6, T("ekonomi_e") - T("bertelagah"))) * w, color=(232, 70, 50))
        if t >= T("rusuhan"): R.ripple(o, x, y, (t - T("rusuhan")) * 0.8, color=(255, 150, 130))
        if t >= T("tiga36") - 0.1:
            n = 36 * ease_out((t - T("tiga36")) / max(0.3, T("terkorban") - T("tiga36")))
            R.stat_card(o, cam.W / 2, 128, f"{int(round(max(0, n)))}", "terkorban · rusuhan 1964", k=fade(T("tiga36") - 0.1, 0.3) * w, w=200)
    # ---- London decision
    w = _win(t, T("jun"), T("ogos"), 0.3, 0.25)
    if w > 0:
        R.stat_card(o, cam.W / 2, 128, "London", "Jun 1965 · Tunku sakit kayap", k=fade(T("london") - 0.3, 0.3) * w * (1 - ramp(t, T("sg4"), 0.3)), w=210)
        R.place_label(o, *P(KUL), "Kuala Lumpur", scale=w, accent=AMBER)
        x, y = P(SIN); R.place_label(o, x, y, "Singapura", scale=fade(T("sg4")) * w, accent=AMBER)
        if t >= T("keluar"): R.ripple(o, x, y, (t - T("keluar")) * 0.8, color=(240, 226, 196))
    # ---- 9 August 1965
    w = _win(t, T("ogos"), T("lima3"), 0.3, 0.25)
    if w > 0:
        R.stat_card(o, cam.W / 2, 128, "Lulus", "sebulat suara · Parlimen", k=fade(T("parlimen"), 0.3) * w * (1 - ramp(t, T("lee") - 0.2, 0.3)), w=230)
        R.place_label(o, *P((103.95, 1.43)), "Singapura", scale=fade(T("ogos")) * w * (1 - ramp(t, T("lee") - 0.4, 0.3)), accent=CREAMA)
    # ---- ending count
    w = ramp(t, T("lima3") - 0.2, 0.4)
    if w > 0:
        if t < T("empat"): big, cap = "5", "wilayah dirancang"
        elif t < T("tiga_end"): big, cap = "4", "wilayah bergabung"
        else: big, cap = "3", "wilayah kekal"
        R.stat_card(o, cam.W / 2, 128, big, cap, k=w * (1 - ramp(t, T("itulah"), 0.3)), w=190)
        for ll, name in ((KUL, "Kuala Lumpur"), (KCH, "Kuching"), (KK, "Kota Kinabalu")):
            R.place_label(o, *P(ll), name, scale=fade(T("itulah"), 0.4), accent=AMBER)
        R.place_label(o, *P(SIN), "Singapura", scale=fade(T("tiga_end"), 0.4) * (1 - ramp(t, T("itulah"), 0.3)), accent=CREAMA)
        R.place_label(o, *P(BSB), "Brunei", scale=fade(T("empat"), 0.4) * (1 - ramp(t, T("itulah"), 0.3)), accent=CREAMA)
    cur, prev, k, dot = year_at(t)
    R.year_title(o, cur, prev=prev, k=k)
    R.timeline2(o, dot, y0=1960, y1=2026, ticks=(1960, 1970, 1980, 1990, 2000, 2010, 2020))

# ------------------------------------------------------------------ 3D props
def _drop(t, t0, h=160):
    d = t - t0
    return max(0.0, 1 - ease_out(d / 0.45)) * h + abs(math.sin(d * 14)) * 10 * math.exp(-d * 5) if d >= 0 else h

def props(t):
    out = []
    # hook: Malaysia flags on the three that stayed
    if t < T("tahun") + 0.2:
        for lo, la, dt in ((102.3, 4.3, 0.0), (113.0, 2.4, 0.15), (116.8, 5.4, 0.3)):
            k = popk(t, T("dua") + dt)
            if k > 0.01: out.append(dict(type="flag", kind="malaysia", lon=lo, lat=la, px=70 * k))
        k = popk(t, T("hilang"))
        if k > 0.01: out.append(dict(type="flag", kind="singapura", lon=104.3, lat=1.15, px=58 * k))
    # the plan: a British official with the plan on the table
    if T("tahun") - 0.2 <= t < T("tapi1") + 0.3:
        k = popk(t, T("british") - 0.15)
        if k > 0.01:
            out.append(dict(type="person", char="british", pose="wave" if t > T("lima1") else "stand", lon=109.2, lat=5.0, px=82,
                            z_km=_drop(t, T("british") - 0.15, 420)))
            out.append(dict(type="treaty", lon=110.25, lat=4.85, px=62 * popk(t, T("rancangan"))))
            out.append(dict(type="flag", kind="uk", lon=108.4, lat=5.2, px=70 * k))
    # Brunei: Sultan and oil
    if T("tapi1") - 0.2 <= t < T("enam_sep") + 0.3:
        k = popk(t, T("brunei"))
        if k > 0.01:
            out.append(dict(type="person", char="sultan", pose="stand" if t < T("sultan") else "wave", lon=114.98, lat=4.62, px=86,
                            z_km=_drop(t, T("brunei"), 80)))
            out.append(dict(type="flag", kind="brunei", lon=115.2, lat=4.72, px=74 * popk(t, T("tarik"))))
        k = popk(t, T("minyak") - 0.15)
        if k > 0.01: out.append(dict(type="derrick", gush=t >= T("minyak"), lon=SERIA[0], lat=SERIA[1], px=118 * k))
    # 1963: flags rise on each territory
    if T("enam_sep") - 0.2 <= t < T("tapi2") + 0.3:
        for lo, la, t0 in ((102.3, 4.3, T("malaya")), (104.25, 1.2, T("sg1")), (116.8, 5.4, T("sabah1")), (112.8, 2.3, T("sarawak"))):
            k = popk(t, t0)
            if k > 0.01: out.append(dict(type="flag", kind="malaysia", lon=lo, lat=la, px=66 * k))
    # outside pressure: flags, then paratroopers over Johor
    if T("tapi2") - 0.2 <= t < T("askar") + 0.3:
        k = popk(t, T("indonesia1"))
        if k > 0.01: out.append(dict(type="flag", kind="indonesia", lon=110.5, lat=-1.6, px=78 * k))
        k = popk(t, T("filipina"))
        if k > 0.01: out.append(dict(type="flag", kind="filipina", lon=122.4, lat=8.0, px=72 * k))
        for lo, la in ((102.3, 4.3), (112.8, 2.3), (116.8, 5.4)):
            out.append(dict(type="flag", kind="malaysia", lon=lo, lat=la, px=60))
    if T("askar") - 0.2 <= t < T("dalam") + 0.3:
        land = T("johor") + 0.3
        for i, (lo, la) in enumerate(((102.92, 2.5), (103.12, 2.42), (103.0, 2.26))):
            t0 = T("askar") + 0.1 * i
            u = clamp((t - t0) / max(0.5, land - t0))
            z = 38 * (1 - u) ** 1.2
            if t >= t0 - 0.1:
                out.append(dict(type="para", char="askar", lon=lo, lat=la, px=74, z_km=z, phase=i * 1.7))
    # the rift: no figures (no victims shown)
    # London: Tunku with the letter
    if T("jun") - 0.2 <= t < T("ogos") + 0.3:
        k = popk(t, T("tunku"))
        if k > 0.01:
            out.append(dict(type="person", char="tunku", pose="sad" if t > T("keputusan") else "stand", lon=102.2, lat=3.75, px=92,
                            z_km=_drop(t, T("tunku"), 120)))
            out.append(dict(type="treaty", lon=102.95, lat=3.55, px=64 * popk(t, T("keputusan"))))
            out.append(dict(type="flag", kind="malaysia", lon=101.0, lat=4.7, px=66 * k))
    # 9 August: Lee at the press table, a TV camera, Singapore's flag
    if T("ogos") - 0.2 <= t < T("lima3") - 0.15:
        k = popk(t, T("lee") - 0.3)
        if k > 0.01:
            out.append(dict(type="person", char="lee", pose="sad" if t > T("menangis") - 0.1 else "stand", lon=103.835, lat=1.385, px=122))
            out.append(dict(type="lectern", lon=103.835, lat=1.372, px=58 * k))
            out.append(dict(type="tvcam", lon=103.79, lat=1.335, px=64 * popk(t, T("kamera") - 0.3), yaw_deg=180))
        k = popk(t, T("ogos"))
        if k > 0.01: out.append(dict(type="flag", kind="singapura", lon=103.9, lat=1.39, px=84 * k))
    # ending
    if t >= T("lima3") - 0.2:
        for lo, la, dt in ((102.3, 4.3, 0.0), (112.8, 2.3, 0.12), (116.8, 5.4, 0.24)):
            k = popk(t, T("itulah") + dt)
            if k > 0.01: out.append(dict(type="flag", kind="malaysia", lon=lo, lat=la, px=74 * k))
    return out

def sfx_events():
    ev = [("boom", T("dua")), ("thud", T("hilang")), ("pop", T("lepas"))]
    t0, t1 = T("dua"), T("bulan_e")
    ev += [("tick", t0 + (t1 - t0) * k / 10) for k in range(10)]
    ev += [("pop", T("british")), ("pop", T("rancangan"))]
    ev += [("pop", T("lima1") - 0.25 + 0.12 * i) for i in range(5)] + [("boom", T("lima1"))]
    ev += [("pop", T("brunei")), ("thud", T("tarik")), ("boom", T("minyak")), ("chime", T("minyak") + 0.1), ("pop", T("sultan"))]
    ev += [("pop", T(k)) for k in ("malaya", "sg1", "sabah1", "sarawak")] + [("boom", T("lahirlah")), ("chime", T("malaysia3"))]
    ev += [("thud", T("diserang")), ("boom", T("konfrontasi")), ("pop", T("filipina")), ("pop", T("sabah2"))]
    ev += [("pop", T("payung")), ("boom", T("johor"))]
    ev += [("pop", T("kuala")), ("pop", T("sg2")), ("thud", T("bertelagah")), ("thud", T("rusuhan"))]
    t0, t1 = T("tiga36"), T("terkorban")
    ev += [("tick", t0 + (t1 - t0) * k / 10) for k in range(10)] + [("boom", T("tiga36"))]
    ev += [("pop", T("london") - 0.3), ("pop", T("tunku")), ("thud", T("keputusan")), ("boom", T("keluar"))]
    ev += [("thud", T("ogos")), ("pop", T("parlimen")), ("pop", T("lee") - 0.3)]
    ev += [("pop", T("lima3")), ("thud", T("empat")), ("thud", T("tiga_end")), ("boom", T("itulah")), ("chime", T("malaysia4"))]
    return ev

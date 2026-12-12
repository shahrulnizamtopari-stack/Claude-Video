"""anim.py - the whole Short as a function of time. Every shot, colour, label, card, prop is keyed on ws()."""
import math
import numpy as np
import render as R
from render import Cam, GOLD, RED, CREAM, SOFTRED
from align import ws

BSB = (114.94, 4.89); LIMB = (115.01, 4.75); KCH = (110.35, 1.55); LAB = (115.22, 5.30)
SDK = (118.07, 5.84); SERIA = (114.35, 4.57); KUL = (101.69, 3.14)
AMBER = (236, 190, 90); REDA = (226, 92, 80); CREAMA = (240, 226, 196)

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
            hilang=ws("hilang"), sembilan=ws("sembilan"), peratus_e=ws("peratus", end=True), brunei1=ws("Brunei"),
            malaysia1=ws("Malaysia"), lima=ws("Lima"), brunei2=ws("Brunei", 2), kuasai=ws("kuasai"), borneo=ws("Borneo"),
            sulu=ws("Sulu"), luzon=ws("Luzon"), luzon_e=ws("Luzon", end=True),
            semuanya=ws("Semuanya"), datang=ws("datang"), james=ws("James"),
            t1841=ws("tahun", 2), tolong=ws("tolong"), sarawak1=ws("Sarawak"), upahnya=ws("Upahnya"), sarawak2=ws("Sarawak", 2),
            t1846=ws("Lapan", 2), labuan=ws("Labuan"), british=ws("British"),
            t1877=ws("Lapan", 3), sabah=ws("Sabah"), diserahkan2=ws("diserahkan", 2), saudagar=ws("saudagar"),
            keluarga=ws("Keluarga"), brooke2=ws("Brooke", 2), terus=ws("terus"), sungai1=ws("sungai"), sungai2=ws("sungai", 2),
            t1890=ws("tahun", 3), charles=ws("Charles"), naikkan=ws("naikkan"), bendera=ws("bendera"), limbang1=ws("Limbang"),
            terbelah=ws("terbelah"),
            dikepung=ws("Dikepung"), nyaris=ws("nyaris"), peta=ws("peta"),
            tapi1=ws("Tapi"), minyak=ws("minyak"), memancut=ws("memancut"), seria=ws("Seria"),
            bila2=ws("Bila", 2), malaysia2=ws("Malaysia", 2), brunei_1963=ws("Brunei", 6), sertai=ws("sertai"),
            hari=ws("Hari"), secebis=ws("secebis"), terkaya=ws("terkaya"), asia=ws("Asia"), tapi2=ws("Tapi", 2),
            limbang2=ws("Limbang", 2), sekarang_e=ws("sekarang", 2, end=True))
        _T["end"] = _T["sekarang_e"] + 1.2
    return _T[name]

# ------------------------------------------------------------------ cameras: (lon, lat, width km, tilt, heading)
HOOK_START = (113.6, 10.5, 3600, 14, -16)
def shots():
    return [
        dict(t=0.0, keys=[(0.0, HOOK_START), (T("hilang") + 0.05, (115.3, 5.0, 1250, 29, -5)),
                          (T("sembilan"), (115.4, 4.9, 1000, 33, -1)), (T("malaysia1") + 0.6, (115.3, 4.85, 480, 41, 12))]),
        dict(t=T("lima"), keys=[(T("lima"), (116.0, 6.6, 2200, 16, 10)), (T("luzon_e") + 0.3, (117.2, 7.6, 1500, 25, -6))]),
        dict(t=T("semuanya"), keys=[(T("semuanya"), (110.3, 2.3, 520, 33, -10)), (T("james") + 0.8, (110.45, 1.85, 300, 40, 4))]),
        dict(t=T("t1841"), keys=[(T("t1841"), (110.6, 1.5, 300, 39, 8)), (T("sarawak2"), (110.6, 1.45, 230, 43, -4)),
                                 (T("t1846") - 0.1, (110.7, 1.4, 330, 38, -10))]),
        dict(t=T("t1846"), keys=[(T("t1846"), (115.15, 5.2, 150, 40, -8)), (T("british") + 0.4, (115.2, 5.18, 105, 45, 6))]),
        dict(t=T("t1877"), keys=[(T("t1877"), (116.8, 5.1, 760, 30, 10)), (T("eropah_e") if False else T("saudagar") + 0.6, (117.2, 5.35, 560, 36, -4))]),
        dict(t=T("keluarga"), keys=[(T("keluarga"), (111.4, 1.9, 600, 30, 24)), (T("sungai1"), (112.6, 2.4, 700, 31, 18)),
                                    (T("t1890") - 0.1, (114.0, 3.4, 720, 33, 10))]),
        dict(t=T("t1890"), keys=[(T("t1890"), (115.0, 4.5, 220, 40, -8)), (T("limbang1"), (115.02, 4.6, 140, 45, 2)),
                                 (T("dikepung") - 0.1, (115.0, 4.6, 120, 47, 8))]),
        dict(t=T("dikepung"), keys=[(T("dikepung"), (114.8, 4.4, 300, 36, 14)), (T("peta") + 0.3, (114.85, 4.55, 190, 44, -6))]),
        dict(t=T("tapi1"), keys=[(T("tapi1"), (114.4, 4.5, 140, 40, -10)), (T("seria") + 0.4, (114.36, 4.56, 80, 46, 6))]),
        dict(t=T("bila2"), keys=[(T("bila2"), (110.0, 5.2, 1900, 18, -6)), (T("sertai") + 0.4, (109.4, 5.0, 1700, 21, 4))]),
        dict(t=T("hari"), keys=[(T("hari"), (115.0, 4.55, 300, 38, -10)), (T("limbang2"), (114.98, 4.6, 165, 44, 2)),
                                (T("end"), (114.6, 6.5, 1500, 22, -10))]),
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
    return [T(k) for k in ("hilang", "sembilan", "malaysia1", "kuasai", "sarawak2", "labuan", "sabah", "limbang1", "terbelah",
                           "minyak", "malaysia2", "limbang2")]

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
def _empire_borneo():
    if "emp_b" not in R.MASK:
        import cv2
        e = np.where(R.DLAND < 110, R.M["emp_borneo"], 0).astype(np.uint8)
        R.MASK["emp_b"] = cv2.GaussianBlur(np.maximum(e, R.M["brunei"]), (0, 0), 1.2)
    return "emp_b"

def map_state(t):
    L = []; waves = []; glow = ("brunei", (255, 200, 60), 1.0); rg = []
    th, tl = T("hilang"), T("lima")
    # ---- hook: empire burns away, Malaysia spreads
    if t < tl + 0.6:
        f = 1 - ramp(t, tl - 0.1, 0.6)
        burn = ramp(t, th, 0.7)
        L.append(("empire", GOLD, 0.88 * (1 - burn) * f))
        r = 1300 * ease_out((t - th) / 0.9)
        if r > 0: waves.append(("malaysia", RED, BSB, r, 0.85 * f))
        L.append(("brunei", GOLD, 0.95 * f))
        flash = math.exp(-max(0, t - th) * 5) if t >= th else 0
        glow = ("brunei", (255, 200, 60), f * (1 + 1.2 * flash))
    # ---- 1500s empire grows back
    if tl - 0.1 <= t < T("semuanya") + 0.5:
        a = ramp(t, tl - 0.1, 0.6)
        r = 2300 * ease_out((t - T("kuasai")) / 2.0)
        L.append(("brunei", GOLD, 0.9 * a))
        if r > 0: waves.append(("empire", GOLD, BSB, r, 0.9 * a))
        glow = ("empire", (255, 200, 60), 0.9 * a) if t > T("kuasai") else glow
    # ---- Borneo history: the empire's Borneo coast, eaten piece by piece
    if t >= T("semuanya") - 0.2 and t < T("bila2") + 0.6:
        ka = ramp(t, T("semuanya") - 0.2, 0.5) * (1 - ramp(t, T("bila2") - 0.1, 0.6))
        L.append((_empire_borneo(), GOLD, 0.85 * ka))
        L.append(("brunei", GOLD, 0.9 * ka))
        if t >= T("sarawak2"): waves.append(("s1841", RED, KCH, 160 * ease_out((t - T("sarawak2")) / 0.8), 0.85 * ka))
        if t >= T("labuan"): L.append(("labuan", CREAM, 0.95 * ramp(t, T("labuan"), 0.4) * ka))
        if t >= T("sabah"): waves.append(("sabah", CREAM, SDK, 700 * ease_out((t - T("sabah")) / 1.2), 0.82 * ka))
        if t >= T("terus"): waves.append(("s1853", RED, (110.9, 1.5), 140 * ease_out((t - T("terus")) / 0.7), 0.85 * ka))
        if t >= T("sungai1"): waves.append(("s1861", RED, (111.5, 2.2), 260 * ease_out((t - T("sungai1")) / 0.8), 0.85 * ka))
        if t >= T("sungai2"): waves.append(("s1882", RED, (113.0, 3.1), 420 * ease_out((t - T("sungai2")) / 0.9), 0.85 * ka))
        if t >= T("sungai2") + 0.4: waves.append(("trusan", RED, (115.3, 4.85), 80 * ease_out((t - T("sungai2") - 0.4) / 0.6), 0.85 * ka))
        if t >= T("limbang1"): waves.append(("limbang", RED, LIMB, 120 * ease_out((t - T("limbang1")) / 0.8), 0.88 * ka))
        if t >= T("dikepung"): waves.append(("lawas", RED, (115.55, 4.8), 70 * ease_out((t - T("dikepung")) / 0.6), 0.85 * ka))
        # rivers light up one by one on "sungai demi sungai"
        for name, t0 in (("riv_west", T("terus")), ("riv_rajang", T("sungai1")), ("riv_baram", T("sungai2"))):
            if t >= t0: rg.append((name, ramp(t, t0, 0.3) * (1 - ramp(t, T("t1890"), 0.6))))
        gs = 1.0
        if T("dikepung") <= t < T("tapi1"):                      # encircled: glow weakens, flickers
            gs = 0.35 + 0.25 * abs(math.sin((t - T("dikepung")) * 7))
        if t >= T("minyak"): gs = 1 + 1.3 * math.exp(-(t - T("minyak")) * 2.5)
        glow = ("brunei", (255, 200, 60), gs * ka)
    # ---- 1963 and today
    if t >= T("bila2") - 0.2:
        a = ramp(t, T("bila2") - 0.2, 0.5)
        r = 2600 * ease_out((t - T("malaysia2")) / 1.3)
        if r > 0: waves.append(("malaysia", SOFTRED, KUL if t < T("hari") else BSB, r if t < T("hari") else 3000, 0.78 * a))
        L.append(("brunei", GOLD, 0.92 * a))
        gs = 1 + 0.8 * math.exp(-max(0, t - T("brunei_1963")) * 3) if t >= T("brunei_1963") else 1
        glow = ("brunei", (255, 200, 60), gs * a)
    return dict(layers=L, waves=waves, glow=glow, empire_ghost=0.0, river_glow=rg)

# ------------------------------------------------------------------ years
YEARS = None
def year_at(t):
    global YEARS
    if YEARS is None:
        YEARS = [(0.0, "1500-an", 1520), (T("hilang"), "Hari ini", 2026), (T("lima"), "1500-an", 1520),
                 (T("semuanya"), "1839", 1839), (T("t1841"), "1841", 1841), (T("t1846"), "1846", 1846),
                 (T("t1877"), "1877", 1877), (T("keluarga"), "1880-an", 1885), (T("t1890"), "1890", 1890),
                 (T("dikepung"), "1905", 1905), (T("tapi1"), "1929", 1929), (T("bila2"), "1963", 1963), (T("hari"), "Hari ini", 2026)]
    prev = cur = YEARS[0]
    for y in YEARS:
        if y[0] <= t: prev, cur = cur, y
    k = ramp(t, cur[0], 0.7)
    return cur[1], prev[1], ramp(t, cur[0], 0.35), prev[2] + (cur[2] - prev[2]) * k

def era(t):
    th, tl, thari = T("hilang"), T("lima"), T("hari")
    if t < tl - 0.15: past = 1 - ramp(t, th, 0.35)
    elif t < thari - 0.1: past = ramp(t, tl - 0.15, 0.35)
    else: past = 1 - ramp(t, thari - 0.1, 0.35)
    fl = 0.0
    for tt in (th, tl - 0.05, thari - 0.05):
        d = t - tt
        if 0 <= d < 0.35: fl = max(fl, (1 - d / 0.35) ** 2)
    return past, fl

# ------------------------------------------------------------------ names on the ground (perspective)
def _win(t, a, b, fi=0.45, fo=0.35):
    return ramp(t, a, fi) * (1 - ramp(t, b - fo, fo))

def ground(img, cam, t):
    wkm = cam.km_per_px * cam.W
    G = R.ground_text
    tl = T("lima")
    if t < tl + 0.4:
        fo = 1 - ramp(t, tl - 0.3, 0.5)
        img = G(img, cam, "Laut China Selatan", 113.6, 7.2, wkm * 0.06, 0.75 * fo, serif=True, track=0.06)
        img = G(img, cam, "Sarawak", 114.0, 3.55, wkm * 0.06, 0.9 * ramp(t, T("malaysia1"), 0.5) * fo)
        img = G(img, cam, "Sabah", 116.55, 5.45, wkm * 0.06, 0.9 * ramp(t, T("malaysia1") + 0.2, 0.5) * fo)
    w = _win(t, tl - 0.2, T("semuanya") + 0.3)
    if w > 0:
        img = G(img, cam, "Laut China Selatan", 113.4, 9.2, wkm * 0.05, 0.75 * w, serif=True, track=0.06)
        img = G(img, cam, "Borneo", 114.0, 0.9, wkm * 0.05, 0.9 * ramp(t, T("borneo"), 0.5) * w)
    w = _win(t, T("semuanya"), T("t1846") + 0.2)
    if w > 0:
        img = G(img, cam, "Laut China Selatan", 110.1, 2.9, wkm * 0.05, 0.7 * w, serif=True, track=0.06)
        img = G(img, cam, "Sarawak", 110.75, 1.15, wkm * 0.07, 0.92 * ramp(t, T("sarawak2"), 0.4) * w)
    w = _win(t, T("t1877"), T("keluarga") + 0.2)
    if w > 0:
        img = G(img, cam, "Sabah", 117.15, 5.65, wkm * 0.065, 0.92 * ramp(t, T("sabah"), 0.5) * w)
    w = _win(t, T("keluarga"), T("t1890") + 0.2)
    if w > 0:
        img = G(img, cam, "Sarawak", 112.3, 2.0, wkm * 0.06, 0.9 * w)
        img = G(img, cam, "Batang Rajang", 112.6, 2.25, wkm * 0.03, 0.85 * ramp(t, T("sungai1"), 0.4) * w, serif=True, track=0.05, color=(225, 245, 255))
        img = G(img, cam, "Sungai Baram", 114.2, 3.85, wkm * 0.03, 0.85 * ramp(t, T("sungai2"), 0.4) * w, serif=True, track=0.05, color=(225, 245, 255))
    w = _win(t, T("t1890"), T("tapi1") + 0.2)
    if w > 0:
        img = G(img, cam, "Limbang", 115.06, 4.32, wkm * 0.07, 0.9 * ramp(t, T("limbang1"), 0.4) * w)
        img = G(img, cam, "Sarawak", 114.25, 3.95, wkm * 0.07, 0.85 * ramp(t, T("dikepung"), 0.4) * w)
        img = G(img, cam, "Teluk Brunei", 115.15, 5.12, wkm * 0.04, 0.7 * w, serif=True, track=0.05)
    w = _win(t, T("bila2"), T("hari") + 0.2)
    if w > 0:
        img = G(img, cam, "Malaysia", 103.1, 2.1, wkm * 0.05, 0.92 * ramp(t, T("malaysia2"), 0.5) * w)
        img = G(img, cam, "Malaysia", 113.2, 2.6, wkm * 0.05, 0.92 * ramp(t, T("malaysia2") + 0.3, 0.5) * w)
        img = G(img, cam, "Laut China Selatan", 110.0, 7.0, wkm * 0.04, 0.7 * w, serif=True, track=0.06)
    w = ramp(t, T("hari") - 0.1, 0.5)
    if w > 0:
        img = G(img, cam, "Limbang", 115.06, 4.3, wkm * 0.06, 0.9 * ramp(t, T("limbang2"), 0.4) * w, color=(255, 225, 220))
        img = G(img, cam, "Teluk Brunei", 115.15, 5.12, wkm * 0.04, 0.7 * w, serif=True, track=0.05)
    return img

# ------------------------------------------------------------------ overlays (sharp, after blur)
def _name_tag(o, cam, ll, t0, text, px, t, until):
    x, y = cam.ll(*ll)
    if x is None: return
    k = ramp(t, t0, 0.3) * (1 - ramp(t, until - 0.3, 0.3))
    R.place_label(o, x, y - px - 4, text, scale=k, pin=False)

def overlays(o, cam, t, events):
    P = lambda ll: cam.ll(*ll)
    def fade(t0, d=0.35): return ramp(t, t0, d)
    tl = T("lima")
    if t < tl + 0.3:
        fo = 1 - ramp(t, tl - 0.2, 0.4)
        if t >= T("sembilan") and fo > 0:
            n = 97 * ease_out((t - T("sembilan")) / (T("peratus_e") - T("sembilan")))
            R.stat_card(o, cam.W / 2, 128, f"{int(round(n))}%", "tanah Brunei hilang", k=fade(T("sembilan"), 0.3) * fo)
        x, y = P(BSB)
        if t >= T("hilang"): R.ripple(o, x, y, (t - T("hilang")) * 0.7, color=(255, 226, 160))
        R.place_label(o, x, y, "Brunei", scale=fade(T("brunei1")) * fo, accent=AMBER)
    w = _win(t, tl - 0.2, T("semuanya") + 0.2, 0.2, 0.3)
    if w > 0:
        R.place_label(o, *P(BSB), "Brunei", scale=fade(T("brunei2")) * w, accent=AMBER)
        R.place_label(o, *P((121.0, 6.05)), "Sulu", scale=fade(T("sulu")) * w, accent=AMBER)
        R.place_label(o, *P((120.98, 14.6)), "Luzon", scale=fade(T("luzon")) * w, accent=AMBER)
    w = _win(t, T("semuanya"), T("t1846"), 0.3, 0.25)
    if w > 0:
        R.place_label(o, *P(KCH), "Kuching", scale=fade(T("datang")) * w)
        _name_tag(o, cam, (110.52, 1.68), T("james"), "James Brooke", 92, t, T("t1841"))
    w = _win(t, T("t1846"), T("t1877"), 0.3, 0.25)
    if w > 0:
        x, y = P(LAB)
        if t >= T("labuan"): R.ripple(o, x, y, (t - T("labuan")) * 0.8, color=(240, 226, 196))
        R.place_label(o, x, y, "Labuan", scale=fade(T("labuan")) * w, accent=CREAMA)
    w = _win(t, T("t1877"), T("keluarga"), 0.3, 0.25)
    if w > 0:
        R.place_label(o, *P(SDK), "Sandakan", scale=fade(T("sabah")) * w, accent=CREAMA)
        _name_tag(o, cam, (117.05, 4.85), T("saudagar"), "Overbeck", 80, t, T("keluarga"))
        _name_tag(o, cam, (117.6, 4.6), T("saudagar") + 0.15, "Dent", 80, t, T("keluarga"))
    w = _win(t, T("keluarga"), T("t1890"), 0.3, 0.25)
    if w > 0:
        _name_tag(o, cam, (111.0 + 2.4 * ramp(t, T("brooke2"), T("t1890") - T("brooke2")), 1.75 + 1.1 * ramp(t, T("brooke2"), T("t1890") - T("brooke2"))),
                  T("brooke2"), "Charles Brooke", 84, t, T("t1890"))
    w = _win(t, T("t1890"), T("dikepung"), 0.3, 0.25)
    if w > 0:
        R.place_label(o, *P((114.75, 4.62)), "Brunei", scale=w, accent=AMBER)
        R.place_label(o, *P((115.2, 4.55)), "Temburong", scale=fade(T("terbelah")) * w, accent=AMBER)
        _name_tag(o, cam, (115.03, 4.56), T("charles"), "Charles Brooke", 86, t, T("dikepung"))
        if t >= T("limbang1"): R.ripple(o, *P(LIMB), (t - T("limbang1")) * 0.8, color=(255, 150, 130))
    w = _win(t, T("dikepung"), T("bila2"), 0.3, 0.25)
    if w > 0:
        R.place_label(o, *P((114.7, 4.55)), "Brunei", scale=w, accent=AMBER)
        if t >= T("tapi1"):
            R.place_label(o, *P(SERIA), "Seria", scale=fade(T("seria")) * w, accent=AMBER)
    w = _win(t, T("bila2"), T("hari"), 0.3, 0.25)
    if w > 0:
        x, y = P(BSB)
        R.place_label(o, x, y, "Brunei", scale=fade(T("brunei_1963")) * w, accent=AMBER)
        if t >= T("brunei_1963"): R.ripple(o, x, y, (t - T("brunei_1963")) * 0.8, color=(255, 226, 160))
        R.place_label(o, *P((101.69, 3.14)), "Kuala Lumpur", scale=fade(T("malaysia2")) * w)
    if t >= T("hari") - 0.2:
        w = ramp(t, T("hari") - 0.2, 0.4)
        R.stat_card(o, cam.W / 2, 128, "5,765 km²", "keluasan Brunei hari ini", k=fade(T("secebis"), 0.3) * w * (1 - ramp(t, T("tapi2"), 0.3)), w=220)
        R.place_label(o, *P((114.75, 4.62)), "Brunei", scale=w, accent=AMBER)
        if t >= T("limbang2"): R.ripple(o, *P(LIMB), (t - T("limbang2")) * 0.8, color=(255, 150, 130))
    cur, prev, k, dot = year_at(t)
    R.year_title(o, cur, prev=prev, k=k)
    R.timeline2(o, dot)

# ------------------------------------------------------------------ 3D props
def props(t):
    out = []; tl = T("lima")
    if t < tl + 0.2:
        k = popk(t, T("malaysia1"))
        if k > 0.01:
            out += [dict(type="flag", kind="malaysia", lon=112.2, lat=1.9, px=85 * k),
                    dict(type="flag", kind="malaysia", lon=116.6, lat=5.0, px=85 * popk(t, T("malaysia1") + 0.15) + 0.01)]
    if tl <= t < T("semuanya") + 0.3:
        k = popk(t, T("brunei2"))
        if k > 0.01:
            d = t - T("brunei2"); drop = max(0.0, 1 - ease_out(d / 0.45)) * 160 + abs(math.sin(d * 14)) * 12 * math.exp(-d * 5)
            out += [dict(type="person", char="sultan", pose="wave", lon=113.9, lat=3.25, px=84, z_km=drop),
                    dict(type="flag", kind="brunei_old", lon=113.35, lat=3.0, px=72 * k)]
    if T("semuanya") - 0.3 <= t < T("t1846") + 0.3:
        u = ease_out((t - T("semuanya")) / (T("james") - T("semuanya") + 0.4))
        if t < T("t1841") + 0.2:
            out.append(dict(type="ship", flag="uk", lon=109.7 + 0.55 * u, lat=2.45 - 0.55 * u, px=78, yaw_deg=60))
        k = popk(t, T("james"))
        if k > 0.01:
            d = t - T("james"); drop = max(0.0, 1 - ease_out(d / 0.4)) * 60
            pose = "wave" if t < T("tolong") else "shake"
            out.append(dict(type="person", char="james", pose=pose, lon=110.52, lat=1.68 if t < T("t1841") else 1.25,
                            px=88, z_km=drop, yaw_deg=0 if t < T("t1841") else 55))
        if t >= T("tolong") - 0.2:
            out.append(dict(type="person", char="pembesar", pose="shake", lon=110.72, lat=1.25, px=88 * popk(t, T("tolong") - 0.2), yaw_deg=-55))
        if t >= T("sarawak2"):
            out.append(dict(type="flag", kind="sarawak_raj", lon=110.32, lat=1.52, px=78 * popk(t, T("sarawak2"))))
    if T("t1846") - 0.2 <= t < T("t1877") + 0.3:
        u = ease_out((t - T("t1846")) / 2.0)
        out.append(dict(type="ship", flag="uk", lon=114.95 + 0.17 * u, lat=5.45 - 0.08 * u, px=72, yaw_deg=-70))
        if t >= T("labuan"):
            out.append(dict(type="flag", kind="uk", lon=LAB[0], lat=LAB[1] + 0.01, px=92 * popk(t, T("labuan"))))
    if T("t1877") - 0.2 <= t < T("keluarga") + 0.3:
        out.append(dict(type="person", char="sultan", pose="bow" if t >= T("diserahkan2") else "stand", lon=116.2, lat=4.75, px=84, yaw_deg=35))
        out.append(dict(type="treaty", lon=116.6, lat=4.7, px=70 * popk(t, T("diserahkan2") - 0.3)))
        for ch, lo, la, dt in (("overbeck", 117.05, 4.85, 0.0), ("dent", 117.6, 4.6, 0.15)):
            k = popk(t, T("saudagar") - 0.4 + dt)
            if k > 0.01:
                out.append(dict(type="person", char=ch, pose="wave" if ch == "dent" else "stand", lon=lo, lat=la, px=84 * k, yaw_deg=-30))
    if T("keluarga") - 0.2 <= t < T("t1890") + 0.3:
        u = ramp(t, T("brooke2"), T("t1890") - T("brooke2"))
        out.append(dict(type="person", char="charles", pose="jump", lon=111.0 + 2.4 * u, lat=1.75 + 1.1 * u, px=84 * popk(t, T("brooke2"))))
        out.append(dict(type="flag", kind="sarawak_raj", lon=111.35, lat=1.6, px=74))
    if T("t1890") - 0.2 <= t < T("dikepung") + 0.3:
        k = popk(t, T("charles"))
        if k > 0.01:
            out.append(dict(type="person", char="charles", pose="plant" if t < T("bendera") + 0.3 else "wave", lon=115.03, lat=4.56, px=92 * k, yaw_deg=-25))
        if t >= T("bendera"):
            d = t - T("bendera"); rise = max(0.0, 1 - ease_out(d / 0.6))
            out.append(dict(type="flag", kind="sarawak_raj", lon=115.0, lat=4.57, px=84 * (1 - 0.6 * rise)))
    if T("dikepung") - 0.2 <= t < T("tapi1") + 0.2:
        out.append(dict(type="person", char="sultan", pose="stand", lon=114.75, lat=4.6, px=78 * popk(t, T("dikepung") + 0.2)))
    if T("tapi1") - 0.2 <= t < T("bila2") + 0.3:
        k = popk(t, T("minyak") - 0.15)
        if k > 0.01:
            out.append(dict(type="derrick", gush=t >= T("memancut"), lon=SERIA[0], lat=SERIA[1], px=125 * k))
    if T("bila2") - 0.2 <= t < T("hari") + 0.3:
        for lo, la, dt in ((102.4, 4.0, 0.0), (113.0, 2.0, 0.2)):
            k = popk(t, T("malaysia2") + dt)
            if k > 0.01: out.append(dict(type="flag", kind="malaysia", lon=lo, lat=la, px=80 * k))
        k = popk(t, T("brunei_1963"))
        if k > 0.01: out.append(dict(type="flag", kind="brunei", lon=114.6, lat=4.4, px=80 * k))
    if t >= T("hari") - 0.2:
        out.append(dict(type="flag", kind="brunei", lon=BSB[0] - 0.05, lat=BSB[1] - 0.04, px=80 * popk(t, T("hari"))))
        if t >= T("terkaya") - 0.2:
            for i in range(9):
                d = t - (T("terkaya") - 0.2 + i * 0.06)
                if d < 0: continue
                ang = i * 0.7
                out.append(dict(type="coin", lon=114.62 + 0.035 * math.cos(ang) * min(1, d * 2), lat=4.62 + 0.025 * math.sin(ang) * min(1, d * 2),
                                z_km=max(0.0, 9 * d - 9 * d * d) + 1.5 + i * 0.25, px=16, spin=1))
    return out

def sfx_events():
    ev = [("boom", T("hilang")), ("boom", T("sembilan")), ("pop", T("brunei1")), ("pop", T("sembilan"))]
    t0, t1 = T("sembilan"), T("peratus_e")
    ev += [("tick", t0 + (t1 - t0) * k / 12) for k in range(12)]
    ev += [("pop", T("malaysia1")), ("pop", T("malaysia1") + 0.15), ("boom", T("kuasai")), ("pop", T("brunei2")),
           ("pop", T("borneo")), ("pop", T("sulu")), ("pop", T("luzon")),
           ("pop", T("datang")), ("pop", T("james")), ("pop", T("tolong") - 0.2), ("boom", T("sarawak2")), ("pop", T("sarawak2")),
           ("pop", T("labuan")), ("chime", T("labuan")), ("boom", T("sabah")), ("thud", T("diserahkan2")), ("pop", T("saudagar") - 0.4), ("pop", T("saudagar") - 0.25),
           ("pop", T("terus")), ("pop", T("sungai1")), ("pop", T("sungai2")),
           ("pop", T("charles")), ("thud", T("bendera")), ("boom", T("limbang1")), ("thud", T("terbelah")),
           ("pop", T("dikepung") + 0.2), ("boom", T("minyak")), ("chime", T("memancut")), ("pop", T("seria")),
           ("boom", T("malaysia2")), ("pop", T("malaysia2") + 0.2), ("pop", T("brunei_1963")),
           ("pop", T("hari")), ("pop", T("secebis"))]
    ev += [("coin", T("terkaya") - 0.2 + i * 0.06) for i in range(9)]
    ev += [("boom", T("limbang2")), ("pop", T("limbang2"))]
    return ev

#!/usr/bin/env python3
"""Real ground for the film. Heights: public elevation tiles (SRTM, public domain, open 'terrarium' set). Two detailed sites
(Bukit Besi mine and the Che Lijah ridge to the coast), one middle grid and one far grid. River, coast, ECRL and today's old road traced by hand
from maps; the railway follows that road, so its line is an ESTIMATE. World metres: x east, z south, y up; origin 4.765 N 103.30 E.
usage: terrain.py <folder with d13.npz d10.npz>"""
import sys, os, json, numpy as np
from scipy import ndimage as ni
from scipy.interpolate import splprep, splev
from scipy.spatial import cKDTree
S = sys.argv[1]; O = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "geo"); os.makedirs(O, exist_ok=True)
D = {z: np.load(f"{S}/d{z}.npz") for z in (10, 13)}; OFF10 = ((103.20 - 103.30) * 110930, -(4.80 - 4.765) * 110574)
def sample(z, X, Z, a=None):
    d = D[z]; m = float(d["mpp"]); ox, oz = OFF10 if z == 10 else (0, 0); return ni.map_coordinates(d["h"] if a is None else a, [(Z - oz) / m + float(d["py"]) - .5, (X - ox) / m + float(d["px"]) - .5], order=1, mode="nearest")
WL = 0.9
RIVER = [(-21300, -35), (-20800, -2600), (-17490, -3691), (-16270, -5215), (-13528, -6738), (-12400, -7900), (-11396, -8262), (-10500, -7600), (-9724, -6203), (-8971, -6050), (-8370, -5700), (-7970, -5950), (-7815, -6605), (-7464, -6836), (-6812, -6400), (-6710, -5900), (-6160, -5600), (-5557, -5250), (-4850, -5150), (-4050, -5400), (-3550, -5200), (-3200, -4850), (-2440, -4950), (-1540, -5200), (-1340, -4650), (-1090, -4650), (-940, -5150), (-35, -5850), (1170, -6300), (1370, -5950), (1370, -5050), (1720, -5000), (2175, -5250), (2775, -5100), (3177, -4600), (3837, -4120), (3956, -3311), (4170, -3072), (4979, -2834), (5360, -2311), (5979, -1906), (6597, -1787), (7121, -1597), (7597, -1216), (7978, -692), (8454, -312), (8978, 69), (9500, 190), (9950, 60), (10200, -300), (10220, -900), (10420, -1250), (10900, -1450), (11800, -1800), (12600, -1980), (13400, -2050), (14400, -1950), (15600, -1800), (16500, -1700)]
TUN = [(7095, -605), (7277, -853)]  # west and east mouths
ta = np.array(TUN, float); td = (ta[1] - ta[0]) / np.hypot(*(ta[1] - ta[0]))
RAILW = [(-13150, 760), (-12880, 860), (-12650, 800), (-12480, 420), (-12380, -100), (-12100, -800), (-11600, -1450), (-10950, -1950), (-10200, -2500), (-9472, -2900), (-8700, -2850), (-8067, -2439), (-7450, -2300), (-6900, -2800), (-6060, -3744), (-5350, -4300), (-4653, -4600), (-3800, -4450), (-3047, -4095), (-1900, -3750), (-838, -3542), (300, -3560), (1070, -3450), (1650, -2800), (2200, -2200), (3279, -1700), (4100, -1480), (4760, -1250), (5120, -700), (5420, -180), (5788, 130), (6300, 130), (6750, -110)] + [tuple(ta[0] - td * 190)]
RAILE = [tuple(ta[1] + td * 130), (7480, -985), (7760, -760), (8040, -330), (8330, 60), (8800, 480), (9500, 800), (10400, 1200), (11400, 1700), (12400, 2250), (13300, 2650), (13950, 2830), (14330, 2900)]
ECRL = [(7300, -4300), (7900, -2900), (8330, -1700), (8480, -1000), (8454, -312), (8420, 400), (8600, 1300), (9150, 2300), (9712, 3356), (10250, 4300), (10700, 5600)]
def spline(P, step):
    P = np.array(P, float); tck, _ = splprep(P.T, s=0, k=3); q = np.array(splev(np.linspace(0, 1, 60000), tck)).T; s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; n = int(s[-1] / step); u = np.linspace(0, s[-1], n + 1); return np.stack([np.interp(u, s, q[:, 0]), np.interp(u, s, q[:, 1])], 1)
h13 = ni.gaussian_filter(D[13]["h"], 1.1); lowS = ni.gaussian_filter(D[13]["h"], 5); k = np.clip((lowS - 12) / 25, 0, 1); h13 = lowS * (1 - k) + h13 * k  # flat land: remove the treetop noise
sea13 = D[13]["h"] <= 0.01; lab, n = ni.label(sea13); sz = np.bincount(lab.ravel()); sz[0] = 0; sea13 = lab == sz.argmax(); sea13 = ni.binary_fill_holes(ni.binary_closing(sea13, iterations=3)); l2, n2 = ni.label(~sea13); z2 = np.bincount(l2.ravel()); z2[0] = 0; sea13 |= (z2 < 9000)[l2] & ~sea13; m13 = float(D[13]["mpp"])
sd = ni.distance_transform_edt(sea13) * m13 - ni.distance_transform_edt(~sea13) * m13; sd = ni.gaussian_filter(sd, 1.2)  # + inside the sea
rail = spline(RAILW + [tuple(ta[0] - td * 90), tuple(ta[0]), tuple(ta[0] + td * 80), tuple(ta[0] + td * 160), tuple(ta[0] + td * 230), tuple(ta[1]), tuple(ta[1] + td * 70)] + RAILE, 10); ec = spline(ECRL, 20); rv = spline(RIVER, 25)
L = len(rail) * 10; print("line length km", L / 1000)
i0, i1 = [int(np.argmin(np.hypot(*(rail - t).T))) for t in ta]
ry = np.maximum(sample(13, rail[:, 0], rail[:, 1], h13), 4.2); ry[i0:i1 + 1] = np.nan; good = ~np.isnan(ry); ry[i0 - 3:i1 + 4] = np.nan; good = ~np.isnan(ry); idx = np.arange(len(ry)); ry = np.interp(idx, idx[good], ry[good]); ry[i0 - 14:i0 + 1] = 15.2; ry[i1:i1 + 14] = 14.2; ry = np.minimum.accumulate(ry - idx * .2) + idx * .2; ry = np.minimum.accumulate((ry + idx * .2)[::-1])[::-1] - idx * .2; lowr = ni.minimum_filter1d(ry, 41); ry = ni.gaussian_filter1d(lowr * .6 + ry * .4, 22, mode="nearest"); w = np.exp(-(np.maximum(0, np.maximum(i0 - 6 - idx, idx - i1 - 6)) / 22.) ** 2); ry = ry * (1 - w) + np.interp(idx, [i0, i1], [15.2, 14.2]) * w
print("tunnel at", i0, i1, "grade max", np.abs(np.gradient(ry, 10)).max(), "y", ry.min(), ry.max())
rt, vt = cKDTree(rail), cKDTree(rv); rarc = np.arange(len(rv)) * 25.
half = np.interp(rv[:, 0], [-21000, 0, 3500, 7000, 9000, 10800, 12500, 14500], [38, 46, 52, 56, 62, 90, 170, 230])
BARS = [(6180, -1815, 95, 20, .28), (6420, -1868, 120, 17, .1), (5120, -2620, 90, 18, .8), (3900, -3750, 150, 24, 1.5)]
CO = np.array([(-15880, 7800), (-7650, 12676), (-5520, 13742), (-2300, 15150), (-1950, 15250), (-1700, 14500), (-1254, 13760), (-35, 13590), (1551, 13827), (2756, 14279), (4261, 14931), (5566, 15483), (8801, 16484), (12500, 17400)], float)  # shoreline traced from maps
def coast(X, Z): x = np.interp(Z, np.arange(-16000, 12501, 50.), ni.gaussian_filter1d(np.interp(np.arange(-16000, 12501, 50.), CO[:, 0], CO[:, 1]), 5)); return (X - x) * .93
def build(x0, x1, z0, z1, step, fine):
    X, Z = np.meshgrid(np.arange(x0, x1 + 1, step), np.arange(z0, z1 + 1, step)); P = np.stack([X, Z], -1).reshape(-1, 2); g = sample(13, X, Z, h13); s = coast(X, Z)
    g = np.maximum(g, 2.6 + np.clip(-s / 120, 0, 1.2)); beach = np.clip((s + 55) / 110, 0, 1); g = np.where(s > -55, g * (1 - beach) + (-5) * beach, g); g = np.where(s > 30, np.minimum(g, -1), g); g = np.where(s > 55, -5 - np.minimum(s - 55, 1500) * .008, g)
    d, i = vt.query(P); d = d.reshape(X.shape); i = i.reshape(X.shape); hw = half[i]; bank = np.clip((d - hw) / 46, 0, 1); bed = -1.8
    if fine:
        base = np.minimum(g, 3.2 + np.maximum(0, d - hw) * .16); g = np.where(d < hw + 60, np.where(d < hw, bed + (WL + .3 - bed) * np.clip((d - hw + 16) / 16, 0, 1) ** 1.5, (WL + .3) * (1 - bank) + np.maximum(base, WL + .3) * bank), g)
        for bx, bz, a, b, an in BARS:
            c_, s_ = np.cos(an), np.sin(an); u = ((X - bx) * c_ + (Z - bz) * s_) / a; v = (-(X - bx) * s_ + (Z - bz) * c_) / b; q = 1 - u * u - v * v; g = np.where((q > -1.2) & (d < hw + 10), np.maximum(g, WL - .55 + 1.35 * np.clip(q + .3, -1, 1)), g)
    d, i = rt.query(P); d = d.reshape(X.shape); i = i.reshape(X.shape); intun = (i > i0 - 15) & (i < i1 + 14); ty = ry[i] - .75; w = np.clip((d - (13 if fine else 30)) / 34, 0, 1); w = w * w * (3 - 2 * w); water = g < WL
    g = np.where(intun | (d > 62) | (water & (X > 14250)), g, ty * (1 - w) + g * w); return X, Z, g
META = {"wl": WL}
def save(n, g, x0, z0, step): np.clip(np.round(g * (50 if n[0] in "ab" else 10)), -32000, 32000).astype("<i2").tofile(f"{O}/{n}.bin"); META[n] = dict(nx=g.shape[1], nz=g.shape[0], x0=x0, z0=z0, step=step, k=.02 if n[0] in "ab" else .1); print(n, g.shape, g.min().round(1), g.max().round(1))
prev = []
for n, b in dict(a=(-16400, -9800, -3696, 4200), b=(3400, 15608, -4200, 4200)).items():
    b = [b[0], b[0] + int((b[1] - b[0]) / 14) * 14, b[2], b[2] + int((b[3] - b[2]) / 14) * 14]; X, Z, g = build(*b, 14, True); save(n, g, b[0], b[2], 14); prev.append(g)
X, Z, g = build(-22000, 18000, -12000, 12000, 50, False); save("mid", g, -22000, -12000, 50); gm = g
X, Z = np.meshgrid(np.arange(-100000, 60001, 400.), np.arange(-80000, 80001, 400.)); g = sample(10, X, Z); g = np.where(g <= 0.3, np.minimum(-6, g), np.maximum(g, 3)); save("far", np.clip(g, -30, 2400), -100000, -80000, 400)
META["rail"] = [[round(float(a), 1), round(float(y), 2), round(float(c), 1)] for (a, c), y in zip(rail, ry)]; META["tun"] = [i0, i1]; META["river"] = [[round(float(a)), round(float(b)), round(float(q))] for (a, b), q in zip(rv[::4], half[::4])]; META["ecrl"] = [[round(float(a), 1), round(float(b), 1)] for a, b in ec]
META["coast"] = [[int(b), int(a)] for a, b in CO]
json.dump(META, open(f"{O}/meta.json", "w"))
from PIL import Image
def hs(g, s): gy, gx = np.gradient(g, s); v = np.clip(.6 + (-gx - gy) * 1.6, 0, 1); r = np.stack([v * .8, v * .95, v * .6], -1); r[g < WL] = [.1, .35, .5]; return Image.fromarray((np.clip(r, 0, 1) * 255).astype(np.uint8))
hs(prev[0], 14).save(f"{S}/pa.png"); hs(prev[1], 14).save(f"{S}/pb.png"); hs(gm, 50).save(f"{S}/pm.png")

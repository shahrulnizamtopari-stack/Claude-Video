#!/usr/bin/env python3
"""Real ground for the film. Heights: public elevation tiles (open 'terrarium' set). Line, stations, tunnel: OpenStreetMap contributors (ODbL).
The profile is fitted to the published figures (691 m climb, 10.7 to 27.9 degrees). Depth of the gaps under the viaducts is an ESTIMATE.
World metres: x east, z south, y up; origin 5.4162 N 100.2733 E. usage: terrain.py <folder with dem/ and osm/>"""
import sys, os, json, math, numpy as np
from scipy import ndimage as ni
from scipy.interpolate import splprep, splev
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw, ImageFilter
S = sys.argv[1]; O = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "geo"); LA, LO = 5.4162, 100.2733; KX = math.cos(math.radians(LA)) * 111320; KZ = 110574
D = {k: np.load(f"{S}/dem/{k}.npz") for k in ("d14", "d12", "d9")}
def world(la, lo): return (lo - LO) * KX, -(la - LA) * KZ
def sample(k, X, Z, sg=0, order=1):
    d = D[k]; h = ni.gaussian_filter(d["h"], sg) if sg else d["h"]; n = 2 ** int(d["z"]); la = np.radians(LA - Z / KZ); lo = LO + X / KX
    px = ((lo + 180) / 360 * n - d["x0"]) * 256 - .5; py = ((1 - np.arcsinh(np.tan(la)) / math.pi) / 2 * n - d["y0"]) * 256 - .5; return ni.map_coordinates(h, [py, px], order=order, mode="nearest")
# ---- the line (from the lower station up) ----
P = [(431, 868), (418, 822), (390, 780), (343, 680), (322, 630), (299, 576), (281, 533), (245, 454), (191, 333), (154, 245), (107, 137), (74, 81), (50, 30), (28, -22), (6, -90), (-29, -182), (-72, -291), (-93, -344), (-117, -396), (-158, -455), (-238, -533), (-285, -583), (-318, -628), (-345, -676), (-352, -689), (-369, -719.5), (-386, -750), (-393, -763), (-423, -817), (-438, -846)]
tck, _ = splprep(np.array(P, float).T, s=120, k=3); q = np.array(splev(np.linspace(0, 1, 40000), tck)).T; s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; ST = 5.0; N = int(s[-1] / ST); u = np.arange(N + 1) * ST; rail = np.stack([np.interp(u, s, q[:, 0]), np.interp(u, s, q[:, 1])], 1)
near = lambda x, z: int(np.argmin(np.hypot(rail[:, 0] - x, rail[:, 1] - z)))
i0, i1 = near(-351, -688), near(-385, -749); a, b = rail[i0].copy(), rail[i1].copy(); L = (i1 - i0)
for i in range(i0 - 26, min(i1 + 24, N + 1)):  # straight through the tunnel, easing back into the curve on both sides
    e = max(0, i0 - 2 - i, i - i1 - 2) / 22; k = 1 - min(1, e); k = k * k * k * (k * (6 * k - 15) + 10); rail[i] = rail[i] * (1 - k) + (a + (b - a) * (i - i0) / L) * k
sm = ni.gaussian_filter1d(rail, 2.5, axis=0, mode='nearest'); sm[i0 - 1:i1 + 2] = rail[i0 - 1:i1 + 2]; sm[0], sm[-1] = rail[0], rail[-1]; rail = sm; s = np.r_[0, np.cumsum(np.hypot(*np.diff(rail, axis=0).T))]; N = int(round(s[-1] / ST)); u = np.linspace(0, s[-1], N + 1); rail = np.stack([np.interp(u, s, rail[:, 0]), np.interp(u, s, rail[:, 1])], 1); i0, i1 = near(*a), near(*b)  # points evenly spaced again
g = sample("d14", rail[:, 0], rail[:, 1], 1.2); ds = np.r_[0, np.hypot(*np.diff(rail, axis=0).T)]; arc = np.cumsum(ds); tot = arc[-1]
sl = np.gradient(ni.gaussian_filter1d(g, 7, mode="nearest"), arc); lo_, hi_ = math.tan(math.radians(10.8)), math.tan(math.radians(27.8)); sl = np.clip(sl, lo_, hi_); k0, k1 = i0 - 3, i1 + 3; sl[k0:k1] = np.clip(sl[k0:k1].mean(), .4, hi_); sl[:6] = np.linspace(lo_, sl[6], 6)
for _ in range(60): # the climb must come out at 691 m
    e = 691 - np.sum((sl[1:] + sl[:-1]) / 2 * ds[1:]); sl = np.clip(sl + e / tot, lo_, hi_); sl = ni.gaussian_filter1d(sl, 1.0, mode="nearest")
ry = 38 + np.r_[0, np.cumsum((sl[1:] + sl[:-1]) / 2 * ds[1:])]; ty = np.linspace(ry[i0 - 3], ry[i1 + 3], i1 - i0 + 7); ry[i0 - 3:i1 + 4] = ty
print("length", tot, "climb", ry[-1] - ry[0], "max slope", math.degrees(math.atan(np.max(np.gradient(ry, arc)))), "min", math.degrees(math.atan(np.min(np.gradient(ry, arc)))), "tunnel idx", i0, i1, "off ground", (ry - g).min().round(1), (ry - g).max().round(1))
A = lambda x, z: near(x, z) * ST
VIA = [(75, 330, 13), (415, 475, 9), (560, 640, 11), (700, 750, 8), (1010, 1050, 7), (1130, 1185, 9), (1255, 1375, 14), (1440, 1480, 7), (1585, 1660, 12), (1700, 1735, 8), (1905, 1950, 9)]  # eleven gaps: from, to (metres along the line), depth
LOOP = [(505 - 48, 505 + 48), (930 - 60, 930 + 60)]  # 1923 lower section, today's one
LOOP = [(880, 1000)]; OLD = (345, 412)
VIA = [v for v in VIA]; print("stations m along", dict(mid=A(58, 45), clare=A(-72, -291), viad=A(-238, -533), t0=i0 * ST, t1=i1 * ST))
# ---- grids ----
R3 = cKDTree(np.stack([np.interp(np.arange(0, tot, 1.), arc, rail[:, 0]), np.interp(np.arange(0, tot, 1.), arc, rail[:, 1])], 1)); RY = np.interp(np.arange(0, tot, 1.), arc, ry); vd = np.zeros(len(RY)); hwA = np.full(len(RY), 3.3); s1 = np.arange(len(RY))
for a_, b_, dp in VIA: m = (s1 > a_) & (s1 < b_); c = np.sin(np.pi * (s1[m] - a_) / (b_ - a_)) ** .75; vd[m] = dp * c
for a_, b_ in LOOP + [OLD]: m = (s1 > a_ - 12) & (s1 < b_ + 12); hwA[m] = 5.6
rs = np.random.RandomState(4)
def fbm(X, Z, w):
    o = 0
    for k in range(4): r = rs.rand(256, 256); f = 2 ** k / w; o = o + .5 ** k * (ni.map_coordinates(r, [(Z * f) % 256, (X * f) % 256], order=1, mode="grid-wrap") - .5)
    return o
meta = {}
def save(n, g, x0, z0, st, k): np.clip(np.round(g / k), -32000, 32000).astype("<i2").tofile(f"{O}/{n}.bin"); meta[n] = dict(nx=g.shape[1], nz=g.shape[0], x0=x0, z0=z0, step=st, k=k); print(n, g.shape, g.min().round(1), g.max().round(1))
def base(X, Z):
    n = np.hypot(X, Z); a = sample("d14", X, Z, 1.0); b = sample("d12", X, Z, .6); w = np.clip((n - 3500) / 1200, 0, 1); inside = (np.abs(X) < 5200) & (np.abs(Z) < 5200); return np.where(inside, a * (1 - w) + b * w, b)
def rl(X, Z, g, st):
    d, i = R3.query(np.stack([X, Z], -1).reshape(-1, 2), distance_upper_bound=90); d = d.reshape(X.shape); i = np.minimum(i.reshape(X.shape), len(RY) - 1); ok = np.isfinite(d); y = RY[i] - .62; v = np.where(ok, vd[i], 0); hw = hwA[i]; d = np.where(ok, d, 90)
    # smooth natural hill close to the line height first, so cuts and banks stay small
    w = 1 - np.clip((d - 14) / 62, 0, 1); w = w * w * (3 - 2 * w); hill = g + (np.clip(y - ni.gaussian_filter(g, 3), -30, 40)) * w; side = hill - y
    cut = np.maximum(0, d - hw) * 1.5; fill = -np.maximum(0, d - hw) * .72; h1 = y + np.clip(side * np.clip((d - hw + 1) / 7, 0, 1), fill, cut); gv = y - v - np.minimum(d, 40) * .0 + np.clip(side, -4, 7) * np.clip(d / 30, 0, 1); k = np.clip(v / 2.5, 0, 1); near_ = h1 * (1 - k) + gv * k
    t = (i > i0 * ST) & (i < i1 * ST) & ok; f = np.clip((d - 40) / 45, 0, 1); f = f * f * (3 - 2 * f); out = near_ * (1 - f) + hill * f
    if t.any(): e = np.minimum(i - i0 * ST, i1 * ST - i); roof = y + 8.2 + np.clip(e, 0, 30) * .22 - np.maximum(0, d - 9) * .3; out = np.where(t & (d < 60), np.maximum(roof, hill * (1 - f) * 0 + np.where(d < 45, roof, hill)), out)
    return np.where(ok, out, g), d
st = 3; X, Z = np.meshgrid(np.arange(-1002, 1003, st), np.arange(-1302, 1303, st)); ga = base(X, Z); ga = np.maximum(ga, 6); d0 = R3.query(np.stack([X, Z], -1).reshape(-1, 2))[0].reshape(X.shape); ga = ga + fbm(X, Z, 46) * 5.5 * np.clip((d0 - 10) / 50, 0, 1) + fbm(X, Z, 14) * 1.3 * np.clip((d0 - 5) / 20, 0, 1); ga, _ = rl(X, Z, ga, st); save("a", ga, -1002, -1302, st, .03)
sea = lambda g: np.where(g <= .4, -4., np.maximum(g, 2.2))
X, Z = np.meshgrid(np.arange(-9000, 15001, 40.), np.arange(-12000, 12001, 40.)); gm = base(X, Z); gm = np.where(np.abs(X) + np.abs(Z) < 2400, gm, gm); gm = sea(gm); lab, n = ni.label(gm < 0); z = np.bincount(lab.ravel()); z[0] = 0; hole = (gm < 0) & (z[lab] < 400); ii = ni.distance_transform_edt(hole, return_distances=False, return_indices=True); gm = np.where(hole, gm[ii[0], ii[1]], gm); save("mid", gm, -9000, -12000, 40, .1)
X, Z = np.meshgrid(np.arange(-90000, 90001, 400.), np.arange(-90000, 90001, 400.)); gf = sample("d9", X, Z); save("far", np.where(gf <= .4, -8, np.maximum(gf, 2.5)), -90000, -90000, 400, .1)
meta["rail"] = [[round(float(x), 2), round(float(y), 3), round(float(z), 2)] for (x, z), y in zip(rail, ry)]; meta["st"] = ST; meta["tun"] = [int(i0), int(i1)]; meta["via"] = VIA; meta["loop"] = LOOP[0]; meta["old"] = OLD; meta["mid_s"] = A(58, 45); meta["wl"] = 0.2
# ---- town and road mask over the middle grid (24 km), and buildings near the lower station ----
N = 4096; f = lambda la, lo: tuple((np.array(world(la, lo)) + [9000, 12000]) * N / 24000); ch = [Image.new("L", (N, N), 0) for _ in range(3)]; dr = [ImageDraw.Draw(c) for c in ch]
for e in json.load(open(f"{S}/osm/road.json"))["elements"]:
    p = [f(v["lat"], v["lon"]) for v in e.get("geometry", [])]; t = e["tags"]
    if "landuse" in t and len(p) > 2: dr[0].polygon(p, fill=255)
    elif "highway" in t and len(p) > 1: dr[1].line(p, fill=255, width={"motorway": 4, "trunk": 4}.get(t["highway"], 2))
# the open map only outlines part of the built-up land: low ground close to a mapped road counts as town as well
rd = ni.gaussian_filter((np.asarray(ch[1]) > 0).astype("f4"), 13); hi = ni.zoom(gm, N / gm.shape[0], order=1, grid_mode=True, mode="nearest")[:N, :N]; ch[0] = Image.fromarray(np.where((rd > .035) & (hi < 55) & (hi > 1) & ~((hi > 22) & (rd < .06)), 255, np.asarray(ch[0])).astype("uint8"))
Image.merge("RGB", [ch[0].filter(ImageFilter.GaussianBlur(1.5)), ch[1], ch[2]]).save(f"{O}/town.png", optimize=True); um = np.asarray(ch[0]); print("urban", um.mean() / 255)
bl = []
for e in json.load(open(f"{S}/osm/b1.json"))["elements"]:
    p = np.array([world(v["lat"], v["lon"]) for v in e.get("geometry", [])])
    if len(p) < 4: continue
    c = p.mean(0); e_ = np.diff(p, axis=0); k = np.argmax(np.hypot(*e_.T)); an = math.atan2(e_[k][1], e_[k][0]); r = np.array([[math.cos(an), math.sin(an)], [-math.sin(an), math.cos(an)]]); q_ = (p - c) @ r.T; w_, d_ = np.ptp(q_, axis=0); m = (q_.max(0) + q_.min(0)) / 2 @ r; lv = e["tags"].get("building:levels", "")
    if w_ < 5 or d_ < 4 or R3.query(c)[0] < 24 + max(w_, d_) / 2: continue
    h = float(lv) * 3.1 + 1 if lv.replace(".", "").isdigit() else 0; bl.append([round(float(v), 1) for v in (*(c + m), w_, d_, an, h)])
meta["bld"] = bl; print("buildings", len(bl))
json.dump(meta, open(f"{O}/meta.json", "w"))
gy, gx = np.gradient(ga, 3); v = np.clip(.6 + (-gx - gy) * .7, 0, 1); im = Image.fromarray((np.stack([v, v, v * .8], -1) * 255).astype(np.uint8)); dd = ImageDraw.Draw(im); dd.line([((x + 1002) / 3, (z + 1302) / 3) for x, z in rail[::3]], fill=(255, 0, 0)); im.save(f"{S}/pa.png"); v = np.where(gm < 0, .2, np.clip(.4 + gm / 1200, 0, 1)); Image.fromarray((v * 255).astype(np.uint8)).save(f"{S}/pm.png")

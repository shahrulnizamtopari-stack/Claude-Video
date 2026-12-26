#!/usr/bin/env python3
"""Real ground for the film. Heights: public elevation tiles (open 'terrarium' set). Lake, roads, buildings: OpenStreetMap contributors (ODbL).
The valley under the lake is an ESTIMATE (published average depth 6.6 m). World metres: x east, z south, y up; origin = Dataran Putra, 2.9352 N 101.6911 E.
usage: terrain.py <folder with dem/ and osm/>"""
import sys, os, json, math, numpy as np
from scipy import ndimage as ni
from PIL import Image, ImageDraw, ImageFilter
S = sys.argv[1]; O = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "geo"); LA, LO = 2.9352, 101.6911; KX = math.cos(math.radians(LA)) * 111320; KZ = 110574
D = {}
for k in ("d14", "d12", "d10"):
    d = np.load(f"{S}/dem/{k}.npz"); h = d["h"].copy(); m = ni.median_filter(h, 5); bad = np.abs(h - m) > (14 if k == "d14" else 90); h[bad] = m[bad]; D[k] = dict(h=h, z=int(d["z"]), x0=int(d["x0"]), y0=int(d["y0"]))
W = lambda la, lo: ((lo - LO) * KX, -(la - LA) * KZ)
def sample(k, X, Z, sg=0):
    d = D[k]; h = ni.gaussian_filter(d["h"], sg) if sg else d["h"]; n = 2 ** d["z"]; la = np.radians(LA - Z / KZ); lo = LO + X / KX
    px = ((lo + 180) / 360 * n - d["x0"]) * 256 - .5; py = ((1 - np.arcsinh(np.tan(la)) / math.pi) / 2 * n - d["y0"]) * 256 - .5; return ni.map_coordinates(h, [py, px], order=1, mode="nearest")
js = lambda n: json.load(open(f"{S}/osm/{n}.json"))["elements"]; rels = {e["id"]: e for e in js("rels")}
def rings(e, role):
    seg = [[W(v["lat"], v["lon"]) for v in m["geometry"]] for m in e["members"] if m["role"] == role and m.get("geometry")]; out = []
    while seg:
        s = seg.pop(0); go = True
        while go and s[0] != s[-1]:
            go = False
            for i, t in enumerate(seg):
                if t[0] == s[-1]: s = s + t[1:]
                elif t[-1] == s[-1]: s = s + t[::-1][1:]
                elif t[-1] == s[0]: s = t[:-1] + s
                elif t[0] == s[0]: s = t[::-1][:-1] + s
                else: continue
                seg.pop(i); go = True; break
        if len(s) > 3: out.append(s)
    return out
lake = rels[8181948]
def mask(x0, z0, st, nx, nz, up=2):
    im = Image.new("L", (nx * up, nz * up), 0); d = ImageDraw.Draw(im); q = lambda r: [((x - x0) / st * up + up / 2, (z - z0) / st * up + up / 2) for x, z in r]
    for r in rings(lake, "outer"): d.polygon(q(r), fill=255)
    for r in rings(lake, "inner"): d.polygon(q(r), fill=0)
    return np.asarray(im.resize((nx, nz), Image.BOX)) / 255.
# ---- water level: the elevation data already shows the full lake ----
X, Z = np.meshgrid(np.arange(-1900, 1501, 4.), np.arange(-1300, 1801, 4.)); L = mask(-1900, -1300, 4, X.shape[1], X.shape[0]); g0 = sample("d14", X, Z, 2.4); print("heights on the lake", np.percentile(g0[L > .99], [5, 25, 50, 75, 95])); WL = 21.0
rs = np.random.RandomState(4)
def fbm(X, Z, w):
    o = 0
    for k in range(4): r = rs.rand(256, 256); f = 2 ** k / w; o = o + .5 ** k * (ni.map_coordinates(r, [(Z * f) % 256, (X * f) % 256], order=1, mode="grid-wrap") - .5)
    return o
PADS = [(0, 1, 104, 60, WL + 8.0), (126, -385, 112, 150, WL + 25.0), (-226, -97, 66, 14, WL - 1.5), (-150, -60, 40, 22, WL + 4.4), (-75, 165, 26, 40, WL + 7.4), (-120, 380, 30, 60, WL + 7.4)] # x, z, flat radius, ramp, height
def ground(X, Z, st, L, g):
    ins = ni.distance_transform_edt(L > .5) * st; out = ni.distance_transform_edt(L <= .5) * st
    land = WL + 1.3 + np.minimum(out, 60) * .02 + np.maximum(g - WL - 1.0, 0) * np.clip(out / 45, 0, 1) ** .8
    if st < 10: land += (fbm(X, Z, 60) * 1.6 + fbm(X, Z, 16) * .4) * np.clip(out / 60, 0, 1)
    for x, z, r, w, h in PADS:
        d = np.hypot(X - x, Z - z); k = 1 - np.clip((d - r) / w, 0, 1); k = k * k * (3 - 2 * k)
        if h is None: h = float(land[d < r].mean()) + 5
        land = land * (1 - k) + h * k; PH.append((x, z, round(h, 2)))
    dp = 12.5 * (1 - np.exp(-ins / 42)) + (fbm(X, Z, 45) * 2.2 if st < 10 else 0) * np.clip(ins / 30, 0, 1); bed = WL + .4 - dp - np.clip((Z + 900) / 2700, 0, 1) * 1.5 * np.clip(ins / 60, 0, 1)
    k = np.clip((L - .25) / .5, 0, 1); return land * (1 - k) + np.minimum(bed, WL + .4) * k
PH = []; meta = {}
def save(n, g, x0, z0, st, k): np.clip(np.round(g / k), -32000, 32000).astype("<i2").tofile(f"{O}/{n}.bin"); meta[n] = dict(nx=g.shape[1], nz=g.shape[0], x0=x0, z0=z0, step=st, k=k); print(n, g.shape, g.min().round(1), g.max().round(1))
ga = ground(X, Z, 4, L, g0); save("a", ga, -1900, -1300, 4, .02); meta["pads"] = PH[:]
X, Z = np.meshgrid(np.arange(-7500, 7501, 25.), np.arange(-7500, 7501, 25.)); Lm = mask(-7500, -7500, 25, X.shape[1], X.shape[0], 8); g = sample("d12", X, Z, .8); gm = ground(X, Z, 25, Lm, g)
i0, i1, j0, j1 = (-1900 + 7500) // 25, (1500 + 7500) // 25, (-1300 + 7500) // 25, (1800 + 7500) // 25; e = sample("d14", X, Z, 1.0); inA = (X >= -1900) & (X <= 1500) & (Z >= -1300) & (Z <= 1800); gm = np.where(inA, ni.map_coordinates(ga, [(Z + 1300) / 4, (X + 1900) / 4], order=1, mode="nearest"), gm); save("mid", gm, -7500, -7500, 25, .05)
X, Z = np.meshgrid(np.arange(-70000, 70001, 250.), np.arange(-70000, 70001, 250.)); g = sample("d10", X, Z, .8); lo = g <= .6; lab, n = ni.label(lo); sz = np.bincount(lab.ravel()); sz[0] = 0; sea = lo & (sz[lab] > 900); gf = np.where(sea, -8., np.maximum(g, WL + 2.2)); save("far", gf, -70000, -70000, 250, .1)
meta["wl"] = WL
# ---- plan picture over the inner grid: R roads, G built-up ground, B paving ----
N = 4096; sc = N / 3400; H = int(3100 * sc); q = lambda p: [((x + 1900) * sc, (z + 1300) * sc) for x, z in p]; ch = [Image.new("L", (N, H), 0) for _ in range(3)]; dr = [ImageDraw.Draw(c) for c in ch]
WD = dict(motorway=15, trunk=14, primary=12, secondary=10, tertiary=8, motorway_link=8, trunk_link=8, primary_link=8); roads = []
for e in js("road"):
    p = [W(v["lat"], v["lon"]) for v in e["geometry"]]; w = WD.get(e["tags"]["highway"], 8); lane = e["tags"].get("lanes", ""); w = max(w, float(lane) * 3.4 + 1.5) if lane.isdigit() else w; dr[0].line(q(p), fill=255, width=max(3, int(w * sc)), joint="curve"); roads.append((p, w, e["tags"].get("bridge", "") not in ("", "no")))
bl = []
for e in js("bld") + [dict(rels[8452797], geometry=None)]:
    if not e.get("geometry"): continue
    p = [W(v["lat"], v["lon"]) for v in e["geometry"]]; p = p[:-1] if p[0] == p[-1] else p
    if len(p) < 3: continue
    a = np.array(p); ar = abs(np.sum(a[:, 0] * np.roll(a[:, 1], -1) - a[:, 1] * np.roll(a[:, 0], -1))) / 2; c = a.mean(0)
    if ar < 40: continue
    dr[1].line(q(p + p[:1]), fill=255, width=int(16 * sc)); dr[1].polygon(q(p), fill=255); lv = e["tags"].get("building:levels", ""); keep = [p[0]]
    for v in p[1:]:
        if math.hypot(v[0] - keep[-1][0], v[1] - keep[-1][1]) > .8: keep.append(v)
    bl.append(dict(id=e["id"], a=round(ar), l=float(lv) if lv.replace(".", "").isdigit() else 0, p=[[round(x, 1), round(z, 1)] for x, z in keep]))
for x, z, r, *_ in PADS[:1]: dr[2].ellipse([((x - 83 + 1900) * sc), ((z - 83 + 1300) * sc), ((x + 83 + 1900) * sc), ((z + 83 + 1300) * sc)], fill=255)
ch[1] = ch[1].filter(ImageFilter.GaussianBlur(9 * sc)); ch[0] = ch[0].filter(ImageFilter.GaussianBlur(.6)); Image.merge("RGB", ch).save(f"{O}/plan.png", optimize=True); meta["plan"] = [-1900, -1300, 3400, 3100]
json.dump(bl, open(f"{O}/bld.json", "w"), separators=(",", ":")); print("buildings", len(bl), "roads", len(roads))
json.dump([[[round(x, 1), round(z, 1)] for x, z in p] + [[w, int(b)]] for p, w, b in roads if any(abs(x) < 7000 and abs(z) < 7000 for x, z in p)], open(f"{O}/road.json", "w"), separators=(",", ":"))
json.dump(meta, open(f"{O}/meta.json", "w")); print(meta["pads"])
gy, gx = np.gradient(ga, 4); v = np.clip(.62 + (-gx - gy) * 1.2, 0, 1) * np.where(ga < WL, .5, 1); Image.fromarray((v * 255).astype("u1")).save(f"{S}/pa.png"); Image.fromarray((np.clip(gf / 900, 0, 1) ** .5 * 255).astype("u1")).save(f"{S}/pf.png")

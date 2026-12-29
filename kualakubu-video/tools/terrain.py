#!/usr/bin/env python3
"""Real ground for the film. Heights: public elevation tiles (open 'terrarium' set). Rivers, roads, buildings: OpenStreetMap contributors (ODbL).
World metres: x east, z south, y up; origin = 3.5530 N 101.6600 E, between Ampang Pecah and Kuala Kubu Bharu.
The valley floor of the old town is levelled a little, the river beds are cut by hand, and the small valley of the old dam is an ILLUSTRATION (nobody recorded its shape).
usage: terrain.py <folder with dem/ and osm/>"""
import sys, os, json, math, gzip, numpy as np
from scipy import ndimage as ni
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw, ImageFilter
S = sys.argv[1]; O = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "geo"); LA, LO = 3.5530, 101.6600; KX = math.cos(math.radians(LA)) * 111320; KZ = 110574
D = {}
for k in ("d14", "d12", "d10"):
    d = np.load(f"{S}/dem/{k}.npz"); h = d["h"].copy(); m = ni.median_filter(h, 5); bad = np.abs(h - m) > (14 if k == "d14" else 90); h[bad] = m[bad]; D[k] = dict(h=h, z=int(d["z"]), x0=int(d["x0"]), y0=int(d["y0"]))
W = lambda la, lo: ((lo - LO) * KX, -(la - LA) * KZ)
def sample(k, X, Z, sg=0):
    d = D[k]; h = ni.gaussian_filter(d["h"], sg) if sg else d["h"]; n = 2 ** d["z"]; la = np.radians(LA - Z / KZ); lo = LO + X / KX
    px = ((lo + 180) / 360 * n - d["x0"]) * 256 - .5; py = ((1 - np.arcsinh(np.tan(la)) / math.pi) / 2 * n - d["y0"]) * 256 - .5; return ni.map_coordinates(h, [py, px], order=1, mode="nearest")
js = lambda n: json.load(open(f"{S}/osm/{n}.json"))["elements"]; sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
rs = np.random.RandomState(4)
def fbm(X, Z, w):
    o = 0
    for k in range(4): r = rs.rand(256, 256); f = 2 ** k / w; o = o + .5 ** k * (ni.map_coordinates(r, [(Z * f) % 256, (X * f) % 256], order=1, mode="grid-wrap") - .5)
    return o
X0, Z0, NX, NZ = -1200, -2300, 601, 851; X, Z = np.meshgrid(X0 + 4. * np.arange(NX), Z0 + 4. * np.arange(NZ)); g = sample("d14", X, Z, 1.7)
# ---- rivers: water level follows the lowest ground on the way down ----
def dense(p, st=4.):
    out = []
    for (a, b), (c, d) in zip(p[:-1], p[1:]):
        n = max(1, int(math.hypot(c - a, d - b) / st)); out += [(a + (c - a) * i / n, b + (d - b) * i / n) for i in range(n)]
    return np.array(out + [p[-1]])
def line(name):
    segs = [[W(v["lat"], v["lon"]) for v in e["geometry"]] for e in js("water") if e["type"] == "way" and e["tags"].get("waterway") in ("river", "stream") and e["tags"].get("name") == name]; s = segs.pop(0); go = True
    while segs and go:
        go = False
        for i, t in enumerate(segs):
            if math.dist(t[0], s[-1]) < 3: s = s + t[1:]
            elif math.dist(t[-1], s[0]) < 3: s = t[:-1] + s
            else: continue
            segs.pop(i); go = True; break
    return dense(s)
kubu, sel = line("Sungai Kubu"), line("Sungai Selangor")
def level(p, end=None):
    y = sample("d14", p[:, 0], p[:, 1], 2.0); y = np.minimum.accumulate(ni.gaussian_filter1d(y, 12)); y = ni.gaussian_filter1d(np.minimum.accumulate(y), 25); return y
ys = level(sel) - 1.6; i = int(np.argmin(np.hypot(*(sel - kubu[-1]).T))); yk = np.maximum(level(kubu) - 1.6, ys[i]); print("Kubu", len(kubu), kubu[0].round(), kubu[-1].round(), yk[0].round(1), yk[-1].round(1), "| Selangor", ys[0].round(1), ys[i].round(1), ys[-1].round(1))
# the mock-up valley of the dam
DX, DZ = -620., 130.; dax = lambda z: DX + 16 * np.sin((z - 40) / 95.); dfl = lambda z: 66 - (z + 140) * .017; POND = float(dfl(DZ - 6) + 6.6); zz = np.arange(-190, 560, 4.); dam = np.stack([dax(zz), zz], 1); yd = dfl(zz)
P = np.concatenate([kubu, sel]); Y = np.concatenate([yk, ys]); R = np.concatenate([np.full(len(kubu), 7.5), np.full(len(sel), 13.)]); T = cKDTree(P); d, ix = T.query(np.stack([X, Z], -1)); B = ni.gaussian_filter(Y[ix], 10); w = ni.gaussian_filter(R[ix], 3); d = d + (fbm(X, Z, 34) * 5)
# the floor of the old town: flat ground on both banks, a little over the river
FL = (sm(300, 90, np.hypot((X - 10) / 1.0, np.maximum(np.abs(Z - 270) - 260, 0)))) * sm(17, 9, g - B)
g = g * (1 - FL) + (B + 3.4 + np.clip(g - B - 3.4, -1, 14) * .32 + np.clip(d / 90, 0, 1) * .7) * FL
lo = B + 2.3 + fbm(X, Z, 20) * .5; g = np.where(d < 160, np.maximum(g, lo), g); g += (fbm(X, Z, 60) * 1.2 + fbm(X, Z, 14) * .35) * sm(6, 22, g - B) + fbm(X, Z, 18) * .18
g = np.where(d < 420, np.maximum(g, B + 1.7), g); k = sm(w + 9, w - 1, d); bed = B - 1.7 * np.clip(1 - (d / (w + 1)) ** 2, 0, 1) - .05 + np.clip((d - w) / 9, 0, 1) * 2.0; g = g * (1 - k) + np.minimum(g, bed) * k
# the railway strip: a level bed 74 m east of the old street, and the station yard (see assets/layout.js)
ax_, az_, dx_, dz_ = 80., 60., -.12289, .99242; ls = (X - ax_) * dx_ + (Z - az_) * dz_; ln = (X - ax_) * dz_ - (Z - az_) * dx_
yT = lambda s: 52.9 - (s + 70) * .0022; kt = sm(24, 6, np.abs(ln - 73)) * sm(-150, -90, ls) * sm(740, 660, ls); ks = sm(12, 0, np.maximum(np.abs(ls - 338) - 44, np.abs(ln - 66) - 12)); kt = np.maximum(kt, ks); g = g * (1 - kt) + yT(ls) * kt; meta_trk = dict(y0=52.9, k=.0022)
# the dam valley
dd = np.abs(X - dax(Z)) + fbm(X, Z, 30) * 7; vf = dfl(Z) + .5 + np.where(dd > 13, ((dd - 13) / 11.) ** 1.62 * 1.15, 0) - .9 * np.clip(1 - (np.abs(X - dax(Z) - 5 * np.sin(Z / 21.)) / 3.4) ** 2, 0, 1) * sm(DZ - 10, DZ + 30, Z); vf = np.minimum(vf, dfl(Z) + 27) + fbm(X, Z, 24) * 1.1 * sm(14, 40, dd); kv = sm(175, 95, np.abs(X - DX)) * sm(-190, -110, Z) * sm(560, 430, Z); g = g * (1 - kv) + vf * kv
Bd = np.where(Z < DZ, POND, dfl(Z) - .55); B = np.where((np.abs(X - DX) < 140) & (Z > -180) & (Z < 500), Bd, B)
meta = dict(trk=meta_trk, dam=dict(x=DX, z=DZ, pond=POND, floor=float(dfl(DZ))), wl=-60)
def save(n, g, x0, z0, st, k): np.clip(np.round(g / k), -32000, 32000).astype("<i2").tofile(f"{O}/{n}.bin"); meta[n] = dict(nx=g.shape[1], nz=g.shape[0], x0=x0, z0=z0, step=st, k=k); print(n, g.shape, g.min().round(1), g.max().round(1))
ga = g; save("a", ga, X0, Z0, 4, .02); save("b", B, X0, Z0, 4, .02); np.save(f"{S}/ga.npy", ga); np.save(f"{S}/B.npy", B)
XM, ZM = np.meshgrid(np.arange(-7500, 7501, 25.), np.arange(-7500, 7501, 25.)); gm = sample("d14", XM, ZM, 2.0) ; far1 = np.maximum(np.abs(XM), np.abs(ZM)) > 3900; gm = np.where(far1, sample("d12", XM, ZM, .8), gm); inA = (XM >= X0) & (XM <= X0 + 2400) & (ZM >= Z0) & (ZM <= Z0 + 3400); gm = np.where(inA, ni.map_coordinates(ga, [(ZM - Z0) / 4, (XM - X0) / 4], order=1, mode="nearest"), gm); save("mid", gm, -7500, -7500, 25, .05)
XF, ZF = np.meshgrid(np.arange(-70000, 70001, 250.), np.arange(-70000, 70001, 250.)); gf = np.maximum(sample("d10", XF, ZF, .8), 2.); save("far", gf, -70000, -70000, 250, .1)
# ---- plan picture over the inner grid: R roads, G built-up ground ----
N = 2048; sc = N / 2400; H = int(3400 * sc); q = lambda p: [((x - X0) * sc, (z - Z0) * sc) for x, z in p]; ch = [Image.new("L", (N, H), 0) for _ in range(3)]; dr = [ImageDraw.Draw(c) for c in ch]
WD = dict(motorway=15, trunk=10, primary=9.5, secondary=9, tertiary=8, unclassified=7, residential=6, service=4.5, living_street=5, trunk_link=6, primary_link=6); roads = []
for e in js("road"):
    p = [W(v["lat"], v["lon"]) for v in e["geometry"]]; w = WD.get(e["tags"]["highway"], 6)
    if w > 5: dr[0].line(q(p), fill=255, width=max(3, int(w * sc)), joint="curve"); roads.append((p, w, e["tags"].get("bridge", "") not in ("", "no")))
bl = []
for e in js("bld"):
    p = [W(v["lat"], v["lon"]) for v in e["geometry"]]; p = p[:-1] if p[0] == p[-1] else p
    if len(p) < 3: continue
    a = np.array(p); ar = abs(np.sum(a[:, 0] * np.roll(a[:, 1], -1) - a[:, 1] * np.roll(a[:, 0], -1))) / 2; c = a.mean(0)
    if ar < 30 or not (X0 - 900 < c[0] < X0 + 3300 and Z0 - 600 < c[1] < Z0 + 3400): continue
    dr[1].line(q(p + p[:1]), fill=255, width=int(9 * sc)); dr[1].polygon(q(p), fill=255); lv = e["tags"].get("building:levels", ""); keep = [p[0]]
    for v in p[1:]:
        if math.hypot(v[0] - keep[-1][0], v[1] - keep[-1][1]) > .8: keep.append(v)
    bl.append(dict(a=round(ar), l=float(lv) if lv.replace(".", "").isdigit() else 0, p=[[round(x, 1), round(z, 1)] for x, z in keep]))
ch[1] = ch[1].filter(ImageFilter.GaussianBlur(4 * sc)); ch[0] = ch[0].filter(ImageFilter.GaussianBlur(.6)); Image.merge("RGB", ch).save(f"{O}/plan.png", optimize=True); meta["plan"] = [X0, Z0, 2400, 3400]
json.dump(bl, open(f"{O}/bld.json", "w"), separators=(",", ":")); print("buildings", len(bl), "roads", len(roads))
json.dump([[[round(x, 1), round(z, 1)] for x, z in p] + [[w, int(b)]] for p, w, b in roads if any(abs(x) < 4000 and abs(z) < 4500 for x, z in p)], open(f"{O}/road.json", "w"), separators=(",", ":"))
rd = lambda p, y: [[round(float(a), 1), round(float(b), 1), round(float(c), 2)] for (a, b), c in zip(p[::3], y[::3])]
meta["kubu"] = rd(kubu, yk); json.dump(meta, open(f"{O}/meta.json", "w"), separators=(",", ":"))
gy, gx = np.gradient(ga, 4); v = np.clip(.55 + (-gx - gy) * .9, 0, 1)[..., None] * np.stack([.6 + .4 * np.clip((ga - 45) / 60, 0, 1), np.full(ga.shape, .85), np.full(ga.shape, .6)], -1); v[ga < B + .02] = (.2, .45, .9); v[(ga >= B) & (ga < B + 3.05)] *= (.8, .9, 1.4); Image.fromarray((np.clip(v, 0, 1) * 255).astype("u1")).save(f"{S}/pa.png")

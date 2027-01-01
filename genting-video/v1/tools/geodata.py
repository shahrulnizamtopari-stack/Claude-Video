#!/usr/bin/env python3
"""python3 -I tools/geodata.py <folder with dem/X_Y.png (terrarium z14) and osm/c*.json>
Writes assets/geo/line.json (stations, pylons, roads, buildings) and two height grids (near.bin, far.bin; int16, decimetres above the lower station).
Local frame: origin = lower station (Gohtong Jaya), +x = along the cable uphill, +z = to the right of it, y = metres above the lower station."""
import sys, json, glob, math, os
import numpy as np
from PIL import Image
R = sys.argv[1]; A = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/geo")
n14 = 2 ** 14; gx = lambda lo: (lo + 180) / 360 * n14 * 256; gy = lambda la: (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n14 * 256
T = {tuple(map(int, os.path.basename(f)[:-4].split("_"))): f for f in glob.glob(R + "/dem/*_*.png")}; X0 = min(k[0] for k in T); Y0 = min(k[1] for k in T); X1 = max(k[0] for k in T); Y1 = max(k[1] for k in T)
H = np.zeros(((Y1 - Y0 + 1) * 256, (X1 - X0 + 1) * 256), np.float32)
for (x, y), f in T.items():
    a = np.asarray(Image.open(f).convert("RGB")).astype(np.float32); H[(y - Y0) * 256:(y - Y0 + 1) * 256, (x - X0) * 256:(x - X0 + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
N, W = {}, {}
for f in glob.glob(R + "/osm/c*.json"):
    for e in json.load(open(f))["elements"]:
        if e["type"] == "node": N[e["id"]] = e
        elif e["type"] == "way": W[e["id"]] = e
L = [N[i] for i in next(w for w in W.values() if w.get("tags", {}).get("name") == "Genting Skyway" and "aerialway" in w["tags"])["nodes"]][::-1]
la0, lo0 = L[0]["lat"], L[0]["lon"]; my, mx = 110574.0, 111320 * math.cos(math.radians(la0)); E = lambda la, lo: ((lo - lo0) * mx, (la - la0) * my)
e1 = E(L[-1]["lat"], L[-1]["lon"]); D = math.hypot(*e1); c, s = e1[0] / D, e1[1] / D
loc = lambda la, lo: (lambda e, n: (e * c + n * s, e * s - n * c))(*E(la, lo))  # +z to the right (south-east) of the line
geo = lambda x, z: (la0 + (x * s - z * c) / my, lo0 + (x * c + z * s) / mx)
def height(x, z):
    la, lo = geo(x, z); px = (lo + 180) / 360 * n14 * 256 - X0 * 256 - .5; l = np.radians(la); py = (1 - np.arcsinh(np.tan(l)) / math.pi) / 2 * n14 * 256 - Y0 * 256 - .5
    px = np.clip(px, 0, H.shape[1] - 2); py = np.clip(py, 0, H.shape[0] - 2); i, j = px.astype(int), py.astype(int); u, v = px - i, py - j
    return (H[j, i] * (1 - u) + H[j, i + 1] * u) * (1 - v) + (H[j + 1, i] * (1 - u) + H[j + 1, i + 1] * u) * v
def blur(a, k):
    for ax in (0, 1):
        p = np.pad(a, [(k, k) if i == ax else (0, 0) for i in (0, 1)], mode="edge"); q = np.cumsum(p, axis=ax); q = np.concatenate([np.zeros_like(np.take(q, [0], ax)), q], ax); m = 2 * k + 1
        a = (np.take(q, range(m, q.shape[ax]), ax) - np.take(q, range(0, q.shape[ax] - m), ax)) / m
    return a
H = blur(blur(H, 1), 1)  # the survey is 30 m data: smooth the steps
def patch_spikes():
    """The survey has false peaks (radar errors, up to +100 m; Ulu Kali, the real top, is about 1,772 m). Each is cut out and filled smoothly from its rim."""
    global H
    px = lambda la, lo: ((lo + 180) / 360 * n14 * 256 - X0 * 256, (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n14 * 256 - Y0 * 256)
    for x, z, a, b in ((2880, 10, 300, 210), (3150, -2930, 220, 220), (3520, -3180, 160, 160), (2960, -1300, 260, 260)):
        u, v = px(*geo(x, z)); r = int(max(a, b) / 9.5) + 3; i, j = int(u), int(v); w = H[j - r:j + r + 1, i - r:i + r + 1].copy(); yy, xx = np.mgrid[-r:r + 1, -r:r + 1] * 9.53
        al, ac = xx * c - yy * s, xx * s + yy * c; m = (al / a) ** 2 + (ac / b) ** 2 < 1; w[m] = w[~m].mean()
        for _ in range(6000): w[1:-1, 1:-1] = np.where(m[1:-1, 1:-1], (w[:-2, 1:-1] + w[2:, 1:-1] + w[1:-1, :-2] + w[1:-1, 2:]) / 4, w[1:-1, 1:-1])
        H[j - r:j + r + 1, i - r:i + r + 1] = w
patch_spikes()
base = float(height(np.array([0.]), np.array([0.]))[0]); G = {}
for name, x0, x1, z0, z1, st in (("near", -400, 4000, -700, 700, 10), ("far", -3600, 7600, -5400, 5400, 50)):
    xs, zs = np.arange(x0, x1 + 1, st), np.arange(z0, z1 + 1, st); Z, X = np.meshgrid(zs, xs, indexing="ij"); h = height(X.astype(float), Z.astype(float)) - base
    (h * 10).round().astype("<i2").tofile(f"{A}/{name}.bin"); G[name] = [x0, z0, st, len(xs), len(zs)]
pyl = [[round(v, 1) for v in loc(p["lat"], p["lon"])] for p in L]
roads, bl = [], []
for w in W.values():
    t = w.get("tags", {}); p = [loc(N[i]["lat"], N[i]["lon"]) for i in w["nodes"] if i in N]
    if len(p) < 2 or not any(-700 < q[0] < 4600 and abs(q[1]) < 1700 for q in p): continue
    if t.get("highway") in ("trunk", "primary", "secondary", "tertiary", "unclassified", "residential", "service", "motorway", "trunk_link", "primary_link"):
        k = t["highway"]; roads.append([{"motorway": 11, "trunk": 11, "primary": 10, "secondary": 9, "tertiary": 8}.get(k, 6 if k != "service" else 4.5), 1 if t.get("bridge") else 0, [round(v, 1) for q in p for v in q]])
    if "building" in t and w["nodes"][0] == w["nodes"][-1]:
        a = abs(sum(p[i][0] * p[i + 1][1] - p[i + 1][0] * p[i][1] for i in range(len(p) - 1))) / 2
        if a < 60: continue
        try: hh = float(t.get("height") or 0)
        except ValueError: hh = 0
        try: lv = float(t.get("building:levels") or 0)
        except ValueError: lv = 0
        bl.append([t.get("name", ""), t["building"], hh or lv * 3.3, round(a), [round(v, 1) for q in p[:-1] for v in q]])
json.dump({"grid": G, "base": round(base, 1), "line": pyl, "roads": roads, "blds": bl}, open(A + "/line.json", "w"), separators=(",", ":"), ensure_ascii=False)
print("base", base, "D", D, "roads", len(roads), "blds", len(bl), {k: os.path.getsize(f"{A}/{k}") for k in os.listdir(A)})
for p in pyl: print(p, round(float(height(np.array([p[0]]), np.array([p[1]]))[0]) - base, 1))
xs = np.arange(0, D + 1, 50.); print([int(v) for v in height(xs, xs * 0) - base])
for b in sorted(bl, key=lambda b: -b[3])[:45]: print(b[0], b[1], b[2], b[3], b[4][:2])

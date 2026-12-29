#!/usr/bin/env python3
"""OpenStreetMap extract (map.json tiles in a folder) -> assets/geo/ibai.json + far.png + near.png for the Kuala Ibai scene.
Local frame: origin at 5.2838 N 103.1706 E, +x = towards the qibla wall (WNW), +z = towards the front jetty (NNE), metres. python3 tools/geodata.py TILES_DIR
PNG channels: R,G = signed distance to the shore (land +), 16 bit, 0.02 m steps; B = 0. near_m.png / far_m.png: R road or paving, G wood floor, B beach."""
import sys, glob, json, math, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
A = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/geo"); N, W, R = {}, {}, {}
for f in glob.glob(sys.argv[1] + "/*.json"):
    for e in json.load(open(f))["elements"]: {"node": N, "way": W, "relation": R}[e["type"]][e["id"]] = e
a = math.atan2(9.3, 23.5); C, S = math.cos(a), math.sin(a)
def P(n):
    x = (N[n]["lon"] - 103.1706) * 111320 * math.cos(math.radians(5.2838)); z = -(N[n]["lat"] - 5.2838) * 110574; return (round(-C * x - S * z, 2), round(S * x - C * z, 2))
pts = lambda w: [P(n) for n in w["nodes"] if n in N]; tg = lambda w: w.get("tags", {})
foot = pts(W[468894455])[:-1] + pts(W[468894456])[:-1]
bridges = [pts(W[i]) for i in (544807050, 998323480, 998323481)]
rel = [r for r in R.values() if tg(r).get("natural") == "water" and r["id"] and any(m["ref"] == 297028686 for m in r["members"])][0]
lines = [pts(W[m["ref"]]) for m in rel["members"] if m["ref"] in W] + [pts(w) for w in W.values() if tg(w).get("natural") == "coastline"]
WD = {"trunk": 14, "primary": 11, "tertiary": 8, "residential": 6, "unclassified": 6.5, "service": 5.5, "living_street": 5, "footway": 2.4, "path": 2.4, "track": 3}
roads = [(WD.get(tg(w)["highway"].replace("_link", ""), 4), pts(w)) for w in W.values() if "highway" in tg(w) and not tg(w).get("bridge")]
woods = [pts(w) for w in W.values() if tg(w).get("natural") in ("wood", "scrub")]; parks = [pts(w) for w in W.values() if tg(w).get("amenity") == "parking"]
blds = [pts(w)[:-1] for w in W.values() if tg(w).get("building")]
def raster(span, n, name):
    k = n / span; q = lambda p: (n / 2 + p[0] * k, n / 2 + p[1] * k); o = 4
    im = Image.new("L", (n, n), 0); d = ImageDraw.Draw(im); [d.line([q(p) for p in l], fill=255, width=2) for l in lines if len(l) > 1]
    E = lambda x, z: (int(n / 2 + (-C * x - S * z) * k), int(n / 2 + (S * x - C * z) * k))
    for s in ((60, 60), (380, 0), (100, 550), (1000, -600), (-50, 0), (0, -600)):
        u = E(*s)
        if 0 <= u[0] < n and 0 <= u[1] < n and im.getpixel(u) == 0: ImageDraw.floodfill(im, u, 128)
    w = np.asarray(im) == 128; w = nd.binary_dilation(w, iterations=1); sea = None
    sd = (nd.distance_transform_edt(~w) - nd.distance_transform_edt(w)) / k; sd = nd.gaussian_filter(sd, max(1.0, 1.6 * k))
    g = Image.new("L", (n, n), 0); d = ImageDraw.Draw(g); [d.polygon([q(p) for p in l], fill=90) for l in woods if len(l) > 2]
    cl = Image.new("L", (n, n), 0); dd = ImageDraw.Draw(cl); [dd.line([q(p) for p in pts(x)], fill=255, width=2) for x in W.values() if tg(x).get("natural") == "coastline" and len(pts(x)) > 1]
    cd = nd.distance_transform_edt(np.asarray(cl) == 0) / k; ga = np.asarray(g).copy(); ga[(cd < 55) & (sd > 0)] = 160; g = Image.fromarray(ga); d = ImageDraw.Draw(g)
    [d.polygon([q(p) for p in l], fill=255) for l in parks]; [d.line([q(p) for p in l], fill=255, width=max(1, round(wd * k)), joint="curve") for wd, l in roads if len(l) > 1]
    v = np.clip((sd + 655) / 0.02, 0, 65535).astype(np.uint32); Image.fromarray(np.dstack([v >> 8, v & 255, v * 0]).astype(np.uint8)).save(f"{A}/{name}.png", optimize=True); G = np.asarray(g); Image.fromarray(np.dstack([(G == q) * 255 for q in (255, 90, 160)]).astype(np.uint8)).save(f"{A}/{name}_m.png", optimize=True); return sd, np.asarray(g), k, n, cd
near, far = raster(420, 1050, "near"), raster(3600, 1200, "far")
rng = np.random.default_rng(4)
bm = Image.new("L", (1200, 1200), 0); d = ImageDraw.Draw(bm); [d.polygon([(600 + p[0] / 3, 600 + p[1] / 3) for p in b], fill=255) for b in blds if len(b) > 2]; bm = nd.binary_dilation(np.asarray(bm) > 0, iterations=2)
def at(m, x, z): sd, g, k, n, cd = m; i, j = int(n / 2 + x * k), int(n / 2 + z * k); return (sd[j, i], g[j, i], cd[j, i]) if 0 <= i < n and 0 <= j < n else (0, 0, 0)
T = []; noise = nd.gaussian_filter(rng.standard_normal((400, 400)), 5); noise /= noise.std()
while len(T) < 3 * 5200:
    r = 60 + 1500 * rng.random() ** 1.9; t = rng.random() * 6.283; x, z = r * math.cos(t), r * math.sin(t); m = near if max(abs(x), abs(z)) < 205 else far; sd, g, cd = at(m, x, z)
    if sd < 5 or g == 255 or cd < 45: continue
    if bm[int(600 + z / 3), int(600 + x / 3)]: continue
    nn = noise[int(200 + z / 9), int(200 + x / 9)]; p = (0.95 if g == 90 else 0.62 + 0.35 * nn) * (0.25 if sd < 11 else 1)
    if rng.random() > p: continue
    T += [round(x, 1), round(z, 1), round(float(rng.uniform(9, 17) if sd > 12 else rng.uniform(5, 10)), 1)]
json.dump({"foot": foot, "bridges": bridges, "trees": T, "blds": [[round(v, 1) for p in b for v in p] for b in blds if len(b) > 2], "coast": round(min(math.hypot(*p) for w in W.values() if tg(w).get("natural") == "coastline" for p in pts(w)))}, open(f"{A}/ibai.json", "w"), separators=(",", ":"))
print("foot", foot); print("bridges", bridges); print("area", abs(sum(foot[i - 1][0] * foot[i][1] - foot[i][0] * foot[i - 1][1] for i in range(len(foot))) / 2)); print("coast m", min(math.hypot(*p) for w in W.values() if tg(w).get("natural") == "coastline" for p in pts(w)))

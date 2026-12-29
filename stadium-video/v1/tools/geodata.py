#!/usr/bin/env python3
"""OpenStreetMap extract (map.json tiles in a folder) -> assets/geo/{bj.json,near_m.png,far_m.png}: Bukit Jalil around the national stadium. (c) OpenStreetMap contributors, ODbL.
Local frame, metres: origin = centre of the stadium, +x = south (long axis), +z = west (main gate), y up. python3 tools/geodata.py TILES_DIR
Masks: R road or parking, G wood, B paving round the stadium."""
import sys, glob, json, math, os, re
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
A = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/geo"); N, W, R = {}, {}, {}
for f in glob.glob(sys.argv[1] + "/*.json"):
    for e in json.load(open(f))["elements"]: {"node": N, "way": W, "relation": R}[e["type"]][e["id"]] = e
def P(n): x = (N[n]["lon"] - 101.6911) * 111320 * math.cos(math.radians(3.0547)) - 29.9; z = -(N[n]["lat"] - 3.0547) * 110574 - 2.67; return (round(z, 2), round(-x, 2))
pts = lambda w: [P(n) for n in w["nodes"] if n in N]; tg = lambda w: w.get("tags", {})
# the 36 roof bays as traced on the map: average the four quarters into one table of ring nodes
bays = [pts(w)[:-1] for w in W.values() if 618405000 < w["id"] < 618412000 and tg(w).get("building") == "roof"]; bays = [b for b in bays if any(math.hypot(p[0] / 143, p[1] / 112.8) > .95 for p in b) and any(math.hypot(p[0] / 143, p[1] / 112.8) < .6 for p in b)]
cnt = {}
for b in bays:
    for p in b: cnt[p] = cnt.get(p, 0) + 1
def table(lo, hi, a, b):
    q = [p for p, c in cnt.items() if c > 1 and lo < math.hypot(p[0] / 143, p[1] / 112.8) < hi]; o = [[] for _ in range(10)]
    ang = sorted((math.atan2(p[1] / b, p[0] / a) % (2 * math.pi), p) for p in q); i0 = min(range(len(ang)), key=lambda i: min(ang[i][0], 2 * math.pi - ang[i][0])); print("ring nodes", len(ang))
    for j in range(len(ang)):
        k = j % 36; p = ang[(i0 + j) % len(ang)][1]; k = k if k <= 18 else 36 - k; k = k if k <= 9 else 18 - k; o[k].append((abs(p[0]), abs(p[1])))
    return [[round(float(np.mean([v[i] for v in l])), 2) for i in (0, 1)] for l in o]
OUT, INN = table(.9, 1.1, 143.5, 112.5), table(.3, .7, 77, 43); OUT[0][1] = INN[0][1] = OUT[9][0] = INN[9][0] = 0; print("bays", len(bays), "\n", OUT, "\n", INN)
WD = {"motorway": 15, "trunk": 14, "primary": 11, "secondary": 10.5, "tertiary": 8.5, "residential": 7, "unclassified": 7.5, "service": 5.5, "living_street": 5, "footway": 2.4, "path": 2, "track": 3, "motorway_link": 8, "trunk_link": 8, "secondary_link": 7, "tertiary_link": 7, "pedestrian": 6, "steps": 2.4}
roads = [(WD.get(tg(w)["highway"], 4), pts(w), tg(w)["highway"]) for w in W.values() if "highway" in tg(w) and not tg(w).get("tunnel")]
woods = [pts(w) for w in W.values() if tg(w).get("natural") in ("wood", "scrub") or tg(w).get("landuse") == "forest"]; green = [pts(w) for w in W.values() if tg(w).get("landuse") in ("grass", "recreation_ground", "greenfield") or tg(w).get("leisure") in ("park", "pitch")]
parks = [pts(w) for w in W.values() if tg(w).get("amenity") == "parking" and not tg(w).get("building")]
inside = lambda p, k=1.0: math.hypot(p[0] / 146, p[1] / 116) < k
B = []
for w in W.values():
    t = tg(w); b = t.get("building"); p = pts(w)[:-1]
    if not b or len(p) < 3 or b == "roof" and any(inside(q, 1.02) for q in p) or any(inside(q, 1.0) for q in p) or b != "roof" and any(inside(q, 1.36) or abs(q[0]) < 40 and 100 < q[1] < 260 for q in p): continue
    ar = abs(sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p))) / 2); lv = re.findall(r"[\d.]+", t.get("building:levels", "")); ht = re.findall(r"[\d.]+", t.get("height", "")); s = abs(math.sin(w["id"] * 1.7))
    h = float(ht[0]) if ht else float(lv[0]) * 3.3 + 2 if lv else {"house": 7.5, "terrace": 7.5, "semidetached_house": 8, "bungalow": 6, "roof": 4.5, "apartments": 45 + 75 * s, "commercial": 13 + 10 * s, "retail": 13, "industrial": 10, "office": 40, "school": 13, "university": 18, "parking": 16}.get(b, 9 + 6 * s)
    if ar < 30: continue
    if b == "roof": h = min(h, 6) if ar < 1500 else 12
    B.append([round(h, 1), [round(v, 1) for q in p for v in q], 1 if b == "roof" else 0])
def raster(span, n, name):
    k = n / span; q = lambda p: (n / 2 + p[0] * k, n / 2 + p[1] * k); ch = []
    for kind in range(3):
        g = Image.new("L", (n, n), 0); d = ImageDraw.Draw(g)
        if kind == 0: [d.polygon([q(p) for p in l], fill=255) for l in parks if len(l) > 2]; [d.line([q(p) for p in l], fill=255, width=max(1, round(wd * k)), joint="curve") for wd, l, h in roads if len(l) > 1 and h not in ("footway", "path", "steps")]; d.ellipse([*q((-152, -122)), *q((152, 122))], fill=0)
        if kind == 1: [d.polygon([q(p) for p in l], fill=255) for l in woods if len(l) > 2]
        if kind == 2: d.ellipse([*q((-160, -130)), *q((160, 130))], fill=255); d.polygon([q(p) for p in ((-34, 100), (34, 100), (42, 160), (-42, 160))], fill=255); [d.line([q(p) for p in l], fill=255, width=max(1, round(wd * k))) for wd, l, h in roads if h in ("footway", "path", "steps") and len(l) > 1]
        ch.append(np.asarray(g))
    Image.fromarray(np.dstack(ch)).filter(__import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(.6)).save(f"{A}/{name}.png", optimize=True); return ch, k, n
near, far = raster(640, 1280, "near_m"), raster(3600, 1800, "far_m")
bm = Image.new("L", (1800, 1800), 0); d = ImageDraw.Draw(bm); [d.polygon([(900 + b[1][i] / 2, 900 + b[1][i + 1] / 2) for i in range(0, len(b[1]), 2)], fill=255) for b in B]; bm = nd.binary_dilation(np.asarray(bm) > 0, iterations=1)
gm = Image.new("L", (1800, 1800), 0); d = ImageDraw.Draw(gm); [d.polygon([(900 + p[0] / 2, 900 + p[1] / 2) for p in l], fill=255) for l in green if len(l) > 2]; gm = np.asarray(gm)
rng = np.random.default_rng(4); T = []; no = nd.gaussian_filter(rng.standard_normal((900, 900)), 6); no /= no.std()
while len(T) < 3 * 9000:
    r = 155 + 1600 * rng.random() ** 1.5; t = rng.random() * 6.283; x, z = r * math.cos(t), r * math.sin(t)
    if max(abs(x), abs(z)) > 1790 or inside((x, z), 1.13): continue
    (ro, wo, pv), k, n = near if max(abs(x), abs(z)) < 315 else far; i, j = int(n / 2 + x * k), int(n / 2 + z * k); m = max(1, int(4 * k)); 
    if ro[max(0, j - m):j + m + 1, max(0, i - m):i + m + 1].any() and rng.random() < .97 or ro[j, i] or pv[j, i]: continue
    if bm[int(900 + z / 2), int(900 + x / 2)] or (abs(x) < 60 and 100 < z < 260): continue
    p = .95 if wo[j, i] else (.10 if gm[int(900 + z / 2), int(900 + x / 2)] else max(0.05, .30 + .3 * no[int(450 + z / 4), int(450 + x / 4)]))
    if rng.random() > p: continue
    T += [round(x, 1), round(z, 1), round(float(rng.uniform(10, 18) if wo[j, i] else rng.uniform(6, 12)), 1)]
# parked cars in rows inside the car parks near the stadium
cars = []; pm = Image.new("L", (1200, 1200), 0); d = ImageDraw.Draw(pm); [d.polygon([(600 + p[0], 600 + p[1]) for p in l], fill=255) for l in parks if len(l) > 2]; pm = nd.binary_erosion(np.asarray(pm) > 0, iterations=4); rl = Image.new("L", (1200, 1200), 0); d = ImageDraw.Draw(rl); [d.line([(600 + p[0], 600 + p[1]) for p in l], fill=255, width=6) for wd, l, h in roads if len(l) > 1]; rl = np.asarray(rl) > 0
for gx in range(-560, 560, 1):
    for gz in range(-560, 560, 1):
        if gx % 3 or gz % 17 not in (0, 5) or not pm[600 + gz, 600 + gx] or rl[600 + gz, 600 + gx] or bm[int(900 + gz / 2), int(900 + gx / 2)] or inside((gx, gz), 1.1) or rng.random() < .3: continue
        cars += [gx, gz, 0 if gz % 17 else 1]
big = [[wd, [v for p in l for v in p]] for wd, l, h in roads if wd >= 7 and len(l) > 1 and min(math.hypot(*p) for p in l) < 900]
json.dump({"out": OUT, "inn": INN, "trees": T, "blds": B, "cars": cars, "big": big}, open(f"{A}/bj.json", "w"), separators=(",", ":")); print("blds", len(B), "cars", len(cars) // 3, "roads", len(big), os.path.getsize(f"{A}/bj.json"))

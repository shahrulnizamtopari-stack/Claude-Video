#!/usr/bin/env python3
"""Cut Sabah (Malaysia), the Sulu / Tawi-Tawi islands (Philippines) and Kalimantan out of world-atlas countries-10m
-> assets/geo/map.json. Equirectangular, x scaled by cos(5.5N). Malaysia is split: only Borneo polygons kept."""
import json, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "..", "sabah-video", "assets", "geo", "countries-10m.json")
T = json.load(open(SRC))
sx, sy = T["transform"]["scale"]; tx, ty = T["transform"]["translate"]
ARCS = []
for a in T["arcs"]:
    x = y = 0; pts = []
    for dx, dy in a:
        x += dx; y += dy; pts.append((x * sx + tx, y * sy + ty))
    ARCS.append(pts)
def ring(idx):
    out = []
    for i in idx:
        p = ARCS[i] if i >= 0 else ARCS[~i][::-1]
        out.extend(p if not out else p[1:])
    return out
# view: lon 32.6..37.6, lat 29.3..33.5 ; 1 deg lat = K px
LON0, LON1, LAT0, LAT1 = 115.6, 122.2, 3.6, 8.0
C = math.cos(math.radians(5.5))
W = 1000
K = W / ((LON1 - LON0) * C)
H = round((LAT1 - LAT0) * K)
def P(lon, lat): return ((lon - LON0) * C * K, (LAT1 - lat) * K)
def d_of(polys):
    s = []
    for poly in polys:
        for r in poly:
            pts = [P(*q) for q in r]
            s.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z")
    return "".join(s)
want = {"Malaysia": "sabah", "Philippines": "ph", "Indonesia": "indo", "Brunei": "brunei"}
out = {"w": W, "h": H, "k": K, "lon0": LON0, "lat1": LAT1, "c": C, "shapes": {}}
for g in T["objects"]["countries"]["geometries"]:
    n = g.get("properties", {}).get("name")
    if n not in want: continue
    polys = [[ring(r) for r in p] for p in (g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]])]
    keep = []
    for p in polys:
        lons = [q[0] for q in p[0]]; lats = [q[1] for q in p[0]]
        if max(lons) < LON0 or min(lons) > LON1 or max(lats) < LAT0 - 1 or min(lats) > LAT1 + 1: continue
        if n == "Malaysia" and min(lons) < 109: continue      # drop the Peninsula
        keep.append(p)
    out["shapes"][want[n]] = d_of(keep)
# points of interest
POI = {"lahaddatu": (118.33, 5.03), "tgbatu": (119.05, 5.10), "sitangkai": (119.39, 4.66), "bongao": (119.77, 5.03),
       "balimbing": (119.95, 5.08), "jolo": (121.00, 6.05), "kk": (116.07, 5.98), "sandakan": (118.07, 5.84)}
out["poi"] = {k: [round(v, 1) for v in P(*ll)] for k, ll in POI.items()}
json.dump(out, open(os.path.join(ROOT, "assets", "geo", "map.json"), "w"))
print("map", W, H, {k: len(v) for k, v in out["shapes"].items()}, out["poi"])

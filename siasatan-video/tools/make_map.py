#!/usr/bin/env python3
"""Cut Israel, Gaza, West Bank and neighbours out of world-atlas countries-10m (Natural Earth) into SVG paths
-> assets/geo/map.json. Equirectangular, x scaled by cos(31.5N). Palestine is split into Gaza and West Bank by longitude."""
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
LON0, LON1, LAT0, LAT1 = 32.4, 37.8, 29.2, 33.6
C = math.cos(math.radians(31.5))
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
want = {"Israel": "israel", "Palestine": "pal", "Lebanon": "lebanon", "Syria": "syria", "Jordan": "jordan", "Egypt": "egypt"}
out = {"w": W, "h": H, "k": K, "lon0": LON0, "lat1": LAT1, "c": C, "shapes": {}}
for g in T["objects"]["countries"]["geometries"]:
    n = g.get("properties", {}).get("name")
    if n not in want: continue
    polys = [[ring(r) for r in p] for p in (g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]])]
    if n == "Palestine":
        gaza = [p for p in polys if sum(q[0] for q in p[0]) / len(p[0]) < 34.7]
        wb = [p for p in polys if sum(q[0] for q in p[0]) / len(p[0]) >= 34.7]
        out["shapes"]["gaza"] = d_of(gaza); out["shapes"]["westbank"] = d_of(wb)
    else:
        out["shapes"][want[n]] = d_of(polys)
# points of interest
POI = {"jerusalem": (35.21, 31.77), "telaviv": (34.78, 32.08), "gaza": (34.40, 31.42), "reim": (34.47, 31.39),
       "beeri": (34.49, 31.42), "sderot": (34.60, 31.52)}
out["poi"] = {k: [round(v, 1) for v in P(*ll)] for k, ll in POI.items()}
json.dump(out, open(os.path.join(ROOT, "assets", "geo", "map.json"), "w"))
print("map", W, H, {k: len(v) for k, v in out["shapes"].items()}, out["poi"])

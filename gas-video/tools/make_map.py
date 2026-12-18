#!/usr/bin/env python3
"""Cut Indonesia / Malaysia / Singapore / Thailand / Brunei out of world-atlas countries-10m into SVG paths
-> assets/geo/map.json. Equirectangular, x scaled by cos(1.5N). Pipelines are SCHEMATIC (approximate routes)."""
import json, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = json.load(open(os.path.join(ROOT, "..", "sabah-video", "assets", "geo", "countries-10m.json")))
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
LON0, LON1, LAT0, LAT1 = 99.6, 109.6, -3.6, 6.9
C = math.cos(math.radians(1.5)); W = 1000
K = W / ((LON1 - LON0) * C); H = round((LAT1 - LAT0) * K)
def P(lon, lat): return ((lon - LON0) * C * K, (LAT1 - lat) * K)
def d_of(polys):
    s = []
    for poly in polys:
        for r in poly:
            pts = [P(*q) for q in r]
            if all(not (-60 < x < W + 60 and -60 < y < H + 60) for x, y in pts): continue
            s.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z")
    return "".join(s)
want = {"Indonesia": "id", "Malaysia": "my", "Singapore": "sg", "Thailand": "th", "Brunei": "bn"}
out = {"w": W, "h": H, "k": K, "shapes": {}}
for g in T["objects"]["countries"]["geometries"]:
    n = g.get("properties", {}).get("name")
    if n not in want: continue
    polys = [[ring(r) for r in p] for p in (g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]])]
    out["shapes"][want[n]] = d_of(polys)
POI = {"sg": (103.82, 1.35), "batam": (104.03, 1.08), "bintan": (104.45, 1.08), "sumatera": (102.3, -0.6),
       "natuna": (108.2, 3.9), "wnatuna": (105.6, 4.6), "grissik": (103.95, -2.4), "johor": (103.75, 1.75),
       "kerteh": (103.43, 4.51), "jakarta": (106.85, -6.2)}
out["poi"] = {k: [round(v, 1) for v in P(*ll)] for k, ll in POI.items()}
def line(pts): return "M" + "L".join("%.1f %.1f" % P(*p) for p in pts)
# schematic routes (approximate)
out["pipes"] = {
    "natuna": line([(105.6, 4.6), (105.0, 3.3), (104.6, 2.0), (104.1, 1.38), (103.9, 1.33)]),
    "sumatra": line([(103.95, -2.4), (103.75, -1.3), (103.85, -0.1), (104.05, 0.75), (104.0, 1.08), (103.85, 1.28)]),
    "malaysia": line([(103.43, 4.51), (103.65, 3.2), (103.9, 2.2), (103.8, 1.6), (103.78, 1.42)]),
}
json.dump(out, open(os.path.join(ROOT, "assets", "geo", "map.json"), "w"))
print("map", W, H, {k: len(v) for k, v in out["shapes"].items()}, out["poi"])

#!/usr/bin/env python3
"""Peninsular Malaysia states + a schematic ECRL route (station points approximate) -> assets/geo/map.json.
Equirectangular, x scaled by cos(4N). Map box 1000 px wide."""
import json, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = json.load(open(f"{ROOT}/assets/geo/my-states.json"))
LON0, LON1, LAT0, LAT1 = 99.55, 104.75, 1.15, 6.85
C = math.cos(math.radians(4)); W = 1000; K = W / ((LON1 - LON0) * C); H = round((LAT1 - LAT0) * K)
P = lambda lon, lat: ((lon - LON0) * C * K, (LAT1 - lat) * K)
SKIP = {"Sabah", "Sarawak", "Labuan"}
out = {"w": W, "h": H, "states": {}}
for f in G["features"]:
    n = f["properties"]["name"]
    if n in SKIP: continue
    g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    d, best = [], (0, 0, 0)
    for poly in polys:
        for ri, ring in enumerate(poly):
            r = [P(x, y) for x, y in ring]
            a = abs(sum(r[i][0] * r[i - 1][1] - r[i - 1][0] * r[i][1] for i in range(len(r)))) / 2
            if a < 3:
                if ri == 0: break
                continue
            d.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in r[::2] or r) + "Z")
            if ri == 0 and a > best[0]: best = (a, sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r))
    out["states"][n] = {"d": "".join(d), "cx": round(best[1], 1), "cy": round(best[2], 1)}
# schematic ECRL phase-1 line (approximate station positions, for illustration)
ST = [("gombak", "GOMBAK", 101.73, 3.26), ("bentong", "BENTONG", 101.91, 3.52), ("mentakab", "MENTAKAB", 102.35, 3.47),
      ("maran", "MARAN", 102.77, 3.59), ("kotasas", "KOTASAS", 103.30, 3.85), ("kemaman", "KEMAMAN", 103.42, 4.24),
      ("dungun", "DUNGUN", 103.42, 4.75), ("kt", "KUALA TERENGGANU", 103.10, 5.15), ("jerteh", "JERTEH", 102.49, 5.74),
      ("pasirputeh", "PASIR PUTEH", 102.40, 5.83), ("kb", "KOTA BHARU", 102.26, 6.05)]
out["stations"] = [{"id": i, "name": n, "x": round(P(lo, la)[0], 1), "y": round(P(lo, la)[1], 1)} for i, n, lo, la in ST]
pts = [P(lo, la) for _, _, lo, la in ST]
out["route"] = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
out["route_len"] = round(sum(seg), 1)
out["route_at"] = [round(sum(seg[:i]), 1) for i in range(len(pts))]   # cumulative length at each station
json.dump(out, open(f"{ROOT}/assets/geo/map.json", "w"))
print(W, H, len(out["states"]), out["route_len"], out["route_at"])

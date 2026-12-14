"""Malaysia state paths for an inset layout: Peninsula top-left, Borneo moved below-right.
Writes assets/geo/map.json: {"w","h","states":{name:{"d","cx","cy"}}} in px."""
import json, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = json.load(open(f"{ROOT}/assets/geo/my-states.json"))
BORNEO = {"Sabah", "Sarawak", "Labuan"}
# Peninsula drawn larger than Borneo (inset layout, like Malaysian election maps)
KP, KB = 105.0, 60.0              # px per degree
CX = math.cos(math.radians(4))
def proj(lon, lat, b):
    if b:   # Borneo: west tip (109.6E) at x 390, north tip (7.4N) at y 470
        return 390 + (lon - 109.6) * KB * CX, 470 + (7.4 - lat) * KB
    return (lon - 99.6) * KP * CX, (6.75 - lat) * KP
pts = {}
for f in G["features"]:
    n = f["properties"]["name"]; b = n in BORNEO
    g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    pts[n] = [[[proj(x, y, b) for x, y in ring] for ring in poly] for poly in polys]
allp = [p for v in pts.values() for poly in v for ring in poly for p in ring]
x0 = min(p[0] for p in allp); y0 = min(p[1] for p in allp)
x1 = max(p[0] for p in allp); y1 = max(p[1] for p in allp)
out = {"w": round(x1 - x0), "h": round(y1 - y0), "states": {}}
for n, v in pts.items():
    d = []; xs = []; ys = []; area_best = (0, 0, 0)
    for poly in v:
        for ri, ring in enumerate(poly):
            r = [(x - x0, y - y0) for x, y in ring]
            # drop tiny islands
            a = abs(sum(r[i][0] * r[i - 1][1] - r[i - 1][0] * r[i][1] for i in range(len(r)))) / 2
            if a < 4 and ri == 0: break
            if ri == 0 and a > area_best[0]:
                area_best = (a, sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r))
            step = max(1, len(r) // 220)
            rr = r[::step]
            d.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in rr) + "Z")
    out["states"][n] = {"d": "".join(d), "cx": round(area_best[1]), "cy": round(area_best[2])}
json.dump(out, open(f"{ROOT}/assets/geo/map.json", "w"))
print(out["w"], out["h"], {k: (v["cx"], v["cy"]) for k, v in out["states"].items()})

#!/usr/bin/env python3
"""Malaysia at true scale (Peninsula + Borneo) -> assets/geo/map.json, viewBox 1080x430. Labuan/Sabah flagged hot."""
import json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
g = json.load(open(os.path.join(R, "..", "bersatu-video", "assets", "geo", "my-states.json")))
K = 47; P = lambda lo, la: (round((lo - 99.3) * K + 60, 1), round((7.8 - la) * K + 30, 1))
out = []
for f in g["features"]:
    q = f["geometry"]; rs = [q["coordinates"][0]] if q["type"] == "Polygon" else [p[0] for p in q["coordinates"]]
    d = "".join("M" + "L".join("%s,%s" % P(*c[:2]) for c in r) + "Z" for r in rs)
    out.append({"name": f["properties"]["name"], "d": d, "hot": f["properties"]["name"] in ("Sabah", "Labuan")})
json.dump({"shapes": out, "pts": {"klang": P(101.55, 3.13), "labuan": P(115.25, 5.30), "tawau": P(118.12, 4.31)}}, open(os.path.join(R, "assets", "geo", "map.json"), "w"))

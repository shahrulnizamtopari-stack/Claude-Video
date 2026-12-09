#!/usr/bin/env python3
"""Derived stills (grayscale, silhouettes) and the Malaysia map paths (assets/map.json)."""
import os, json
from PIL import Image, ImageOps
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PH = os.path.join(ROOT, "assets", "photos")
for k in ["zahid", "tokmat", "johari", "khairy", "najib"]:
    im = Image.open(os.path.join(PH, f"{k}-cut.png")).convert("RGBA")
    a = im.getchannel("A")
    sil = Image.new("RGBA", im.size, (6, 8, 20, 255)); sil.putalpha(a)
    sil.save(os.path.join(PH, f"{k}-sil.png"))
    if k == "najib":
        g = ImageOps.grayscale(im.convert("RGB")); g = ImageOps.autocontrast(g, cutoff=1).convert("RGBA"); g.putalpha(a)
        g.save(os.path.join(PH, f"{k}-gray.png"))

# topojson -> svg paths for the region
topo = json.load(open(os.path.join(ROOT, "..", "lcs-video", "assets", "geo", "countries-50m.json")))
sc, tr = topo["transform"]["scale"], topo["transform"]["translate"]
arcs = []
for arc in topo["arcs"]:
    x = y = 0; pts = []
    for dx, dy in arc:
        x += dx; y += dy; pts.append((x * sc[0] + tr[0], y * sc[1] + tr[1]))
    arcs.append(pts)
def ring(idx):
    pts = []
    for i in idx:
        a = arcs[i] if i >= 0 else arcs[~i][::-1]
        pts.extend(a if not pts else a[1:])
    return pts
LON0, LON1, LAT0, LAT1 = 99.0, 120.0, -4.5, 8.5
W = 1000; S = W / (LON1 - LON0)
def P(lon, lat): return ((lon - LON0) * S, (LAT1 - lat) * S)
out = {"w": W, "h": round((LAT1 - LAT0) * S), "proj": [LON0, LAT1, S], "c": {}}
want = {"Malaysia", "Indonesia", "Brunei", "Thailand", "Singapore", "Philippines"}
for g in topo["objects"]["countries"]["geometries"]:
    nm = g.get("properties", {}).get("name")
    if nm not in want: continue
    polys = g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]
    parts = []
    for poly in polys:
        r = ring(poly[0])
        lons = [p[0] for p in r]; lats = [p[1] for p in r]
        if max(lons) < LON0 or min(lons) > LON1 or max(lats) < LAT0 or min(lats) > LAT1: continue
        d = "M" + "L".join(f"{P(*p)[0]:.1f},{P(*p)[1]:.1f}" for p in r) + "Z"
        parts.append({"d": d, "lon": sum(lons) / len(lons), "lat": sum(lats) / len(lats), "n": len(r)})
    out["c"][nm] = parts
json.dump(out, open(os.path.join(ROOT, "assets", "map.json"), "w"))
for k, v in out["c"].items(): print(k, len(v), [round(p["lon"], 1) for p in v if p["n"] > 40])
print(P(101.69, 2.93), "putrajaya")

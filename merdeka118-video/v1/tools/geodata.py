#!/usr/bin/env python3
"""Merdeka 118 and its neighbourhood from OpenStreetMap (ODbL). usage: geodata.py <folder with m*.json map tiles> <klcc.json (city-wide footprints)>
Metres. Origin at the tower, x east, z south, y up."""
import sys, json, math, re, os, glob
OSM, KL = sys.argv[1:3]; OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/geo")
WD = {"motorway": 14, "trunk": 13, "primary": 13, "secondary": 11, "tertiary": 9, "residential": 7.5, "unclassified": 7.5, "service": 4.5, "footway": 2.6, "path": 2.4, "pedestrian": 6, "steps": 2.6, "cycleway": 3}
FOOT = ("footway", "path", "pedestrian", "steps", "cycleway"); LA, LO = 3.1417, 101.7006; OX, OZ = 9.4, 9.0; kx = 111320*math.cos(math.radians(LA))
N, W = {}, {}
for f in sorted(glob.glob(OSM+"/m*.json")):
    for e in json.load(open(f))["elements"]:
        if e["type"] == "node": N[e["id"]] = e
        elif e["type"] == "way": W[e["id"]] = e
F = lambda lo, la: (round((lo-LO)*kx-OX, 2), round(-(la-LA)*110574-OZ, 2))
pts = lambda w: [F(N[i]["lon"], N[i]["lat"]) for i in w["nodes"] if i in N]
def area(P): return abs(sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(P, P[1:]+P[:1])))/2
def cen(P): return (sum(p[0] for p in P)/len(P), sum(p[1] for p in P)/len(P))
def inside(p, P):
    r = False; j = len(P)-1
    for i in range(len(P)):
        if (P[i][1] > p[1]) != (P[j][1] > p[1]) and p[0] < (P[j][0]-P[i][0])*(p[1]-P[i][1])/(P[j][1]-P[i][1])+P[i][0]: r = not r
        j = i
    return r
def height(t):
    for k, s in (("height", 1), ("building:levels", 3.6)):
        m = re.match(r"[\d.]+", t.get(k, "") or "")
        if m: return float(m[0])*s
    return 0
def simp(P):
    P = P[:-1] if P[0] == P[-1] else P; Q = [p for i, p in enumerate(P) if abs((P[i-1][0]-p[0])*(P[(i+1) % len(P)][1]-p[1])-(P[i-1][1]-p[1])*(P[(i+1) % len(P)][0]-p[0])) > .5]; return Q if len(Q) > 2 else P
fl = lambda P: [v for p in P for v in p]
TOWER = {645604854, 471963796, 629114913, 629114914, 629126589, 629126767, 629746150, 863227721, 1549426193}; NEW = {1415585083: 34, 1415582919: 0, 1415582916: 0, 1415582918: 220}; STAD = {39922134, 39907518}  # the tower is modelled by hand; these came with the project; the two stadiums
parts, blds, near = [], [], []
for w in W.values():
    t = w.get("tags", {}); P = pts(w)
    if w["id"] in TOWER or w["id"] in STAD or len(P) < 4 or not ("building" in t or "building:part" in t) or t.get("building") == "no" or str(t.get("layer", "0")).startswith("-"): continue
    if w["id"] in NEW:
        if NEW[w["id"]]: near.append([NEW[w["id"]], 1, fl(simp(P)), t.get("name", "")[:28]])
        continue
    if max(map(abs, cen(P))) > 960: continue
    if math.hypot(*cen(P)) < 45: continue
    (parts if "building:part" in t else blds).append((w, P, t))
for w, P, t in blds:
    a = area(P)
    if a < 30: continue
    h = height(t); ins = [q for q in parts if inside(cen(q[1]), P)]
    if ins and sum(area(q[1]) for q in ins) > .55*a: continue
    if h == 0: h = 9+(w["id"] % 5) if a < 400 else 16+(w["id"] % 9) if a > 3000 else 14+(w["id"] % 23)
    if ins: h = min(h, min((height(q[2]) or 20) for q in ins))
    near.append([round(h, 1), 0, fl(simp(P)), t.get("name", "")[:28]])
for w, P, t in parts:
    if area(P) > 40: near.append([round(height(t) or 15, 1), 0, fl(simp(P)), t.get("name", "")[:28]])
lay = lambda t: str(t.get("layer", "0")).startswith("-") or t.get("tunnel", "no") != "no"
rd = [[WD[re.sub("_link", "", t["highway"])] if "lanes" not in t or t["highway"] in FOOT else 3.4*float(re.match(r"\d+", t["lanes"])[0])+.6, 0 if t["highway"] in FOOT else 1, fl(pts(w)), t.get("name", "")] for w in W.values() for t in [w.get("tags", {})] if re.sub("_link", "", t.get("highway", "")) in WD and len(pts(w)) > 1 and not lay(t)]
rail = [[t["railway"], 1 if lay(t) else 0, fl(pts(w)), t.get("name", "")] for w in W.values() for t in [w.get("tags", {})] if t.get("railway") in ("monorail", "light_rail")]
out = dict(near=near, far=[], roads=rd, rail=rail, park=[fl(pts(w)) for w in W.values() if w.get("tags", {}).get("leisure") == "park" and w["id"] != 1137841269 and len(pts(w)) > 3], trees=[v for e in N.values() if e.get("tags", {}).get("natural") == "tree" for v in F(e["lon"], e["lat"])], stad=fl(simp(pts(W[39922134]))), negara=fl(simp(pts(W[39907518]))))
A, B = (-30.45, 21.5), (50.88, -47.9); M = ((A[0]+B[0])/2, (A[1]+B[1])/2); L = math.hypot(B[0]-A[0], B[1]-A[1]); ux, uz = (B[0]-A[0])/L, (B[1]-A[1])/L; LA2, LO2 = 3.1578, 101.7117; k2 = 111320*math.cos(math.radians(LA2))
def K(x, z): e = x*ux-z*uz+M[0]; s = x*uz+z*ux+M[1]; return F(LO2+e/k2, LA2-s/110574)
k = json.load(open(KL))
for src in ("near", "far"):
    for b in k[src]:
        p = b[2]; P = [K(p[i], p[i+1]) for i in range(0, len(p), 2)]; c = cen(P)
        if max(map(abs, c)) < 960 or math.hypot(*c) > 9500: continue
        out["far"].append([b[0], 0, [round(v, 1) for q in P for v in q]])
out["towers"] = [K(-55, 0), K(55, 0)]; json.dump(out, open(OUT+"/m118.json", "w"), separators=(",", ":"))
print({a: len(b) for a, b in out.items()}, os.path.getsize(OUT+"/m118.json")//1024, "kB", out["towers"], "menara KL", F(101.7038, 3.1529)); print("stad", out["stad"]); print("negara", out["negara"])
print([(b[0], [round(v) for v in cen(list(zip(b[2][::2], b[2][1::2])))], b[3]) for b in near if math.hypot(*cen(list(zip(b[2][::2], b[2][1::2])))) < 150])

#!/usr/bin/env python3
"""Bukit Bintang and the Maluri portal from OpenStreetMap (ODbL). usage: geodata.py <osm folder with bb/m0.json, mal/m0.json> <klcc.json (city-wide footprints)>
Metres. x runs along the MRT alignment, z to the right of it (south-east at Bukit Bintang), y up."""
import sys, json, math, re, os
OSM, KL = sys.argv[1:3]; OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/geo")
WD = {"motorway": 14, "trunk": 13, "primary": 13, "secondary": 11, "tertiary": 9, "residential": 7.5, "unclassified": 7.5, "service": 4.5, "footway": 2.6, "path": 2.4, "pedestrian": 6, "steps": 2.6, "cycleway": 3}
FOOT = ("footway", "path", "pedestrian", "steps", "cycleway")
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
def frame(la0, lo0, org, d): # org and direction d in east/south metres
    kx = 111320*math.cos(math.radians(la0)); L = math.hypot(*d); u = (d[0]/L, d[1]/L)
    def T(e, s): e -= org[0]; s -= org[1]; return (round(e*u[0]+s*u[1], 2), round(-e*u[1]+s*u[0], 2))
    return (lambda lo, la: T((lo-lo0)*kx, -(la-la0)*110574)), T
def place(name, la0, lo0, org, d, HT={}):
    el = json.load(open(f"{OSM}/{name}/m0.json"))["elements"]; F, _ = frame(la0, lo0, org, d); N = {e["id"]: F(e["lon"], e["lat"]) for e in el if e["type"] == "node"}; W = [e for e in el if e["type"] == "way"]
    fl = lambda P: [v for p in P for v in p]; pts = lambda w: [N[i] for i in w["nodes"] if i in N]; parts, blds, near = [], [], []
    for w in W:
        t = w.get("tags", {}); P = pts(w)
        if len(P) < 4 or not ("building" in t or "building:part" in t) or t.get("building") == "no" or t.get("railway") == "station" or str(t.get("layer", "0")).startswith("-"): continue
        (parts if "building:part" in t else blds).append((w, P, t))
    for w, P, t in blds:
        a = area(P)
        if a < 30: continue
        h = HT.get(t.get("name", "")) or height(t); ins = [q for q in parts if inside(cen(q[1]), P)]
        if ins and sum(area(q[1]) for q in ins) > .55*a: continue
        if h == 0: h = 11+(w["id"] % 5) if a < 400 else 18+(w["id"] % 9) if a > 3000 else 22+(w["id"] % 23)
        if h < 7 and a > 300: h = h*3.6 if h > 2 else 12
        if ins: h = min(h, min((height(q[2]) or 20) for q in ins))
        near.append([round(h, 1), 0, fl(simp(P)), t.get("name", "")[:28]])
    for w, P, t in parts:
        if area(P) > 40: near.append([round(height(t) or 15, 1), 0, fl(simp(P)), t.get("name", "")[:28]])
    lay = lambda t: str(t.get("layer", "0")).startswith("-") or t.get("tunnel", "no") != "no"
    rd = [[WD[re.sub("_link", "", t["highway"])] if "lanes" not in t or t["highway"] in FOOT else 3.4*float(re.match(r"\d+", t["lanes"])[0])+.6, 0 if t["highway"] in FOOT else 1, fl(pts(w)), t.get("name", "")] for w in W for t in [w.get("tags", {})] if re.sub("_link", "", t.get("highway", "")) in WD and len(pts(w)) > 1 and not lay(t)]
    rail = [[t["railway"], 1 if lay(t) else 0, fl(pts(w)), t.get("name", "")] for w in W for t in [w.get("tags", {})] if t.get("railway") in ("subway", "monorail", "light_rail", "platform")]
    out = dict(near=near, far=[], roads=rd, rail=rail, park=[fl(pts(w)) for w in W if w.get("tags", {}).get("leisure") == "park" and len(pts(w)) > 3], trees=[v for e in el if e["type"] == "node" and e.get("tags", {}).get("natural") == "tree" for v in N[e["id"]]]); return out, frame(la0, lo0, org, d)[0]
bb, F = place("bb", 3.1467, 101.7112, (0, 0), (452, -350), {"Pavilion Kuala Lumpur": 38, "Sungei Wang Plaza": 34, "Lot 10": 32, "Fahrenheit 88": 30, "The Starhill": 30, "Plaza Low Yat": 40})
# city-wide footprints from the KLCC film, moved into this frame
A, B = (-30.45, 21.5), (50.88, -47.9); M = ((A[0]+B[0])/2, (A[1]+B[1])/2); L = math.hypot(B[0]-A[0], B[1]-A[1]); ux, uz = (B[0]-A[0])/L, (B[1]-A[1])/L; LA, LO = 3.1578, 101.7117; kx = 111320*math.cos(math.radians(LA))
def K(x, z): e = x*ux-z*uz+M[0]; s = x*uz+z*ux+M[1]; return F(LO+e/kx, LA-s/110574)
k = json.load(open(KL)); R = 940
for src in ("near", "far"):
    for b in k[src]:
        p = b[2]; P = [K(p[i], p[i+1]) for i in range(0, len(p), 2)]; c = cen(P); ll = max(abs(v) for v in (c[0]*.79+c[1]*.61, c[1]*.79-c[0]*.61))
        if ll < R or math.hypot(*c) > 9500: continue
        bb["far"].append([b[0], 0, [round(v, 1) for q in P for v in q]])
bb["towers"] = [K(-55, 0), K(55, 0)]
mal, _ = place("mal", 3.1235, 101.7275, (-150, 388), (-134, 80))
for n, o in (("bb", bb), ("mal", mal)): json.dump(o, open(f"{OUT}/{n}.json", "w"), separators=(",", ":")); print(n, {a: len(b) for a, b in o.items()}, os.path.getsize(f"{OUT}/{n}.json")//1024, "kB")
print("towers", bb["towers"]); print([[b[3], b[0], [round(v) for v in cen(list(zip(b[2][::2], b[2][1::2])))]] for b in bb["near"] if b[3] and abs(cen(list(zip(b[2][::2], b[2][1::2])))[0]) < 420 and abs(cen(list(zip(b[2][::2], b[2][1::2])))[1]) < 130])
for r in bb["rail"]:
    if r[0] in ("subway", "platform") or "Monorel" in r[3]: print(r[0], r[1], r[3], [(round(a), round(b)) for a, b in zip(r[2][::2], r[2][1::2]) if abs(a) < 420 and abs(b) < 400][:14])
for r in mal["rail"]: print("mal", r[0], r[1], r[3], [(round(a), round(b)) for a, b in zip(r[2][::2], r[2][1::2]) if abs(a) < 260 and abs(b) < 200][:12])

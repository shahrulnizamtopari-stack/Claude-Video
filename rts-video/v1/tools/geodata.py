#!/usr/bin/env python3
"""RTS Link viaduct, Johor Causeway, both shores and their buildings from OpenStreetMap (ODbL). usage: geodata.py <folder with t_*.json map tiles>
Metres. Origin = the border on the viaduct; x runs along the straight part towards Singapore, z towards the Causeway (west), y up."""
import sys, json, glob, math, re, os, random
from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/geo"); random.seed(4)
N, W, R = {}, {}, {}
for f in sorted(glob.glob(sys.argv[1]+"/t_*.json")):
    for e in json.load(open(f))["elements"]: {"node": N, "way": W, "relation": R}[e["type"]][e["id"]] = e
LA, LO = 1.4560, 103.7826; kx = 111320*math.cos(math.radians(LA)); D = (.54483, .83855)
def F(i): x = (N[i]["lon"]-LO)*kx+311; z = -(N[i]["lat"]-LA)*110574+372; return (round(x*D[0]+z*D[1], 2), round(-x*D[1]+z*D[0], 2))
pts = lambda w: [F(i) for i in w["nodes"] if i in N]; fl = lambda P: [v for p in P for v in p]
area = lambda P: abs(sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(P, P[1:]+P[:1])))/2
cen = lambda P: (sum(p[0] for p in P)/len(P), sum(p[1] for p in P)/len(P))
def inside(p, P):
    r = False; j = len(P)-1
    for i in range(len(P)):
        if (P[i][1] > p[1]) != (P[j][1] > p[1]) and p[0] < (P[j][0]-P[i][0])*(p[1]-P[i][1])/(P[j][1]-P[i][1])+P[i][0]: r = not r
        j = i
    return r
def dseg(p, L):
    b = 1e9
    for a, c in zip(L, L[1:]):
        dx, dz = c[0]-a[0], c[1]-a[1]; q = dx*dx+dz*dz or 1; t = max(0, min(1, ((p[0]-a[0])*dx+(p[1]-a[1])*dz)/q)); b = min(b, math.hypot(p[0]-a[0]-dx*t, p[1]-a[1]-dz*t))
    return b
def num(t, k):
    m = re.match(r"[\d.]+", t.get(k, "") or ""); return float(m[0]) if m else 0
def simp(P):
    P = P[:-1] if P[0] == P[-1] else P; Q = [p for i, p in enumerate(P) if abs((P[i-1][0]-p[0])*(P[(i+1) % len(P)][1]-p[1])-(P[i-1][1]-p[1])*(P[(i+1) % len(P)][0]-p[0])) > 3]; return Q if len(Q) > 2 else P
def rings(r):  # stitch a multipolygon's outer ways
    L = [pts(W[m["ref"]]) for m in r["members"] if m["type"] == "way" and m["role"] != "inner" and m["ref"] in W]; L = [l for l in L if len(l) > 1]; o = []
    while L:
        c = L.pop()
        while c[0] != c[-1]:
            for i, l in enumerate(L):
                if l[0] == c[-1]: c += l[1:]; L.pop(i); break
                if l[-1] == c[-1]: c += l[::-1][1:]; L.pop(i); break
            else: break
        if len(c) > 3: o.append(c)
    return o
things = [(w["id"], w.get("tags", {}), pts(w)) for w in W.values()]; things += [(r["id"], r.get("tags", {}), g) for r in R.values() if r.get("tags", {}).get("type") == "multipolygon" for g in rings(r)]
# ---- the line: Bukit Chagar -> border -> Woodlands North ----
line = pts(W[178591205])[::1]
line = [p for i, p in enumerate(line) if i == 0 or p != line[i-1]]; ext = pts(W[1455806850]); 
# ---- coast ----
X0, Z0, S = -2400, -1500, 4100; PX = 2048; k = PX/S; T = lambda p: ((p[0]-X0)*k, (p[1]-Z0)*k)
coast = [pts(w) for w in W.values() if w.get("tags", {}).get("natural") == "coastline"]; coast = [c for c in coast if not (c[0] == c[-1] and area(c) < 5000)]
im = Image.new("L", (PX, PX), 0); d = ImageDraw.Draw(im)
for c in coast: d.line([T(p) for p in c], fill=128, width=2)
for s in ((0, -100), (0, 700), (-105, 1946), (200, -900)): ImageDraw.floodfill(im, T(s), 255)
CWG = [(-420, 1262), (-330, 1287), (-120, 1345), (-120, 1392), (-190, 1378), (-420, 1330)]; d2 = ImageDraw.Draw(im); d2.polygon([T(p) for p in CWG], fill=0)
sea = im.point(lambda v: 255 if v == 255 else 0); sea = sea.filter(ImageFilter.MaxFilter(3)); land = sea.point(lambda v: 255-v)
isl = lambda p: 0 <= T(p)[0] < PX and 0 <= T(p)[1] < PX and land.getpixel(T(p)) > 0
wood = Image.new("L", (PX, PX), 0); dw = ImageDraw.Draw(wood); earth = Image.new("L", (PX, PX), 0); de = ImageDraw.Draw(earth); WOOD = []
for i, t, P in things:
    if len(P) < 4: continue
    if t.get("natural") in ("wood", "wetland", "scrub") or t.get("landuse") == "forest": dw.polygon([T(p) for p in P], fill=255); WOOD.append(P)
    if t.get("landuse") in ("construction", "brownfield"): de.polygon([T(p) for p in P], fill=255)
Image.merge("RGB", [land.filter(ImageFilter.GaussianBlur(.7)), wood.filter(ImageFilter.GaussianBlur(2)), earth.filter(ImageFilter.GaussianBlur(1.5))]).save(OUT+"/land.png", optimize=True)
coast += [[(-120, 1345), (-330, 1287)], [(-330, 1334), (-190, 1378)]]
# ---- roads and grass map ----
WD = {"motorway": 14, "trunk": 13, "primary": 12, "secondary": 10, "tertiary": 9, "residential": 7, "unclassified": 7, "service": 4.5, "construction": 6}; roads = []
g = Image.new("RGB", (8192, 8192), 0); dg = ImageDraw.Draw(g); q = 8192/S; Tg = lambda p: ((p[0]-X0)*q, (p[1]-Z0)*q)
for i, t, P in things:
    if len(P) > 3 and (t.get("leisure") in ("park", "pitch", "garden", "golf_course", "playground") or t.get("landuse") in ("grass", "forest", "recreation_ground", "greenfield", "religious") or t.get("natural") in ("wood", "scrub")): dg.polygon([Tg(p) for p in P], fill=(0, 0, 255))
    if len(P) > 3 and t.get("amenity") == "parking": dg.polygon([Tg(p) for p in P], fill=(200, 0, 0))
for w in W.values():
    t = w.get("tags", {}); h = re.sub("_link", "", t.get("highway", ""))
    if h not in WD or t.get("tunnel", "no") != "no" or t.get("area") == "yes": continue
    P = pts(w); n = num(t, "lanes"); wd = max(3.4*n+1, 4.5) if n else WD[h]*(.6 if "_link" in t["highway"] else 1)
    if len(P) > 1: roads.append([round(wd, 1), 1 if h in ("motorway", "trunk", "primary", "secondary", "tertiary") else 0, P, t.get("name", "")])
for wd, m, P, _ in roads: dg.line([Tg(p) for p in P], fill=(0, 255, 0), width=max(2, round((wd+3)*q)), joint="curve")
for wd, m, P, _ in roads: dg.line([Tg(p) for p in P], fill=(255, 0, 0), width=max(2, round(wd*q)), joint="curve")
g = g.resize((4096, 4096), Image.LANCZOS); q = 4096/S; g.save(OUT+"/roads.png", optimize=True)
big = [[wd, fl(P), nm] for wd, m, P, nm in roads if m and -2300 < cen(P)[0] < 1600 and -1400 < cen(P)[1] < 2500]
rail = [fl(pts(w)) for w in W.values() if w.get("tags", {}).get("railway") == "rail"]
# ---- buildings ----
parts, blds, out = [], [], []
for i, t, P in things:
    if len(P) < 4 or not ("building" in t or "building:part" in t) or t.get("building") == "no" or str(t.get("layer", "0")).startswith("-"): continue
    c = cen(P)
    if not (-2350 < c[0] < 1650 and -1450 < c[1] < 2550): continue
    if dseg(c, line) < 14 and area(P) < 6000: continue
    (parts if "building:part" in t else blds).append((i, P, t))
def push(P):  # keep big roofs clear of the viaduct
    o = []
    for p in P:
        q = min((dseg(p, [a, c]), a, c) for a, c in zip(line, line[1:]))
        if q[0] < 17:
            (d0, a, c) = q; dx, dz = c[0]-a[0], c[1]-a[1]; l = math.hypot(dx, dz); nx, nz = -dz/l, dx/l; s = (p[0]-a[0])*nx+(p[1]-a[1])*nz; g = cen(P); s = 1 if (g[0]-a[0])*nx+(g[1]-a[1])*nz > 0 else -1; k = (p[0]-a[0])*nx+(p[1]-a[1])*nz; p = (round(p[0]+nx*(s*17-k), 2), round(p[1]+nz*(s*17-k), 2))
        o.append(p)
    return o
H = lambda t: num(t, "height") or num(t, "building:levels")*3.3
for i, P, t in blds:
    a = area(P)
    if a < 35: continue
    h = H(t); c = cen(P); ins = [p for p in parts if inside(cen(p[1]), P)]
    if ins and sum(area(p[1]) for p in ins) > .55*a: continue
    if i and -1200 < c[0] < -850 and 1180 < c[1] < 1270 and a > 4000 and max(p[0] for p in P) > -900: P = [(min(p[0], -945), p[1]) for p in P]; print('old station shortened', round(a))  # its end hid the pier the film looks at
    if not h: h = 6+(i % 4) if a < 350 else 12+(i % 7) if a > 3000 else 9+(i % 14)
    if ins: h = min(h, min((H(p[2]) or 20) for p in ins))
    out.append([round(h, 1), fl(simp(push(P)))])
for i, P, t in parts:
    if area(P) > 60: out.append([round(H(t) or 15, 1), fl(simp(P))])
# ---- trees: woods, shore belts, gardens ----
bl = {}; 
for h, p in out:
    P = list(zip(p[::2], p[1::2])); xs, zs = zip(*P)
    for a in range(int(min(xs))//25, int(max(xs))//25+1):
        for b in range(int(min(zs))//25, int(max(zs))//25+1): bl.setdefault((a, b), []).append(P)
gp = g.load(); free = lambda p: isl(p) and gp[Tg(p)][0] < 100 and gp[Tg(p)][1] < 100 and not any(inside(p, P) for P in bl.get((int(p[0]//25), int(p[1]//25)), [])) and dseg(p, line) > 12
tr = []; add = lambda x, z, h: tr.append((x, z, h)) if 0 <= Tg((x, z))[0] < 4096 and 0 <= Tg((x, z))[1] < 4096 and free((x, z)) else None
for P in WOOD:
    xs, zs = zip(*P); n = int(min(1500, area(P)/95))
    for _ in range(n*2):
        x, z = random.uniform(min(xs), max(xs)), random.uniform(min(zs), max(zs))
        if inside((x, z), P): add(x, z, random.uniform(9, 17))
for c in coast:
    for a, b in zip(c, c[1:]):
        L = math.hypot(b[0]-a[0], b[1]-a[1]); nx, nz = (b[1]-a[1])/(L or 1), -(b[0]-a[0])/(L or 1)
        for _ in range(int(L/7)):
            u = random.random(); o = random.uniform(5, 24)
            for s in (1, -1):
                p = (a[0]+(b[0]-a[0])*u+nx*o*s, a[1]+(b[1]-a[1])*u+nz*o*s)
                add(p[0], p[1], random.uniform(6, 13))
ep = earth.load(); 
for _ in range(16000):
    x, z = random.uniform(-2300, 1600), random.uniform(-1400, 2500)
    if isl((x, z)) and ep[T((x, z))] < 100: add(x, z, random.uniform(6, 14))
CWA = [(-420, 1285), (-350, 1306), (-19, 1401), (283, 1487), (360, 1515)]; tr = [t for t in tr if dseg(t, CWA) > 48]; random.shuffle(tr)
cw = [w for w in roads if any(-500 < p[0] < 460 and 1150 < p[1] < 1600 for p in w[2]) and w[1]]
CW = [(-350, 1306), (-19, 1401), (283, 1487)]; pipe = [fl(pts(w)) for w in W.values() if w.get("tags", {}).get("man_made") == "pipeline" and len(pts(w)) > 1]; print("pipes", [(tuple(map(round, p[:2])), tuple(map(round, p[-2:]))) for p in pipe])
json.dump({"cw": fl(CW), "cwp": fl([(-527, 1229), (482, 1514)]), "line": fl(line), "coast": [fl(c) for c in coast], "big": big, "rail": rail, "near": out, "trees": [round(v, 1) for t in tr for v in t], "map": [X0, Z0, S]}, open(OUT+"/rts.json", "w"), separators=(",", ":"))
print(len(out), "buildings", len(tr), "trees", len(big), "roads", os.path.getsize(OUT+"/rts.json"), [os.path.getsize(OUT+"/"+f) for f in ("land.png", "roads.png")])
print("line", line); print([ (w[0], [tuple(map(round, p)) for p in w[2]], w[3]) for w in cw][:30])
Image.merge("RGB", [land, wood, earth]).resize((900, 900)).save("/tmp/claude-0/s/502174054098/scratchpad/rts/land_v.png"); g.resize((900, 900)).save("/tmp/claude-0/s/502174054098/scratchpad/rts/roads_v.png")

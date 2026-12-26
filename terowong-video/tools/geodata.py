#!/usr/bin/env python3
"""Town, road and river masks, tower footprints and two fine ground patches (intake river, Langat 2 plant). OpenStreetMap contributors (ODbL). usage: geodata.py <work folder>"""
import sys, json, re, math, os, numpy as np
import terrain as T
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ni
S, O = sys.argv[1], T.O; L = lambda n: json.load(open(f"{S}/{n}.json"))["elements"]; W = lambda e: [tuple(map(float, T.world(p["lat"], p["lon"]))) for p in e["geometry"]]
meta = json.load(open(f"{O}/meta.json"))
def mask(name, x0, z0, size, N, urban=(), roads=(), rivers=(), lakes=()):
    k = N/size; f = lambda P: [((x-x0)*k, (z-z0)*k) for x, z in P]; ch = [Image.new("L", (N, N), 0) for _ in range(3)]; g = [ImageDraw.Draw(c) for c in ch]
    for P in urban: q = f(P); len(q) > 2 and g[0].polygon(q, fill=255)
    for P, w in roads: g[1].line(f(P), fill=255, width=max(2, round(w*k)), joint="curve")
    for P, w in rivers: g[2].line(f(P), fill=255, width=max(2, round(w*k)), joint="curve")
    for P in lakes: q = f(P); len(q) > 2 and g[2].polygon(q, fill=255)
    ch[0] = ch[0].filter(ImageFilter.GaussianBlur(1.2)); ch[2] = ch[2].filter(ImageFilter.GaussianBlur(1.0)); Image.merge("RGB", ch).save(f"{O}/{name}.png", optimize=True); meta[name] = [x0, z0, size]; return np.asarray(ch[0])
o1 = L("o1_overpass.private.coffee"); riv = lambda n: [W(e) for e in o1 if e.get("geometry") and e["tags"].get("name") == n and e["tags"].get("waterway") == "river"]
o5 = L("o5"); lakes = [W(e) for e in o5 if e["tags"].get("natural") == "water"]
urb = [W(e) for e in L("o3") if e["tags"]["landuse"] != "construction"]; rd = [(W(e), {"motorway": 15, "trunk": 13}.get(e["tags"]["highway"], 10)) for e in L("o4")]
R = (33500, -13500, 27000); um = mask("town", *R, 4096, urb, rd, [(p, 16) for p in riv("Sungai Langat")], lakes)
sem = riv("Sungai Semantan"); mask("pump", -12080, -2400, 5040, 1024, (), (), [(p, 40) for p in sem])
# ---- fine patches ----
def seg(X, Z, P): 
    b = np.full(X.shape, 1e9)
    for (ax, az), (bx, bz) in zip(P[:-1], P[1:]):
        dx, dz = bx-ax, bz-az; t = np.clip(((X-ax)*dx+(Z-az)*dz)/(dx*dx+dz*dz+1e-9), 0, 1); b = np.minimum(b, np.hypot(X-ax-t*dx, Z-az-t*dz))
    return b
def patch(name, x0, x1, z0, z1, st, fn):
    nx, nz = int((x1-x0)/st)+1, int((z1-z0)/st)+1; X, Z = np.meshgrid(x0+np.arange(nx)*st, z0+np.arange(nz)*st); g = T.sample("d13", X, Z, 3); e = np.minimum(np.minimum(X-x0, x1-X), np.minimum(Z-z0, z1-Z)); g = fn(X, Z, g, np.clip(e/150, 0, 1)); np.clip(np.round(g*10), -32000, 32000).astype("<i2").tofile(f"{O}/{name}.bin"); meta["meta"][name] = dict(nx=nx, nz=nz, x0=x0, z0=z0, step=st); print(name, g.shape, g.min(), g.max())
near = [p for p in sem if min(math.hypot(x+10060, z+202) for x, z in p) < 3000]
def fp(X, Z, g, e):
    d = np.min([seg(X, Z, [q for q in p if abs(q[0]+9500) < 5000]) for p in near], 0); lv = float(np.percentile(g[d < 25], 30)); meta["pumpY"] = lv; b = np.clip((d-20)/90, 0, 1); b = b*b*(3-2*b); r = (lv-4)*(1-b)+np.maximum(g, lv+1.5)*b; r = np.where(d < 20, lv-4+d*.05, r); return g*(1-e)+r*e
patch("pumpG", -12080, -7040, -2400, 2400, 12, fp)
c = T.world(3.0785, 101.794); th = math.atan2(55, 199); PL = 40.0
ww = [W(e) for e in o5 if e["tags"].get("man_made") == "water_works"][0]
def fl(X, Z, g, e):
    im = Image.new("L", (X.shape[1], X.shape[0]), 0); ImageDraw.Draw(im).polygon([((x-X[0, 0])/10, (z-Z[0, 0])/10) for x, z in ww], fill=255); m = ni.gaussian_filter(np.asarray(im)/255., 2.0); m = np.clip(m*1.6-.2, 0, 1); y = float(np.median(g[np.asarray(im) > 0])); meta["l2Y"] = y; r = g*(1-m)+y*m
    d = np.min([seg(X, Z, p) for p in riv("Sungai Langat")], 0); b = np.clip((d-9)/40, 0, 1); r = np.where(d < 49, np.minimum(r, (y-7)*(1-b)+r*b), r); return g*(1-e)+r*e
patch("l2G", 43720, 46720, -8400, -5400, 10, fl); print("pumpY", meta["pumpY"], "l2Y", meta["l2Y"])
# ---- buildings ----
def H(t):
    for k, s in (("height", 1), ("building:levels", 3.6)):
        m = re.match(r"[\d.]+", t.get(k, "") or "")
        if m: return float(m[0])*s
    return 0
def simp(P): # drop the closing point and near-straight points
    P = P[:-1] if P[0] == P[-1] else P; Q = [p for i, p in enumerate(P) if abs((P[i-1][0]-p[0])*(P[(i+1) % len(P)][1]-p[1])-(P[i-1][1]-p[1])*(P[(i+1) % len(P)][0]-p[0])) > 1.2]; return Q if len(Q) > 2 else P
KL = T.world(3.1578, 101.7117); seen, B = set(), []; LATE = ("Merdeka", "Exchange 106", "Four Seasons", "Ilham", "Permata", "Menara 3", "Trion", "Conrad", "TRX", "Affin", "Face Platinum", "Vortex", "Equatorial", "Pavilion Suites", "TSLAW", "Skyline Embassy", "Q Sentral")
for e in L("o2")+[e for e in L("o6") if e["geometry"][0]["lat"] < 3.3]:
    if e["id"] in seen or len(e.get("geometry", [])) < 4: continue
    seen.add(e["id"]); t = e["tags"]; n = t.get("name", ""); h = H(t)
    if "Berkembar" in n or "Twin Tower" in n or "Menara Kuala Lumpur" in n or "building:part" in t: continue
    if h == 0: h = 14
    P = simp(W(e)); B.append([round(h, 1), 1 if (any(k in n for k in LATE) or (h > 228 and "TM" not in n and "AmBank" not in n)) else 0, [round(v, 1) for p in P for v in p]])
rng = np.random.default_rng(5); k = 4096/R[2]; tall = np.array([[np.mean(b[2][::2]), np.mean(b[2][1::2])] for b in B]); n = 0
for _ in range(90000):
    a, r = rng.uniform(0, 6.283), 11500*rng.uniform()**.75; x, z = KL[0]+math.cos(a)*r, KL[1]+math.sin(a)*r; i, j = int((x-R[0])*k), int((z-R[1])*k)
    if not (0 <= i < 4096 and 0 <= j < 4096) or um[j, i] < 200 or np.min(np.hypot(tall[:, 0]-x, tall[:, 1]-z)) < 45: continue
    q = rng.uniform(); dense = math.exp(-r/3600); h = 11+rng.uniform()*10 if q > .25+.5*dense else 24+rng.uniform()**2*90*(.35+.65*dense); w, d = rng.uniform(16, 44), rng.uniform(14, 30); an = .34+(math.pi/2)*(rng.uniform() < .5); ca, sa = math.cos(an), math.sin(an); B.append([round(h, 1), 1 if rng.uniform() < .22 else 0, [round(v, 1) for u, s in ((-w, -d), (w, -d), (w, d), (-w, d)) for v in (x+(u*ca-s*sa)/2, z+(u*sa+s*ca)/2)]]); n += 1
    if n >= 9000: break
plant = []
for e in o5:
    t = e["tags"]; P = W(e); kind = "b" if "building" in t else "w" if t.get("natural") == "water" else "r" if "highway" in t else None
    if kind and min(math.hypot(x-c[0], z-c[1]) for x, z in P) < 640: plant.append([kind, t.get("highway", ""), [round(v, 1) for p in P for v in p]])
json.dump({"kl": B, "KL": [round(float(v), 1) for v in KL], "plant": plant, "c": [round(float(v), 1) for v in c], "th": th}, open(f"{O}/city.json", "w"), separators=(",", ":")); json.dump(meta, open(f"{O}/meta.json", "w")); print(len(B), "buildings", n, "filler")

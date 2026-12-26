#!/usr/bin/env python3
"""KLCC neighbourhood from OpenStreetMap (ODbL). usage: geodata.py <folder with m*.json> <kl city.json> <out.json>
Output is in metres, origin midway between the two towers, x along the bridge axis (tower 1 -> tower 2), z towards the park."""
import sys, json, glob, math, re
D, CITY, OUT = sys.argv[1:4]; N, W, R = {}, {}, {}
for f in sorted(glob.glob(D + "/m*.json")):
    for e in json.load(open(f))["elements"]: {"node": N, "way": W, "relation": R}[e["type"]][e["id"]] = e
LA0, LO0 = 3.1578, 101.7117; ky = 110574.0; kx = 111320 * math.cos(math.radians(LA0))
def xy(i): n = N.get(i); return None if n is None else ((n["lon"] - LO0) * kx, -(n["lat"] - LA0) * ky)
def pts(w): return [p for p in map(xy, w.get("nodes", [])) if p]
def cen(P): return (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P))
def area(P): return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))) / 2
def height(t):
    for k, s in (("height", 1), ("building:levels", 3.8)):
        m = re.match(r"[\d.]+", t.get(k, "") or "")
        if m: return float(m[0]) * s
    return 0
if __name__ == "__main__":
    mode = sys.argv[4] if len(sys.argv) > 4 else ""
    if mode == "list":
        for w in list(W.values()) + list(R.values()):
            t = w.get("tags", {}); n = t.get("name", "")
            if re.search(r"petronas|menara [123]$|maxis|suria|berkembar|twin|skybridge|four seasons|symphony|simfoni|klcc park|taman klcc|mandarin|convention|masjid as", n, re.I) and ("building" in t or "building:part" in t or "leisure" in t or "natural" in t):
                P = pts(w) if w["type"] == "way" else []; c = cen(P) if P else None
                print(w["type"], w["id"], n, {k: v for k, v in t.items() if k in ("building", "building:part", "height", "building:levels", "leisure", "natural")}, c and [round(v) for v in c], P and round(area(P)))
        sys.exit()
    A, B = (-30.45, 21.5), (50.88, -47.9); M = ((A[0]+B[0])/2, (A[1]+B[1])/2); L = math.hypot(B[0]-A[0], B[1]-A[1]); ux, uz = (B[0]-A[0])/L, (B[1]-A[1])/L
    T = lambda p: (round((p[0]-M[0])*ux+(p[1]-M[1])*uz, 1), round(-(p[0]-M[0])*uz+(p[1]-M[1])*ux, 1)); fl = lambda P: [v for p in P for v in T(p)]
    LATE = re.compile("Merdeka|Exchange 106|Four Seasons|Ilham|Permata|Menara 3|Trion|Conrad|TRX|Affin|Face Platinum|Vortex|Equatorial|Pavilion|TSLAW|Skyline Embassy|Q Sentral|Konvensy|Convention|Mandarin|Traders|ONE KL|Etiqa|Binjai|Troika|Banyan|Star Residence|Sky Suites|Angkasa|Marc|So/|Jewel|Wisma Central", re.I)
    def inside(p, P):
        r = False; j = len(P)-1
        for i in range(len(P)):
            if (P[i][1] > p[1]) != (P[j][1] > p[1]) and p[0] < (P[j][0]-P[i][0])*(p[1]-P[i][1])/(P[j][1]-P[i][1])+P[i][0]: r = not r
            j = i
        return r
    def simp(P):
        P = P[:-1] if P[0] == P[-1] else P; Q = [p for i, p in enumerate(P) if abs((P[i-1][0]-p[0])*(P[(i+1) % len(P)][1]-p[1])-(P[i-1][1]-p[1])*(P[(i+1) % len(P)][0]-p[0])) > .6]; return Q if len(Q) > 2 else P
    parts, blds, out = [], [], {"L": round(L, 2)}
    for w in W.values():
        t = w.get("tags", {}); P = pts(w)
        if len(P) < 4 or not ("building" in t or "building:part" in t) or t.get("building") == "no": continue
        c = cen(P)
        if w["id"] in (23034336, 279944536) or (abs(c[0]-10) < 95 and -90 < c[1] < 60 and "building:part" in t and "Maxis" not in t.get("name", "")): continue
        (parts if "building:part" in t else blds).append((w, P, t))
    bl = []
    for w, P, t in blds:
        ins = [q for q in parts if inside(cen(q[1]), P)]; h = height(t)
        if sum(area(q[1]) for q in ins) > .55*area(P): continue
        a = area(P)
        if a < 30: continue
        if h == 0: h = 9 if a < 300 else 14 if a > 3000 else 22+(w["id"] % 17)
        if ins: h = min(h, min((height(q[2]) or 20) for q in ins))
        yr = re.match(r"\d{4}", t.get("start_date", "") or ""); bl.append([round(h, 1), 1 if LATE.search(t.get("name", "")) or (yr and int(yr[0]) > 1996) else 0, fl(simp(P)), t.get("name", "")[:24]])
    for w, P, t in parts:
        if area(P) < 40: continue
        h = height(t) or 15; own = [q for q in blds if inside(cen(P), q[1])]; n = own[0][2].get("name", "") if own else ""; bl.append([round(h, 1), 1 if LATE.search(n+t.get("name", "")) else 0, fl(simp(P)), (t.get("name") or n)[:24]])
    c0 = json.load(open(CITY)); K = c0["KL"]; far = []
    for h, late, p in c0["kl"]:
        P = [(p[i]-K[0], p[i+1]-K[1]) for i in range(0, len(p), 2)]; c = cen(P)
        if -870 < c[0] < 940 and -800 < c[1] < 870: continue
        if math.hypot(*c) < 9000: far.append([h, late, fl(P)])
    WD = {"motorway": 14, "trunk": 13, "primary": 13, "secondary": 11, "tertiary": 9, "residential": 7.5, "unclassified": 7.5, "service": 5, "footway": 3, "path": 2.4, "pedestrian": 6, "steps": 3, "cycleway": 3}
    rd = [[WD.get(re.sub("_link", "", t["highway"]), 0), 0 if t["highway"] in ("footway", "path", "pedestrian", "steps", "cycleway") else 1, fl(pts(w))] for w in W.values() for t in [w.get("tags", {})] if "highway" in t and len(pts(w)) > 1 and t.get("tunnel", "no") == "no" and t.get("layer", "0")[0] != "-" and WD.get(re.sub("_link", "", t["highway"]), 0)]
    rings = []
    for r in R.values():
        if r["tags"].get("natural") != "water": continue
        seg = [[n for n in W[m["ref"]]["nodes"] if n in N] for m in r["members"] if m["type"] == "way" and m["ref"] in W and m.get("role") != "inner"]; inn = [[n for n in W[m["ref"]]["nodes"] if n in N] for m in r["members"] if m["type"] == "way" and m["ref"] in W and m.get("role") == "inner"]
        while seg:
            q = seg.pop(0)
            while q[0] != q[-1]:
                k = next((i for i, s in enumerate(seg) if s[0] == q[-1] or s[-1] == q[-1]), None)
                if k is None: break
                s = seg.pop(k); q += s[1:] if s[0] == q[-1] else s[::-1][1:]
            rings.append([1, fl([xy(n) for n in q])])
        rings += [[0, fl([xy(n) for n in q])] for q in inn]
    for w in W.values():
        if w.get("tags", {}).get("natural") == "water" and len(pts(w)) > 3: rings.append([1, fl(pts(w))])
    out.update(near=bl, far=far, roads=rd, water=rings, park=fl(pts(W[10590000])), suria=fl(simp(pts(W[23034336]))), trees=fl([xy(n["id"]) for n in N.values() if n.get("tags", {}).get("natural") == "tree"]))
    json.dump(out, open(OUT, "w"), separators=(",", ":")); print({k: len(v) if hasattr(v, "__len__") else v for k, v in out.items()}, [(r[0], len(r[1])//2) for r in rings]); print([b[3]+" %.0f"%b[0] for b in bl if b[0] > 90][:60])

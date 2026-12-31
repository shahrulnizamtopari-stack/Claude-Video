#!/usr/bin/env python3
"""Relief map from Malaya to Burma for the map shots -> assets/geo/map/. Unit = 1 km, x east, z south, centre 7.5 N 101 E.
Heights: public elevation tiles. East coast line and the surviving / abandoned Siam-Burma line: OpenStreetMap (ODbL); the last part inside Burma is simplified."""
import sys, os, json, math, heapq, numpy as np
from scipy import ndimage as ni
from PIL import Image
S = sys.argv[1]; O = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "geo", "map"); os.makedirs(O, exist_ok=True)
LA, LO = 7.5, 101.; KZ = 110.574; KX = math.cos(math.radians(LA)) * 111.32; W = lambda la, lo: ((lo - LO) * KX, -(la - LA) * KZ)
d = np.load(f"{S}/dem/map8.npz"); H = d["h"]; n = 2 ** int(d["z"]); H = np.where(H < -400, -400, H)
def samp(X, Z, A): la = np.radians(LA - Z / KZ); lo = LO + X / KX; return ni.map_coordinates(A, [((1 - np.arcsinh(np.tan(la)) / math.pi) / 2 * n - int(d["y0"])) * 256 - .5, ((lo + 180) / 360 * n - int(d["x0"])) * 256 - .5], order=1, mode="nearest")
x0, x1, z0, z1 = -500., 420., -1040., 730.; px = .6; w, h = int((x1 - x0) / px), int((z1 - z0) / px); X, Z = np.meshgrid(x0 + (np.arange(w) + .5) * px, z0 + (np.arange(h) + .5) * px)
g = samp(X, Z, H); land = ni.gaussian_filter((samp(X, Z, (H > .5).astype(float)) > .5).astype(float), .5); lb, k = ni.label(land > .5); sz = ni.sum(land > .5, lb, range(k + 1)); land = land * ((sz > 25)[lb]); lk, k = ni.label(land < .5); sz = ni.sum(land < .5, lk, range(k + 1)); hole = (sz < 6000)[lk] & (land < .5); land = np.maximum(land, ni.gaussian_filter(hole.astype(float), .4) * 1.0); land = np.clip(land, 0, 1)
e = np.where(land > .5, np.maximum(g, 0) + 6, 0); e = ni.gaussian_filter(e, .55); EX = .0075  # km of height drawn per metre: relief drawn 7.5 times too high
gy, gx = np.gradient(e * EX, px); sea = np.clip(ni.distance_transform_edt(land < .5) * px / 60, 0, 1); cd = np.clip(ni.distance_transform_edt(land > .5) * px / 40, 0, 1)
u8 = lambda a: np.clip(np.round(a), 0, 255).astype("u1"); Image.fromarray(np.stack([u8(128 + gx * 60), u8(128 + gy * 60), u8(np.sqrt(np.clip(e / 2400, 0, 1)) * 255)], -1)).save(f"{O}/rel.png"); Image.fromarray(np.stack([u8(land * 255), u8(np.sqrt(sea) * 255), u8(np.sqrt(cd) * 255)], -1)).save(f"{O}/sea.png")
st = 2.4; nx, nz = int((x1 - x0) / st) + 1, int((z1 - z0) / st) + 1; XX, ZZ = np.meshgrid(x0 + np.arange(nx) * st, z0 + np.arange(nz) * st); hh = ni.map_coordinates(ni.gaussian_filter(e, 1.3) * EX, [(ZZ - z0) / px - .5, (XX - x0) / px - .5], order=1, mode="nearest"); (np.round(hh * 1000)).astype("<i2").tofile(f"{O}/h.bin")
def route(E, a, b, ok):
    N = {}; key = lambda v: (round(v["lat"], 5), round(v["lon"], 5))
    for e_ in E:
        if not ok(e_): continue
        G = e_["geometry"]
        for p, q in zip(G[:-1], G[1:]):
            p, q = key(p), key(q); L = math.dist(W(*p), W(*q)); N.setdefault(p, []).append((q, L)); N.setdefault(q, []).append((p, L))
    P = list(N); A = np.array([W(*p) for p in P]); from scipy.spatial import cKDTree
    T = cKDTree(A)
    for i, j in T.query_pairs(6.0 if "tbr" in str(ok.__doc__) else .25): L = math.dist(A[i], A[j]); N[P[i]].append((P[j], L * 4 + .02)); N[P[j]].append((P[i], L * 4 + .02))
    s = P[T.query(W(*a))[1]]; t = P[T.query(W(*b))[1]]; D = {s: 0}; pr = {}; Q = [(0, s)]
    while Q:
        c, p = heapq.heappop(Q)
        if p == t: break
        if c > D[p]: continue
        for q, L in N[p]:
            if c + L < D.get(q, 1e9): D[q] = c + L; pr[q] = p; heapq.heappush(Q, (c + L, q))
    o = [t]
    while o[-1] != s: o.append(pr[o[-1]])
    return np.array([W(*p) for p in o[::-1]])
def even(p, k=1.2, sm=1.0): s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); q = np.arange(0, s[-1], .3); p = np.stack([np.interp(q, s, p[:, i]) for i in (0, 1)], 1); p = np.stack([ni.gaussian_filter1d(p[:, i], sm / .3, mode="nearest") for i in (0, 1)], 1); return p[::int(k / .3)], s[-1]
def e1(e_): return "Timur" in e_["tags"].get("name", "") and e_["tags"].get("railway") == "rail"
def e2(e_):
    "tbr"
    return e_.get("tags", {}).get("railway") in ("rail", "abandoned", "disused") and "geometry" in e_
J = lambda f: json.load(open(f"{S}/osm/{f}.json"))["elements"]; EC, L = even(route(J("rail"), (2.5815, 102.6117), (6.1986, 102.1692), e1), 1.2, .8); print("east coast line", round(L, 1), "km (official 527.7)")
at = lambda la, lo: int(np.argmin(np.hypot(*(EC - np.array(W(la, lo))).T))); ST = dict(gemas=at(2.5815, 102.6117), bahau=at(2.8103, 102.4050), mentakab=at(3.4847, 102.3496), musang=at(4.8841, 101.9694), krai=at(5.5310, 102.2020), tumpat=at(6.1986, 102.1692)); q = len(EC) - 1; print({k: (v, "km from Tumpat", round((q - v) / q * 527.7, 1)) for k, v in ST.items()})
B = route(J("tbr"), (13.818, 99.882), (15.303, 98.386), e2); tail = [(15.303, 98.386), (15.375, 98.300), (15.45, 98.215), (15.56, 98.13), (15.66, 98.03), (15.78, 97.92), (15.89, 97.80), (15.964, 97.726)]; BU, L = even(np.concatenate([B, [W(*p) for p in tail[1:]]]), 1.2, 1.6); print("Siam-Burma line drawn", round(L, 1), "km (official 415)")
KR, L = even(np.array([W(*p) for p in [(10.499, 99.178), (10.45, 99.08), (10.40, 98.98), (10.405, 98.88), (10.33, 98.80), (10.20, 98.74), (10.14, 98.72)]]), 1.2, 4); print("Kra line drawn", round(L, 1), "km")
r = lambda p: [[round(float(a), 2), round(float(b), 2)] for a, b in p]; json.dump(dict(x0=x0, x1=x1, z0=z0, z1=z1, step=st, nx=nx, nz=nz, ec=r(EC), st=ST, bu=r(BU), kr=r(KR)), open(f"{O}/map.json", "w"), separators=(",", ":")); print(w, h, nx, nz)

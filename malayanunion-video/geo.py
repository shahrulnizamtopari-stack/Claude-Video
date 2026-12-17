"""geo.py - projection, shapes and region masks (cached in cache/)."""
import json, os
import numpy as np, cv2
from pyproj import Transformer
from shapely.geometry import shape, box, Polygon, MultiPolygon
from shapely.ops import unary_union, transform as shp_transform

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
CACHE = os.path.join(HERE, "cache")
os.makedirs(CACHE, exist_ok=True)

LON0, LAT0 = 102.0, 3.8
RES = 0.3  # km per texture pixel
LONLAT_BOX = (93.0, -6.0, 111.0, 13.5)

_fwd = Transformer.from_crs("EPSG:4326",
    f"+proj=laea +lat_0={LAT0} +lon_0={LON0} +units=km", always_xy=True)

def ll2km(lon, lat):
    return _fwd.transform(lon, lat)

def _proj_geom(g):
    return shp_transform(lambda x, y, z=None: _fwd.transform(x, y), g)

# plane extent (km)
_xs, _ys = [], []
for lon in np.linspace(LONLAT_BOX[0], LONLAT_BOX[2], 30):
    for lat in (LONLAT_BOX[1], LONLAT_BOX[3]):
        x, y = ll2km(lon, lat); _xs.append(x); _ys.append(y)
for lat in np.linspace(LONLAT_BOX[1], LONLAT_BOX[3], 30):
    for lon in (LONLAT_BOX[0], LONLAT_BOX[2]):
        x, y = ll2km(lon, lat); _xs.append(x); _ys.append(y)
X0, X1 = min(_xs), max(_xs)
Y0, Y1 = min(_ys), max(_ys)
W = int((X1 - X0) / RES)
H = int((Y1 - Y0) / RES)

def km2px(x, y):
    return (np.asarray(x) - X0) / RES, (Y1 - np.asarray(y)) / RES

def ll2px(lon, lat):
    return km2px(*ll2km(lon, lat))

def _load(name, keyf=None):
    with open(os.path.join(DATA, name)) as f:
        fc = json.load(f)
    clip = box(*LONLAT_BOX)
    out = []
    for ft in fc["features"]:
        p = ft["properties"]
        if keyf and not keyf(p):
            continue
        g = shape(ft["geometry"])
        if not g.intersects(clip):
            continue
        out.append((p, g.intersection(clip)))
    return out

def _raster(geom, val=255):
    m = np.zeros((H, W), np.uint8)
    if geom is None or geom.is_empty:
        return m
    g = _proj_geom(geom)
    polys = [g] if isinstance(g, Polygon) else list(getattr(g, "geoms", []))
    for p in polys:
        if not isinstance(p, Polygon) or p.is_empty:
            continue
        ext = np.array(p.exterior.coords)
        px = np.stack(km2px(ext[:, 0], ext[:, 1]), 1)
        cv2.fillPoly(m, [np.round(px * 16).astype(np.int32)], val, cv2.LINE_AA, shift=4)
        for r in p.interiors:
            a = np.array(r.coords)
            px = np.stack(km2px(a[:, 0], a[:, 1]), 1)
            cv2.fillPoly(m, [np.round(px * 16).astype(np.int32)], 0, cv2.LINE_AA, shift=4)
    return m

def build():
    path = os.path.join(CACHE, "masks.npz")
    if os.path.exists(path):
        return dict(np.load(path))
    land = unary_union([g for _, g in _load("ne_10m_land.geojson")])
    lakes = unary_union([g for _, g in _load("ne_10m_lakes.geojson")])
    countries = {p["ADM0_A3"]: g for p, g in _load("ne_10m_admin_0_countries.geojson")}
    states = {p["name"]: g for p, g in _load("ne_10m_admin_1_states_provinces.geojson",
                                              lambda p: p.get("admin") == "Malaysia")}
    st = dict(states)
    st["Selangor"] = unary_union([st["Selangor"], st["Kuala Lumpur"], st["Putrajaya"]])
    KEY = {"perlis": "Perlis", "kedah": "Kedah", "penang": "Pulau Pinang", "perak": "Perak", "selangor": "Selangor",
           "nsembilan": "Negeri Sembilan", "melaka": "Melaka", "johor": "Johor", "pahang": "Pahang",
           "terengganu": "Terengganu", "kelantan": "Kelantan"}
    m = {}
    m["land"] = _raster(land)
    m["lakes"] = _raster(lakes)
    for k, nm in KEY.items():
        m[k] = _raster(st[nm])
    union = unary_union([st[nm] for nm in KEY.values()])
    m["malaya"] = _raster(union)
    m["singapura"] = _raster(countries["SGP"])
    m["thailand"] = _raster(countries["THA"])
    m["indonesia"] = _raster(countries["IDN"])
    # state borders inside the peninsula (thin lines, drawn as vectors)
    from shapely.geometry import LineString, MultiLineString
    seen = []
    for k, nm in KEY.items():
        others = unary_union([st[o] for kk, o in KEY.items() if kk != k]).buffer(0.01)
        ln = st[nm].boundary.intersection(others)
        for cs in _line_coords(ln) + [c for g in getattr(ln, "geoms", []) for c in _line_coords(g)]:
            if len(cs) < 2: continue
            x, y = ll2km(np.array(cs)[:, 0], np.array(cs)[:, 1])
            VEC.setdefault("state", []).append((np.stack([x, y], 1), 0))
    m["rivers_other"] = np.zeros((H, W), np.uint8)
    for p, gm in _load("ne_10m_rivers_lake_centerlines.geojson"):
        for cs in _line_coords(gm):
            _river(m["rivers_other"], cs, w_km=1.4)
    # ---- international borders, dashed
    m["borders"] = np.zeros((H, W), np.uint8)
    for p, gm in _load("ne_10m_admin_0_boundary_lines_land.geojson"):
        for cs in _line_coords(gm): _dashed(m["borders"], cs)
    np.savez_compressed(path, **m)
    import pickle; pickle.dump(VEC, open(os.path.join(CACHE, "vec.pkl"), "wb"))
    return m

def _line_coords(g):
    if g.geom_type == "LineString": return [list(g.coords)]
    if g.geom_type == "MultiLineString": return [list(x.coords) for x in g.geoms]
    return []

def _smooth(cs, n=8, wiggle=0.0, seed=0):
    P = np.array(cs, float)
    if len(P) < 2: return P
    out = []
    for i in range(len(P) - 1):
        p0 = P[max(0, i - 1)]; p1 = P[i]; p2 = P[i + 1]; p3 = P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-1]); out = np.array(out)
    if wiggle > 0 and len(out) > 3:
        r = np.random.default_rng(seed)
        d = np.gradient(out, axis=0); nrm = np.stack([-d[:, 1], d[:, 0]], 1); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9
        s = np.cumsum(np.linalg.norm(np.diff(out, axis=0, prepend=out[:1]), axis=1))
        off = wiggle * (np.sin(s * 60 + r.random() * 6) + 0.4 * np.sin(s * 150 + r.random() * 6))
        out = out + nrm * off[:, None]
    return out

VEC = {}
def _river(mask, cs, w_km=1.0, key=None):
    P = _smooth(cs, n=14, wiggle=0.004, seed=len(cs))
    x0, y0 = ll2km(P[:, 0], P[:, 1]); VEC.setdefault(key or "rivers_other", []).append((np.stack([x0, y0], 1), w_km))
    x, y = ll2km(P[:, 0], P[:, 1]); px = np.stack(km2px(x, y), 1)
    n = len(px)
    for i in range(n - 1):                                 # taper from mouth to source
        w = max(1, int(round(w_km / RES * (1 - 0.6 * i / n) * 16)))
        cv2.line(mask, tuple(np.round(px[i] * 16).astype(int)), tuple(np.round(px[i + 1] * 16).astype(int)), 255, max(1, w // 16 + 1), cv2.LINE_AA, shift=4)

def _dashed(mask, cs, dash_km=7.0, gap_km=5.0):
    P = np.array(cs, float)
    x, y = ll2km(P[:, 0], P[:, 1]); K = np.stack([x, y], 1)
    seg = np.linalg.norm(np.diff(K, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(seg)])
    if s[-1] <= 0: return
    ts = np.arange(0, s[-1], 0.5)
    pts = np.stack([np.interp(ts, s, K[:, 0]), np.interp(ts, s, K[:, 1])], 1)
    on = (ts % (dash_km + gap_km)) < dash_km
    # store dash runs in km for vector drawing
    run = []
    for i in range(len(pts)):
        if on[i]: run.append(pts[i])
        elif run:
            if len(run) > 1: VEC.setdefault("borders", []).append((np.array(run), 0))
            run = []
    if len(run) > 1: VEC.setdefault("borders", []).append((np.array(run), 0))
    px = np.stack(km2px(pts[:, 0], pts[:, 1]), 1)
    for i in range(len(px) - 1):
        if on[i]:
            cv2.line(mask, tuple(np.round(px[i] * 16).astype(int)), tuple(np.round(px[i + 1] * 16).astype(int)), 255, 2, cv2.LINE_AA, shift=4)

if __name__ == "__main__":
    import time; t = time.time()
    m = build()
    print("texture", W, H, "px", round(time.time() - t, 1), "s")
    for k, v in m.items():
        print(k, int((v > 127).sum()))

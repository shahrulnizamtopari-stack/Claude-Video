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

LON0, LAT0 = 112.5, 8.0
RES = 0.45  # km per texture pixel
LONLAT_BOX = (98.5, -8.5, 126.5, 21.0)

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
    brunei = countries["BRN"]
    sarawak = states["Sarawak"]
    sabah = states["Sabah"]
    labuan = states.get("Labuan")
    malaysia = countries["MYS"]

    # Limbang (approximate district outline, cut from Sarawak)
    limbang = sarawak.intersection(Polygon([(114.80, 4.98), (115.06, 4.98), (115.12, 4.70),
        (115.16, 4.50), (115.26, 4.30), (115.36, 3.98), (115.00, 3.80), (114.70, 3.90), (114.60, 4.30)]))
    northeast = sarawak.intersection(box(115.06, 4.15, 116.2, 5.2)).difference(limbang)
    trusan = northeast.intersection(box(115.06, 4.15, 115.45, 5.2))
    lawas = northeast.difference(trusan)
    rest = sarawak.difference(limbang).difference(northeast)
    s1841 = rest.intersection(box(108, -1, 110.85, 3))
    s1853 = rest.intersection(box(110.85, -1, 111.75, 4)).union(s1841)
    s1861 = rest.intersection(box(111.75, -1, 113.25, 5))
    s1882 = rest.difference(s1853).difference(s1861)

    # Bruneian empire at its height (approximate): coast of northern Borneo + Sulu, Palawan, Manila area
    borneo_n = land.intersection(Polygon([(109.4, 1.3), (111.0, 0.9), (114.0, 1.5), (117.5, 3.6),
        (119.5, 4.3), (119.5, 7.6), (116.5, 7.6), (113.5, 5.5), (109.4, 2.5)]))
    phil = land.intersection(unary_union([
        box(116.8, 7.9, 120.4, 12.4),     # Palawan
        box(119.4, 4.4, 122.4, 6.9),      # Sulu archipelago
        box(120.3, 13.6, 121.6, 15.3),    # Manila / southwest Luzon
    ]))

    m = {}
    m["land"] = _raster(land)
    m["lakes"] = _raster(lakes)
    m["brunei"] = _raster(brunei)
    m["s1841"] = _raster(s1841); m["s1853"] = _raster(s1853.difference(s1841))
    m["s1861"] = _raster(s1861); m["s1882"] = _raster(s1882)
    m["trusan"] = _raster(trusan); m["limbang"] = _raster(limbang); m["lawas"] = _raster(lawas)
    m["sabah"] = _raster(sabah); m["labuan"] = _raster(labuan)
    m["malaysia"] = _raster(malaysia)
    m["peninsula"] = _raster(malaysia.intersection(box(98, 0, 105, 8)))
    m["emp_borneo"] = _raster(borneo_n)
    m["emp_phil"] = _raster(phil)
    # ---- rivers (Natural Earth has Baram; the rest drawn from lon/lat along their real courses)
    RIV = {
        "riv_west":   [[(110.45, 1.70), (110.38, 1.60), (110.33, 1.55), (110.22, 1.47), (110.05, 1.38), (109.9, 1.25)],
                       [(110.98, 1.58), (111.12, 1.42), (111.3, 1.30), (111.55, 1.17), (111.8, 1.10), (112.05, 1.05)],
                       [(111.33, 1.66), (111.45, 1.55), (111.58, 1.45), (111.8, 1.36)]],
        "riv_rajang": [[(111.22, 2.28), (111.45, 2.18), (111.65, 2.22), (111.83, 2.30), (112.0, 2.12), (112.25, 2.0), (112.55, 2.02),
                        (112.85, 1.98), (113.05, 2.02), (113.3, 2.15), (113.55, 2.25), (113.8, 2.4), (114.05, 2.55), (114.3, 2.6)]],
        "riv_limbang": [[(115.0, 4.88), (115.01, 4.75), (115.04, 4.6), (115.07, 4.45), (115.13, 4.28), (115.2, 4.12), (115.27, 3.97)],
                        [(115.26, 4.87), (115.28, 4.72), (115.33, 4.58), (115.4, 4.42), (115.47, 4.3)],
                        [(115.4, 4.86), (115.45, 4.74), (115.52, 4.62), (115.6, 4.5)]],
        "riv_brunei": [[(114.2, 4.59), (114.27, 4.47), (114.35, 4.33), (114.45, 4.2)], [(114.65, 4.81), (114.68, 4.68), (114.72, 4.55), (114.76, 4.4)],
                       [(115.0, 4.98), (114.96, 4.9), (114.9, 4.83), (114.85, 4.76)]],
        "riv_sabah":  [[(115.55, 5.12), (115.7, 5.08), (115.85, 5.0), (115.98, 4.85), (116.05, 4.7)],
                       [(118.6, 5.68), (118.35, 5.55), (118.1, 5.5), (117.8, 5.45), (117.5, 5.38), (117.2, 5.32), (116.9, 5.2)]],
    }
    import shapely
    base = [_line_coords(gm) for p, gm in _load("ne_10m_rivers_lake_centerlines.geojson")
            if p.get("name") in ("Baram", "Kapuas", "Barito", "Mahakam", "Kayan", "Igan")]
    m["riv_baram"] = np.zeros((H, W), np.uint8)
    for p, gm in _load("ne_10m_rivers_lake_centerlines.geojson"):
        nm = p.get("name")
        for cs in _line_coords(gm):
            _river(m["riv_baram"] if nm == "Baram" else m.setdefault("rivers_other", np.zeros((H, W), np.uint8)), cs, w_km=1.6, key="riv_baram" if nm == "Baram" else None)
    for k, lines in RIV.items():
        m[k] = np.zeros((H, W), np.uint8)
        for cs in lines: _river(m[k], cs, w_km=1.5, key=k)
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

"""props3d.py - three.js props (people, flags, ship, derrick, coins, treaty) rendered with the map's camera."""
import base64, math, os, threading, functools
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import numpy as np, cv2
from playwright.sync_api import sync_playwright
import geo

ROOT = geo.HERE

class _Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

# characters (consistent look in every shot)
CHAR = {
    "sultan":   dict(robe=0xe8b923, robeLong=True, sash=0x7a1f1f, hat="tengkolok", hatColor=0xc99a1e, skin=0xc99470, hair=0x1a1410, moustache=0x1a1410),
    "pembesar": dict(robe=0x2b5a3a, robeLong=True, sash=0xc9a227, hat="tengkolok", hatColor=0x6b1d1d, skin=0xc99470, hair=0x1a1410),
    "james":    dict(robe=0x1f2a44, legs=0xe8e2d0, shirt=0xf2f2ee, hat="top", hatColor=0x141414, skin=0xf0c8a8, hair=0x5a3a22, moustache=0x5a3a22),
    "charles":  dict(robe=0xd9cfae, legs=0xd9cfae, shirt=0xffffff, hat="pith", hatColor=0xf0ead8, skin=0xf0c8a8, hair=0x8a8a8a, beard=0x9a9a9a),
    "overbeck": dict(robe=0x2f2f36, legs=0x2a2a2a, shirt=0xf2f2ee, hat="top", hatColor=0x101010, skin=0xf0c8a8, hair=0x3a2a1a, beard=0x3a2a1a),
    "miner":    dict(robe=0x2c3e66, legs=0x1e1e24, hat="conical", skin=0xc99470, hair=0x14100c, queue=True),
    "miner2":   dict(robe=0x5b6b78, legs=0x2a2a30, hat="conical", skin=0xc08a62, hair=0x14100c, queue=True),
    "abdullah": dict(robe=0x1d4f8c, robeLong=True, sash=0x8a1c2a, hat="tengkolok", hatColor=0x2a1f1a, skin=0xc99470, hair=0x1a1410, moustache=0x1a1410),
    "yap":      dict(robe=0x3a4a78, robeLong=True, hat="skullcap", hatColor=0x111114, skin=0xe0b48a, hair=0x14100c, moustache=0x14100c, queue=True),
    "swettenham": dict(robe=0xf0eee6, legs=0xf0eee6, shirt=0xffffff, hat="pith", hatColor=0xf4efe0, skin=0xf0c8a8, hair=0x7a5a3a, moustache=0x7a5a3a),
    "king":     dict(robe=0xf3f0e6, legs=0xf3f0e6, epaulette=True, diag=0xb0182a, skin=0xd8a678, hair=0x14100c, moustache=0x14100c),
    "french":   dict(robe=0x1f2a50, legs=0xa83232, epaulette=True, hat="kepi", hatColor=0x1f2a50, skin=0xf0c8a8, hair=0x5a3a22, moustache=0x5a3a22),
    "british":  dict(robe=0xf0eee6, legs=0xf0eee6, shirt=0xffffff, hat="pith", hatColor=0xf4efe0, skin=0xf0c8a8, hair=0x7a5a3a, moustache=0x7a5a3a),
    "dent":     dict(robe=0x5a4636, legs=0x3a3a3a, shirt=0xf2f2ee, hat="top", hatColor=0x2a2018, skin=0xf0c8a8, hair=0x8a5a30, moustache=0x8a5a30),
}

class Three:
    def __init__(self):
        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_Quiet, directory=ROOT))
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.pw = sync_playwright().start()
        exe = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None
        self.b = self.pw.chromium.launch(executable_path=exe,
            args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-sandbox"])
        self.pg = self.b.new_page()
        self.pg.goto(f"http://127.0.0.1:{self.srv.server_port}/three/props.html")
        self.pg.wait_for_function("window.ready === true", timeout=60000)

    def close(self):
        self.b.close(); self.pw.stop(); self.srv.shutdown()

    def render(self, cam, props, t=0.0, ss=None):
        ss = ss or (2 if cam.W <= 400 else 1)
        """props: dicts with type, lon, lat, px (screen height in px), optional yaw_deg, plus params. Returns RGBA float."""
        if not props:
            return None
        tgt = cam.C + cam.D * cam.fwd
        up = -cam.R[1]
        jp = []
        for p in props:
            q = dict(p)
            x, y = geo.ll2km(q.pop("lon"), q.pop("lat"))
            ref = {"person": 1.08, "flag": 1.23, "ship": 2.4, "derrick": 1.0, "coin": 1.0, "treaty": 1.0, "sampan": 0.6,
                   "ingot": 0.5, "shop": 0.8, "fire": 1.2, "mosquito": 1.2,
                   "gunboat": 1.3, "angkor": 1.0, "train": 0.5}[q["type"]]
            s = q.pop("px") * (cam.W / 360.0) / cam.scale_at(*geo_inv(x, y)) / ref
            # face the camera, plus optional turn
            dx, dy = cam.C[0] - x, cam.C[1] - y
            yaw = math.atan2(dx, -dy) + math.radians(q.pop("yaw_deg", 0))
            if "abs_yaw" in q:                                  # absolute heading (deg from north) for boats on a river
                yaw = math.pi / 2 - math.radians(q.pop("abs_yaw"))
            if "char" in q:
                q.update(CHAR[q.pop("char")])
            lean = {"person": 0.72, "flag": 0.45, "ship": 0.3, "derrick": 0.35, "shop": 0.25, "sampan": 0.2, "gunboat": 0.3, "angkor": 0.2, "train": 0.15}.get(q["type"], 0.0)
            if q.get("pose") == "down": lean = 0.0
            q.update(x=x, y=y, s=s, yaw=yaw, z=q.get("z_km", 0), lean=math.radians(90 - cam.tilt) * lean)
            jp.append(q)
        job = dict(W=cam.W * ss, H=cam.H * ss, t=t, props=jp,
                   cam=dict(pos=cam.C.tolist(), target=tgt.tolist(), up=up.tolist(), fov=40,
                            near=cam.D * 0.02, far=cam.D * 8))
        for attempt in range(3):
            try:
                if self.pg.evaluate("() => window.glLost()"):
                    raise RuntimeError("webgl context lost")
                url = self.pg.evaluate("j => window.renderFrame(j)", job)
                if self.pg.evaluate("() => window.glLost()"):
                    raise RuntimeError("webgl context lost")
                break
            except Exception:
                self.pg.reload(); self.pg.wait_for_function("window.ready === true", timeout=60000)
        self.n = getattr(self, "n", 0) + 1
        if self.n % 150 == 0:                                   # fresh page now and then keeps memory flat
            self.pg.reload(); self.pg.wait_for_function("window.ready === true", timeout=60000)
        png = base64.b64decode(url.split(",", 1)[1])
        img = cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_UNCHANGED)  # BGRA
        img = cv2.resize(img, (cam.W, cam.H), interpolation=cv2.INTER_AREA)
        return img

def geo_inv(x, y):
    from pyproj import Transformer
    global _inv
    try:
        _inv
    except NameError:
        _inv = Transformer.from_crs(f"+proj=laea +lat_0={geo.LAT0} +lon_0={geo.LON0} +units=km", "EPSG:4326", always_xy=True)
    return _inv.transform(x, y)

def composite(rgb, bgra):
    if bgra is None:
        return rgb
    a = bgra[..., 3:4].astype(np.float32) / 255.0
    fg = bgra[..., 2::-1].astype(np.float32)          # BGR -> RGB (premultiplied by browser? toDataURL is straight alpha)
    out = rgb.astype(np.float32) * (1 - a) + fg * a
    return np.clip(out, 0, 255).astype(np.uint8)

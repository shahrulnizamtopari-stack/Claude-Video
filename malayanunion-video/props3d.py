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
    "british":  dict(robe=0x2b3040, legs=0x2b3040, shirt=0xf2f2ee, hat="none", skin=0xf0c8a8, hair=0x8a7a66, moustache=0x8a7a66),
    "tunku":    dict(robe=0x1d2029, legs=0x1d2029, shirt=0xf2f2ee, hat="songkok", hatColor=0x111111, skin=0xc99470, hair=0x9a9a9a),
    "lee":      dict(robe=0xf4f4f0, legs=0xf0f0ea, shirt=0xffffff, hat="none", skin=0xe8c09a, hair=0x141210),
    "askar":    dict(robe=0x55603a, legs=0x4b5533, hat="helmet", hatColor=0x4a5232, skin=0xb88a62, hair=0x141210),
    "rakyat1":  dict(robe=0x2c5d8f, robeLong=True, sash=0x3a2a20, hat="songkok_putih", hatColor=0x111111, skin=0xc08a62, hair=0x141210),
    "rakyat2":  dict(robe=0x7a2c3c, robeLong=True, sash=0x2a2a40, hat="songkok_putih", hatColor=0x111111, skin=0xb8845c, hair=0x141210, moustache=0x141210),
    "rakyat3":  dict(robe=0x2f6b4a, robeLong=True, sash=0x5a1e24, hat="songkok_putih", hatColor=0x111111, skin=0xc9946c, hair=0x141210),
    "rakyat4":  dict(robe=0xd9c9a0, robeLong=True, sash=0x2a4a6a, hat="songkok_putih", hatColor=0x111111, skin=0xb07c55, hair=0x141210),
    "dent":     dict(robe=0x5a4636, legs=0x3a3a3a, shirt=0xf2f2ee, hat="top", hatColor=0x2a2018, skin=0xf0c8a8, hair=0x8a5a30, moustache=0x8a5a30),
}

class Three:
    def __init__(self):
        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_Quiet, directory=ROOT))
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.pw = sync_playwright().start()
        exe = next((p for p in ("/usr/bin/google-chrome", "/opt/pw-browsers/chromium") if os.path.exists(p)), None)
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
            ref = {"person": 1.08, "flag": 1.23, "ship": 2.4, "derrick": 1.0, "coin": 1.0, "treaty": 1.0, "para": 2.0, "lectern": 1.0, "tvcam": 1.0, "crown": 0.75}[q["type"]]
            s = q.pop("px") * (cam.W / 360.0) / cam.scale_at(*geo_inv(x, y)) / ref
            # face the camera, plus optional turn
            dx, dy = cam.C[0] - x, cam.C[1] - y
            yaw = math.atan2(dx, -dy) + math.radians(q.pop("yaw_deg", 0))
            if "char" in q:
                q = {**CHAR[q.pop("char")], **q}
            lean = {"person": 0.72, "flag": 0.45, "ship": 0.3, "derrick": 0.35, "para": 0.3, "lectern": 0.3, "tvcam": 0.3, "crown": 0.35}.get(q["type"], 0.0)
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

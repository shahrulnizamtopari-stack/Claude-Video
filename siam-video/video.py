"""video.py - render frames (map + motion blur + 3D props + sharp overlays) and pipe them into ffmpeg.
usage: python3 video.py preview|final [--contact] """
import os, sys, math, subprocess, multiprocessing as mp
import numpy as np, cv2
import render as R, anim

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 24
_three = None

def _init():
    global _three
    import props3d
    _three = props3d.Three()

def frame(args):
    t, W, H, maxsub = args
    cam = anim.camera(t, W, H)
    # motion blur on fast moves: test 3 ground points half a frame before/after
    dt = 0.5 / FPS
    ca, cb = anim.camera(t - dt, W, H), anim.camera(t + dt, W, H)
    move = 0
    for ll in ((cam_ll := anim.cam_params(t))[0:2], ):
        pass
    pts = []
    lon, lat = anim.cam_params(t)[0:2]
    for dx, dy in ((0, 0), (0.3, 0.2), (-0.3, -0.2)):
        pa, pb = ca.ll(lon + dx, lat + dy), cb.ll(lon + dx, lat + dy)
        if pa[0] is not None and pb[0] is not None:
            move = max(move, math.hypot(pa[0] - pb[0], pa[1] - pb[1]))
    thr = 2.5 * W / 720
    n = 1 if move <= thr else min(maxsub, int(math.ceil(move / thr)))
    acc = None
    for k in range(n):
        tk = t + ((k + 0.5) / n - 0.5) / FPS if n > 1 else t
        ck = anim.camera(tk, W, H)
        st = anim.map_state(tk)
        img = R.compose_map(ck, st["layers"], waves=st["waves"], glow=st["glow"], cloud_t=tk, river_glow=st["river_glow"],
                            today=st["today"], fire=st["fire"], flood=st["flood"])
        acc = img.astype(np.float32) if acc is None else acc + img
    img = (acc / n).astype(np.uint8)
    bl = cv2.GaussianBlur(img, (0, 0), 1.1 * W / 720)
    img = cv2.addWeighted(img, 1.55, bl, -0.55, 0)          # light sharpening of the map
    img = anim.ground(img, cam, t)
    pr = anim.props(t)
    if pr:
        import props3d
        img = props3d.composite(img, _three.render(cam, pr, t=t))
    past, fl = anim.era(t)
    img = R.grade(img, past, fl, seed=int(t * FPS))
    o = R.Overlay(img)
    S = W / 360.0
    if S != 1:
        o.c.scale(S, S); o.S = S; o.W, o.H = 360, int(round(H / S))
    anim.overlays(o, VCam(cam, S), t, set())
    return o.image()

class VCam:
    """the camera as seen by overlays drawn on a 360-wide virtual canvas"""
    def __init__(self, cam, S):
        self.c, self.S = cam, S
        self.W, self.H = int(round(cam.W / S)), int(round(cam.H / S))
        self.km_per_px = cam.km_per_px * S
    def ll(self, lon, lat):
        x, y = self.c.ll(lon, lat)
        return (None, None) if x is None else (x / self.S, y / self.S)

def contact(t0, t1, W, H, path, n=12, per_row=6):
    _init()
    ts = np.linspace(t0 + 0.2, t1 - 0.2, n)
    fr = [frame((t, W, H, 4)) for t in ts]
    rows = [np.hstack(fr[i:i + per_row]) for i in range(0, n, per_row)]
    sheet = np.vstack(rows)
    for i, t in enumerate(ts):
        r, c = divmod(i, per_row)
        cv2.putText(sheet, f"{t:.1f}s", (c * W + 8, r * H + H - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    cv2.imwrite(path, sheet[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 85])
    _three.close()

def encode(name, t0, t1, W, H, crf, preset, maxsub, workers=2):
    out = os.path.join(HERE, name)
    n = int(round((t1 - t0) * FPS))
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-ss", f"{t0}", "-t", f"{t1 - t0}", "-i", os.path.join(HERE, "mix.wav"),
           "-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    jobs = [(t0 + i / FPS, W, H, maxsub) for i in range(n)]
    with mp.get_context("fork").Pool(workers, initializer=_init) as pool:
        for i, fr in enumerate(pool.imap(frame, jobs, chunksize=4)):
            p.stdin.write(fr.tobytes())
            if i % 48 == 0: print(f"  frame {i}/{n}", flush=True)
    p.stdin.close(); p.wait()
    print("wrote", out)

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "contact":
        contact(0, 10, 360, 640, os.path.join(HERE, "contact_preview.jpg"))
    elif mode == "contact_full":
        import anim
        ts = [float(x) for x in sys.argv[2:]]
        _init()
        fr = [frame((t, 360, 640, 4)) for t in ts]
        for i, f in enumerate(fr):
            cv2.putText(f, f"{ts[i]:.1f}s", (8, 630), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        rows = [np.hstack(fr[i:i + 6]) for i in range(0, len(fr), 6)]
        cv2.imwrite(os.path.join(HERE, "contact_full.jpg"), np.vstack(rows)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 80])
        _three.close()
    elif mode == "preview_full":
        import anim
        encode("preview_clean.mp4", 0, anim.T("end"), 360, 640, 23, "veryfast", 4)
    elif mode == "preview":
        encode("preview_clean.mp4", 0, 10, 360, 640, 23, "veryfast", 4)
    elif mode == "final":
        import anim
        encode("final_clean.mp4", 0, anim.T("end"), 1080, 1920, 12, "veryfast", 8)

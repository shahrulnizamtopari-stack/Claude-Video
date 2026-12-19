"""Render clean 1080x1920 plates for the cover with their own cameras (no captions).

Run from animation-engine/: PYTHONPATH=. xvfb-run -a .venv/bin/python ../stories/dinding-jiran/cover/plates.py
Writes ../stories/dinding-jiran/out/plates/<name>.png
"""
import dataclasses, runpy, sys
from pathlib import Path

import cv2 as cv
from engine.camera import Shot
from engine.renderer import Renderer

STORY = Path(__file__).resolve().parents[1]
g = runpy.run_path(str(STORY / "scene.py"))
base = g["scene"]

# name: (time, eye, target, fov, light)
PLATES = {
    "smug": (35.1, (-0.9, 3.0, 15.9), (2.9, 2.55, 13.55), 46, "depan", ((0, 0, 12), 30)),
    "licin": (23.2, (8.4, 3.0, -19.6), (0.8, 4.6, -12.6), 58, "pagi", ((-2, 0, -12), 34)),
    "ros": (27.1, (-2.0, 1.5, -18.2), (-6.2, 3.9, -14.4), 66, "pagi", ((-2, 0, -12), 34)),
    "korang": (67.0, (-5.9, 2.6, -20.6), (-2.9, 4.2, -15.3), 52, "pagi", ((-2, 0, -12), 34)),
}

out = STORY / "out" / "plates"
out.mkdir(parents=True, exist_ok=True)
for name in sys.argv[1:] or PLATES:
    t, eye, target, fov, light, shadow = PLATES[name]
    shot = Shot("cover", 0, [(0, eye, target, fov), (base.length, eye, target, fov)], light=light,
                shadow=shadow, sd=0.3)
    scene = dataclasses.replace(base, shots=[shot])
    r = Renderer(scene, 1080, [])
    try:
        cv.imwrite(str(out / f"{name}.png"), r.draw(round(t * scene.fps)))
    finally:
        r.ctx.release()
    print("done", name, flush=True)

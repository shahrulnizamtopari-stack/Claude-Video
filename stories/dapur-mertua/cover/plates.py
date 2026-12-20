"""Render clean 1080x1920 plates for the cover with their own cameras (no captions).

Run from animation-engine/: PYTHONPATH=. xvfb-run -a .venv/bin/python ../stories/dapur-mertua/cover/plates.py
Writes ../stories/dapur-mertua/out/plates/<name>.png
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
    "mak": (26.2, (2.3, 2.75, 0.8), (5.75, 2.3, 0.3), 42, "dapur", ((4, 0, 0), 18)),
    "mira": (3.6, (0.2, 2.95, 4.0), (2.55, 2.65, 1.0), 44, "dapur", ((1, 0, 0), 18)),
    "amir": (28.6, (3.4, 2.45, 2.3), (3.4, 1.75, -1.25), 40, "dapur", ((3, 0, 0), 18)),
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

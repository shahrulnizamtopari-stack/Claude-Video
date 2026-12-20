"""Render clean 1080x1920 plates for the cover with their own cameras (no captions).

Run from animation-engine/: PYTHONPATH=. xvfb-run -a .venv/bin/python ../stories/rumah-tiang/cover/plates.py
Writes ../stories/rumah-tiang/out/plates/<name>.png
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
    "roof": (37.8, (19.6, 6.2, 11.0), (17.0, 7.15, 2.3), 42, "stormy"),
    "atuk": (41.25, (1.0, 4.4, 18.5), (-1.1, 4.4, 6.5), 70, "stormy"),
}

out = STORY / "out" / "plates"
out.mkdir(parents=True, exist_ok=True)
for name in sys.argv[1:] or PLATES:
    t, eye, target, fov, light = PLATES[name]
    shot = Shot("cover", 0, [(0, eye, target, fov), (base.length, eye, target, fov)], light=light,
                shadow=((4, 0, 4), 34), sd=0.3)
    scene = dataclasses.replace(base, shots=[shot])
    r = Renderer(scene, 1080, [])
    try:
        cv.imwrite(str(out / f"{name}.png"), r.draw(round(t * scene.fps)))
    finally:
        r.ctx.release()
    print("done", name, flush=True)

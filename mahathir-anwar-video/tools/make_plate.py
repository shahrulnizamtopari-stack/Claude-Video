#!/usr/bin/env python3
"""Turn a photo into a LABEL MERAH background plate: desaturated, cooled, darkened, faded at the bottom, optional blur.
usage: make_plate.py in.jpg out.jpg [--blur 0] [--level .34] [--sat .45] [--x .5] [--y .5]"""
import argparse
import numpy as np
from PIL import Image, ImageFilter, ImageOps
p = argparse.ArgumentParser(); p.add_argument("src"); p.add_argument("dst")
for k, v in dict(blur=0, level=.34, sat=.45, x=.5, y=.5).items(): p.add_argument("--" + k, type=float, default=v)
a = p.parse_args(); W, H = 1188, 2112
im = ImageOps.fit(ImageOps.exif_transpose(Image.open(a.src)).convert("RGB"), (W, H), Image.LANCZOS, centering=(a.x, a.y))
if a.blur: im = im.filter(ImageFilter.GaussianBlur(a.blur))
v = np.asarray(im).astype(np.float32) / 255; g = v @ np.array([.3, .59, .11], np.float32)
red = np.clip((v[..., 0] - np.maximum(v[..., 1], v[..., 2])) * 2.2, 0, 1)[..., None]      # reds keep their colour
sat = a.sat + (.95 - a.sat) * red; v = g[..., None] * (1 - sat) + v * sat
v = v ** 1.15 * np.array([.96, 1.0, 1.05], np.float32) * a.level * 1.5
y = np.linspace(0, 1, H)[:, None, None]; x = np.linspace(-1, 1, W)[None, :, None]
v *= (1 - .85 * np.clip((y - .55) / .45, 0, 1) ** 1.3) * (1 - .30 * np.clip(1 - y / .22, 0, 1)) * (1 - .22 * x ** 2)
Image.fromarray((np.clip(v, 0, 1) * 255).astype(np.uint8)).save(a.dst, quality=88); print(a.dst, "mean luma %.0f" % (v.mean() * 255))

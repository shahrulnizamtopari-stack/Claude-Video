#!/usr/bin/env python3
"""tools/clean_cut.py in.png out.png -> cut-out portrait with a smooth rim and no coloured fringe from its old background."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
im = np.array(Image.open(sys.argv[1]).convert("RGBA")).astype(float); a = im[..., 3]
disc = lambda r: (lambda y, x: x * x + y * y <= r * r)(*np.ogrid[-r:r + 1, -r:r + 1])
P = 60; m = np.pad(a > 60, P, mode="edge")
m = nd.binary_fill_holes(nd.binary_closing(m, disc(26))); m = nd.binary_opening(m, disc(14)); m = nd.binary_erosion(m, disc(3))
sm = nd.gaussian_filter(m.astype(float), 5) > .5; al = nd.gaussian_filter(sm.astype(float), 1.5)[P:-P, P:-P]
core = nd.binary_erosion(sm, disc(8))[P:-P, P:-P] & (a > 200)
i = nd.distance_transform_edt(~core, return_distances=False, return_indices=True); rgb = im[..., :3]; near = nd.gaussian_filter(rgb[i[0], i[1]], (1.2, 1.2, 0))
w = np.clip(nd.gaussian_filter(core.astype(float), 2.5), 0, 1)[..., None]; k = np.clip(rgb.mean(2, keepdims=True) / (near.mean(2, keepdims=True) + 1e-3), .6, 1.15)
Image.fromarray(np.dstack([rgb * w + near * k * (1 - w), al * 255]).clip(0, 255).astype(np.uint8)).save(sys.argv[2])

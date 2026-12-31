#!/usr/bin/env python3
"""tokoh.py cut.png out.png scale [rim L|R|LR] [rim size 5] : poster grade for a cut-out portrait (the face itself is not changed).
Upscale, tidy edge, contrast, red rim light, fine grain."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
src, out, k, rim = sys.argv[1], sys.argv[2], float(sys.argv[3]), (sys.argv[4] if len(sys.argv) > 4 else "L")
im = Image.open(src).convert("RGBA")
a = np.array(im)[..., 3].astype(float) / 255
if "netan" in src:
    for q in range(172, 216): a[:round(np.interp(q, [172, 182, 190, 205, 216], [60, 56, 53, 50, 49])), q] = 0            # flag pole behind the head
m = nd.binary_fill_holes(nd.binary_opening(a > .5, iterations=2)); lab, n = nd.label(m)
m = lab == (np.bincount(lab.ravel())[1:].argmax() + 1)
a = np.where(nd.binary_erosion(m, iterations=6), 1, a) * nd.binary_dilation(m, iterations=1)   # solid inside, soft edge
rgb = np.array(im)[..., :3].astype(float)
core = nd.binary_erosion(m, iterations=3); i = nd.distance_transform_edt(~core, return_distances=False, return_indices=True)
w = np.clip(nd.gaussian_filter(core.astype(float), 1), 0, 1)[..., None]; rgb = rgb * w + rgb[i[0], i[1]] * (1 - w)  # no old background in the rim
W, H = round(im.width * k), round(im.height * k)
rgb = np.stack([np.array(Image.fromarray(rgb[..., c].astype(np.float32)).resize((W, H), Image.LANCZOS)) for c in range(3)], -1)
a = np.array(Image.fromarray(a.astype(np.float32)).resize((W, H), Image.BICUBIC)).clip(0, 1); a = np.clip((nd.gaussian_filter(a, 1.4 * k / 2) - .3) / .5, 0, 1)
L = rgb @ [.3, .59, .11]
d = (L - nd.gaussian_filter(L, 34)) * .38 + (L - nd.gaussian_filter(L, 2.2 * k / 2)) * (.65 if k > 1.5 else .3)          # clarity, then edge sharpness
x = (rgb + d[..., None]) / 255
g = x.mean(2, keepdims=True); x = g + (x - g) * .9
x = np.clip(x, 0, 1) ** 1.22; x = np.clip((x - .5) * 1.12 + .47, 0, 1)
q = 5 if len(sys.argv) < 6 else float(sys.argv[5]); P = 90; s = nd.gaussian_filter(np.pad(a, P, mode="edge"), 2.6 * q); sh = round(3.4 * q); r = np.zeros_like(s)
if "L" in rim: r = np.maximum(r, np.clip(s - np.roll(s, sh, 1), 0, 1))
if "R" in rim: r = np.maximum(r, np.clip(s - np.roll(s, -sh, 1), 0, 1))
r = r[P:-P, P:-P]; yy = np.linspace(0, 1, H)[:, None]; r = np.clip(r * 2.6, 0, 1) * np.clip((yy - .05) * 6, 0, 1)
red = np.array([1, .1, .07]); x = 1 - (1 - x) * (1 - red * (r * .8)[..., None])
rng = np.random.default_rng(3); x += (nd.gaussian_filter(rng.normal(0, 1, (H, W)), .7) * .035)[..., None]
Image.fromarray(np.dstack([x.clip(0, 1) * 255, a * 255]).astype(np.uint8)).save(out)

#!/usr/bin/env python3
"""Poly Haven .hdr (CC0) -> small JPEG of the upper half, value = (hdr / K)^(1/2.2). usage: sky.py in.hdr out.jpg [K]"""
import sys, numpy as np
from PIL import Image
def rd(f):
    b = open(f, 'rb').read(); i = b.index(b'\n\n')+2; j = b.index(b'\n', i); d = b[i:j].split(); H, W = int(d[1]), int(d[3]); p = j+1; out = np.zeros((H, 4, W), np.uint8); a = np.frombuffer(b, np.uint8)
    for y in range(H):
        p += 4
        for c in range(4):
            x = 0
            while x < W:
                n = int(b[p])
                if n > 128: out[y, c, x:x+n-128] = b[p+1]; x += n-128; p += 2
                else: out[y, c, x:x+n] = a[p+1:p+1+n]; x += n; p += 1+n
    m = out.transpose(0, 2, 1).astype(np.float32); return m[..., :3]*np.exp2(m[..., 3:]-136)
h = rd(sys.argv[1]); H, W, _ = h.shape; l = h.max(2); y, x = np.unravel_index(l.argmax(), l.shape); up = l[:H//2]
K = float(sys.argv[3]) if len(sys.argv) > 3 else float(np.percentile(up, 99.0)); print(h.shape, 'sun az', (x+.5)/W*360, 'el', 90-(y+.5)/H*180, 'pct', np.percentile(up, [5, 50, 90, 99, 99.9]), 'zenith', h[H//8].mean(0), 'horizon', h[H//2-40].mean(0), 'K', K)
Image.fromarray((np.clip(h[:H//2]/K, 0, 1)**(1/2.2)*255+.5).astype(np.uint8)).save(sys.argv[2], quality=93)

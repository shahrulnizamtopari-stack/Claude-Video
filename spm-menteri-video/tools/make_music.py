#!/usr/bin/env python3
"""Slow, sad piano + strings bed for spm-menteri-video (assets/music.wav), synthesised from scratch (no samples, no copyright).
A minor. Not based on any anthem melody. Sits under the VO; level follows the scenes in beats.json."""
import json, os, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = json.load(open(os.path.join(ROOT, "assets", "beats.json"))); ST = {a: b for a, b, _ in B["scenes"]}; DUR = B["total"]
SR = 48000; N = int(SR * DUR)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
pno, stg, low = np.zeros(N), np.zeros(N), np.zeros(N)
def put(bus, s, t, g):
    i = int(t * SR); j = min(N, i + len(s))
    if 0 <= i < N: bus[i:j] += g * s[:j - i]
def piano(m, d=3.2):
    f = hz(m); tt = np.arange(int(d * SR)) / SR; y = np.zeros_like(tt)
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + .0004 * k * k)
        if fk < 9000: y += np.sin(2 * np.pi * fk * tt + k) * np.exp(-tt * (1.0 + .55 * k)) / k ** 1.5
    return y * np.minimum(1, tt / .006) * np.minimum(1, (d - tt) / .3)
def strings(m, d):
    f = hz(m); tt = np.arange(int(d * SR)) / SR; y = np.zeros_like(tt)
    for det in (-.0025, .0, .003):
        vib = .0025 * np.sin(2 * np.pi * 5.1 * tt + det * 900) / (2 * np.pi * 5.1)
        for k in range(1, 7): y += np.sin(2 * np.pi * f * k * (1 + det) * (tt + vib)) / k ** 1.7
    return y / 3 * np.clip(tt / 1.1, 0, 1) * np.clip((d - tt) / 1.1, 0, 1)
CH = [(33, [60, 64, 69]), (29, [60, 65, 69]), (36, [60, 64, 67]), (31, [59, 62, 67])]     # Am F C G
MEL = [[76, 72, 71], [72, 69, 71], [67, 72, 74], [74, 71, 67]]
BAR = 3.4
for b in range(int(DUR / BAR) + 1):
    t = b * BAR; root, ch = CH[b % 4]
    for m in ch: put(stg, strings(m, BAR + 1.1), t - (.5 if t else 0), .5)
    put(stg, strings(root + 12, BAR + 1.1), t - (.5 if t else 0), .7)
    put(low, strings(root, BAR + 1.0), t, .8)
    for i, m in enumerate([root + 12, ch[0], ch[1], ch[2], ch[1], ch[0]]): put(pno, piano(m), t + i * BAR / 6, .55 if i else .8)
    for i, m in enumerate(MEL[b % 4]): put(pno, piano(m, 3.6), t + (0, .5, .75)[i] * BAR, .8)
def curve(pts):
    x = np.arange(N) / SR; return np.interp(x, [p[0] for p in pts], [p[1] for p in pts])
s = ST
g_p = curve([(0, 1.1), (s["temb"], .9), (s["balik"], .5), (s["ramai"], .6), (s["podcast"], .35), (s["pilih"], .4), (s["maaf"], .7), (s["cctv"], .3), (s["luar"], .35), (s["malaysia"] - .3, .3), (s["malaysia"], 1.2), (s["akhir"], .8), (DUR - 2.5, 1.0), (DUR - .05, 0)])
g_s = curve([(0, .25), (s["anak"], .6), (s["temb"], .9), (s["balik"], .6), (s["ramai"], .9), (s["podcast"], .5), (s["cctv"], .7), (s["luar"], 1.0), (s["malaysia"] - .3, 1.1), (s["malaysia"], .3), (s["akhir"], .7), (DUR - .05, 0)])
g_l = curve([(0, .1), (s["temb"], .7), (s["ramai"], .9), (s["podcast"], .5), (s["cctv"], .8), (s["luar"], 1.0), (s["malaysia"] - .2, .9), (s["malaysia"], .2), (s["akhir"], .7), (DUR - .05, 0)])
mix = pno * g_p * .55 + stg * g_s * .16 + low * g_l * .16
wet = np.zeros(N)                                   # small hall: feed-forward echoes
for d, g in ((.031, .3), (.047, .27), (.071, .24), (.113, .2), (.173, .17), (.251, .13), (.367, .1), (.523, .07)):
    k = int(d * SR); wet[k:] += g * mix[:-k]
mix = mix + .8 * wet; mix = mix / np.max(np.abs(mix)) * .85
with wave.open(os.path.join(ROOT, "assets", "music.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("music ok", DUR)

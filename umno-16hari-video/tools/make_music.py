#!/usr/bin/env python3
"""Slow, sad piano + strings bed for umno-16hari-video (assets/music.wav), synthesised from scratch (no samples, no copyright).
D minor, 60 BPM. Not based on any anthem melody. Sits under the VO; level follows the scenes in beats.json."""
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
CH = [(38, [62, 65, 69]), (34, [62, 65, 70]), (31, [62, 67, 70]), (33, [61, 64, 69])]     # Dm Bb Gm A
MEL = [[74, 77, 76], [74, 70, 72], [70, 74, 72], [69, 73, 76]]
BAR = 3.6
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
g_p = curve([(0, .35), (s["titah"] - .3, .35), (s["titah"], 0), (s["kad"], .0), (s["kad"] + 1, .45), (s["kalendar"], .3), (s["sekolah"] - .6, .0), (s["sekolah"] + .1, 1.0), (s["lirik"], 1.15), (s["umno"], .9), (s["umno"] + .6, .45), (s["johari"], .5), (s["akhir"], .3), (DUR - 2.6, .9), (DUR - .05, 0)])
g_s = curve([(0, .55), (s["titah"], .2), (s["kad"], .5), (s["kalendar"], .85), (s["kalendar"] + 3.6, .15), (s["sekolah"], .15), (s["lirik"], .75), (s["junjung"], .95), (s["umno"], 1.0), (s["hujah"], .6), (s["johari"], .85), (s["boleh"], 1.1), (s["akhir"], .7), (B["words"][-1][1] - .4, .08), (DUR - 2.2, .55), (DUR - .05, 0)])
g_l = curve([(0, .9), (s["seen"], .4), (s["kad"], .5), (s["kalendar"], 1.0), (s["sekolah"] - .3, .1), (s["junjung"], .5), (s["umno"], 1.0), (s["boleh"], 1.0), (s["akhir"], .7), (DUR - .05, 0)])
mix = pno * g_p * .55 + stg * g_s * .16 + low * g_l * .16
wet = np.zeros(N)                                   # small hall: feed-forward echoes
for d, g in ((.031, .3), (.047, .27), (.071, .24), (.113, .2), (.173, .17), (.251, .13), (.367, .1), (.523, .07)):
    k = int(d * SR); wet[k:] += g * mix[:-k]
mix = mix + .8 * wet; mix = mix / np.max(np.abs(mix)) * .85
with wave.open(os.path.join(ROOT, "assets", "music.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("music ok", DUR)

#!/usr/bin/env python3
"""Shorten the long silences of the raw voiceover (the user asked for it) and add one breath after the question, where the title and the rewind play.
usage: trim_voice.py raw.wav ; writes assets/voiceover.wav and prints GAPS for assets/timing.js"""
import sys, os, wave, numpy as np
w = wave.open(sys.argv[1]); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
SIL = [(2.35, 2.95, .4), (8.92, 9.70, .45), (10.03, 10.66, .3), (12.07, 13.00, 2.1), (20.61, 21.26, .4), (22.71, 23.50, .5), (27.35, 28.02, .4), (29.96, 30.73, .45), (36.32, 36.96, .4), (38.66, 39.40, .42), (40.88, 41.73, .45), (43.39, 44.18, .42), (45.31, 46.26, .45), (49.74, 50.44, .45), (53.92, 54.59, .42), (55.69, 56.34, .42), (59.39, 60.25, .5), (64.86, 65.47, .42), (68.55, 69.62, .5), (71.78, 72.50, .42), (74.15, 74.92, .42), (78.26, 79.21, .5), (82.59, 83.46, .55)]
out, pos, gaps, f = [], 0, [], int(.012 * sr)
for a, b, k in SIL:
    m = (a + b) / 2; d = k - (b - a); gaps.append([round(m, 2), round(d, 2)])
    if d < 0: e0, e1 = int((m + d / 2) * sr), int((m - d / 2) * sr); s = x[pos:e0].copy(); t = x[e1:e1 + f] * np.linspace(0, 1, f); s[-f:] = s[-f:] * np.linspace(1, 0, f); out.append(s); pos = e1
    else: e = int(m * sr); s = x[pos:e].copy(); s[-f:] *= np.linspace(1, 0, f); out += [s, np.zeros(int(round(d * sr)), np.float32)]; pos = e
out.append(x[pos:]); y = np.concatenate(out); o = wave.open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "voiceover.wav"), "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); print(len(x) / sr, "->", len(y) / sr); print("GAPS =", gaps)

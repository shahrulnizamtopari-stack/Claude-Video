#!/usr/bin/env python3
"""Shorten the long silences of the raw voiceover (the user asked for it) and add one breath after the question, where the title and the rewind play.
usage: trim_voice.py raw.wav ; writes assets/voiceover.wav and prints GAPS for assets/timing.js"""
import sys, os, wave, numpy as np
w = wave.open(sys.argv[1]); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
SIL = [(2.23, 2.99, .45), (4.52, 5.11, .4), (8.26, 8.92, .42), (10.75, 11.45, 2.35), (13.81, 14.25, .34), (15.10, 15.61, .38), (16.78, 17.43, .45), (21.30, 21.97, .42), (24.84, 25.43, .42), (26.93, 27.64, .45), (31.09, 31.58, .4), (33.86, 34.51, .42), (36.55, 37.35, .5), (40.26, 41.0, .45), (42.89, 43.61, .5), (48.61, 49.21, .42), (51.07, 51.87, .5), (53.67, 54.27, .42), (56.25, 56.88, .55), (58.98, 59.58, .45), (61.10, 61.68, .42), (66.59, 67.24, .45), (71.73, 72.54, .6), (74.12, 74.70, .45), (77.04, 77.72, .55)]
out, pos, gaps, f = [], 0, [], int(.012 * sr)
for a, b, k in SIL:
    m = (a + b) / 2; d = k - (b - a); gaps.append([round(m, 2), round(d, 2)])
    if d < 0: e0, e1 = int((m + d / 2) * sr), int((m - d / 2) * sr); s = x[pos:e0].copy(); t = x[e1:e1 + f] * np.linspace(0, 1, f); s[-f:] = s[-f:] * np.linspace(1, 0, f); out.append(s); pos = e1
    else: e = int(m * sr); s = x[pos:e].copy(); s[-f:] *= np.linspace(1, 0, f); out += [s, np.zeros(int(round(d * sr)), np.float32)]; pos = e
out.append(x[pos:]); y = np.concatenate(out); o = wave.open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "voiceover.wav"), "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); print(len(x) / sr, "->", len(y) / sr); print("GAPS =", gaps)

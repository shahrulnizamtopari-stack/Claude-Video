#!/usr/bin/env python3
"""Leaves the voice as it is, only gives some pauses more air: the title and the rewind, the dam giving way, the quiet after the loss.
usage: trim_voice.py raw.wav ; writes assets/voiceover.wav and prints GAPS for assets/timing.js"""
import sys, os, wave, numpy as np
w = wave.open(sys.argv[1]); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
SIL = [(13.70, 14.32, 1.6), (14.97, 15.96, 1.15), (24.44, 24.99, .45), (27.01, 27.56, .7), (31.92, 32.39, 1.3), (34.46, 34.96, .7), (36.52, 37.0, .55), (37.97, 38.69, .9), (60.80, 61.47, .8), (69.61, 70.24, .7), (74.41, 75.12, .8)]
out, pos, gaps, f = [], 0, [], int(.012 * sr)
for a, b, k in SIL:
    m = (a + b) / 2; d = k - (b - a); gaps.append([round(m, 2), round(d, 2)])
    if d < 0: e0, e1 = int((m + d / 2) * sr), int((m - d / 2) * sr); s = x[pos:e0].copy(); t = x[e1:e1 + f] * np.linspace(0, 1, f); s[-f:] = s[-f:] * np.linspace(1, 0, f); out.append(s); pos = e1
    else: e = int(m * sr); s = x[pos:e].copy(); s[-f:] *= np.linspace(1, 0, f); out += [s, np.zeros(int(round(d * sr)), np.float32)]; pos = e
out.append(x[pos:]); y = np.concatenate(out); o = wave.open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "voiceover.wav"), "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); print(len(x) / sr, "->", len(y) / sr); print("GAPS =", gaps)

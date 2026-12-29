#!/usr/bin/env python3
"""Shorten the long silences of the raw voiceover (the user asked for it) and add one breath after the question, where the title and the rewind play.
usage: trim_voice.py raw.wav ; writes assets/voiceover.wav and prints GAPS for assets/timing.js"""
import sys, os, wave, numpy as np
w = wave.open(sys.argv[1]); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
SIL = [(6.02, 6.84, .5), (8.95, 9.42, 1.6), (10.12, 10.95, 1.15), (16.12, 16.54, .36), (18.4, 19.0, .45), (19.9, 20.4, .4), (26.25, 26.97, .5), (30.1, 30.94, .6), (33.08, 33.78, .5), (34.56, 35.38, .55), (36.73, 37.22, .4), (44.85, 45.63, .55), (47.94, 48.38, .4), (50.68, 51.42, .55), (52.17, 52.8, .5), (58.36, 58.98, .5), (61.4, 62.12, .45), (65.32, 66.17, .6), (70.02, 70.77, .65)]
out, pos, gaps, f = [], 0, [], int(.012 * sr)
for a, b, k in SIL:
    m = (a + b) / 2; d = k - (b - a); gaps.append([round(m, 2), round(d, 2)])
    if d < 0: e0, e1 = int((m + d / 2) * sr), int((m - d / 2) * sr); s = x[pos:e0].copy(); t = x[e1:e1 + f] * np.linspace(0, 1, f); s[-f:] = s[-f:] * np.linspace(1, 0, f); out.append(s); pos = e1
    else: e = int(m * sr); s = x[pos:e].copy(); s[-f:] *= np.linspace(1, 0, f); out += [s, np.zeros(int(round(d * sr)), np.float32)]; pos = e
out.append(x[pos:]); y = np.concatenate(out); o = wave.open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "voiceover.wav"), "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); print(len(x) / sr, "->", len(y) / sr); print("GAPS =", gaps)

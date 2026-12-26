#!/usr/bin/env python3
"""Find the silences in a voiceover (mono 16-bit WAV) and print PAUSES entries that shorten them.
python3 tools/trim_gaps.py assets/voiceover.wav [keep=0.20] ["52.5:0.36,65.7:0.34"]   (second argument: beats to keep longer, gap start : seconds)"""
import sys, wave
import numpy as np
f = wave.open(sys.argv[1]); r = f.getframerate(); assert f.getnchannels() == 1 and f.getsampwidth() == 2
KEEP = float(sys.argv[2]) if len(sys.argv) > 2 else .20; BEAT = [tuple(map(float, x.split(":"))) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else []
a = np.frombuffer(f.readframes(f.getnframes()), np.int16) / 32768; h = r // 200; e = 20 * np.log10(np.sqrt((a[:len(a) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-6)
q = np.concatenate([[False], e < -42, [False]]); on = np.flatnonzero(q[1:] & ~q[:-1]) / 200; off = np.flatnonzero(~q[1:] & q[:-1]) / 200; out = []
for s, t in zip(on, off):
    if t - s < KEEP + .09 or s < .1 or t > len(a) / r - .05: continue
    k = next((b for x, b in BEAT if abs(x - s) < .2), KEEP); d = t - s - k
    if d >= .03: out.append(f"[{s + k * .55:.3f}, -{d:.3f}]")
print(f"{len(out)} gaps, {sum(float(x.split('-')[1][:-1]) for x in out):.2f} s removed\nexport const PAUSES = [{', '.join(out)}];")

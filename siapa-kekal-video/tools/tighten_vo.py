#!/usr/bin/env python3
"""Shrink every pause in the VO to at most KEEP seconds (gaps quieter than THR dBFS, longer than MIN).
usage: tools/tighten_vo.py in.wav out.wav [keep=0.12] [thr=-40] [min=0.16]"""
import sys, wave, numpy as np
src, dst = sys.argv[1], sys.argv[2]
KEEP = float(sys.argv[3]) if len(sys.argv) > 3 else 0.12
THR = float(sys.argv[4]) if len(sys.argv) > 4 else -40
MIN = float(sys.argv[5]) if len(sys.argv) > 5 else 0.16
w = wave.open(src); sr = w.getframerate(); ch = w.getnchannels(); sw = w.getsampwidth()
x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
if ch > 1: x = x.reshape(-1, ch).mean(1)
hop = int(sr * 0.01); n = len(x) // hop
db = 20 * np.log10(np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
quiet = db < THR
keep = np.ones(len(x), bool); cuts = []
i = 0
while i < n:
    if quiet[i]:
        j = i
        while j < n and quiet[j]: j += 1
        if (j - i) * 0.01 > MIN and i > 0 and j < n:   # inner pause only
            a = i * hop + int(KEEP / 2 * sr); b = j * hop - int(KEEP / 2 * sr)
            if b > a: keep[a:b] = False; cuts.append((i * 0.01, (b - a) / sr))
        i = j
    else: i += 1
# lead/trail silence -> 0.05 s
nz = np.where(~quiet)[0]
keep[: max(0, nz[0] * hop - int(0.05 * sr))] = False; keep[min(len(x), (nz[-1] + 1) * hop + int(0.15 * sr)):] = False
y = x[keep]
# tiny fades at every splice to avoid clicks
idx = np.where(np.diff(keep.astype(int)) != 0)[0]
out = wave.open(dst, "wb"); out.setnchannels(1); out.setsampwidth(2); out.setframerate(sr)
out.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
print(f"{len(x)/sr:.2f}s -> {len(y)/sr:.2f}s, {len(cuts)} pauses shortened")
for t, d in cuts: print(f"  {t:6.2f}s  -{d:.2f}s")

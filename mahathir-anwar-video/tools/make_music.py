#!/usr/bin/env python3
"""LABEL MERAH music: our own dark drone (A minor), no samples, no copyright -> assets/music.wav (48 kHz stereo).
usage: make_music.py [breath_time ...]   breath = the bed thins out for ~2 s there (put it under a key line)."""
import json, os, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR = 48000
DUR = json.load(open(os.path.join(ROOT, "assets", "cues.json")))["total"]; N = int(DUR * SR); t = np.arange(N) / SR; rng = np.random.default_rng(4)
BREATH = [float(x) for x in sys.argv[1:]]
lfo = lambda f, p=0: .5 + .5 * np.sin(2 * np.pi * f * t + p)
sub = np.sin(2 * np.pi * 55 * t + .6 * np.sin(2 * np.pi * .13 * t)) * (.55 + .45 * lfo(.25)) + .35 * np.sin(2 * np.pi * 27.5 * t)
hz = lambda m: 440 * 2 ** ((m - 69) / 12); BAR = 5.0
CH = [(57, 64, 69), (57, 62, 65), (58, 62, 69), (57, 64, 68)]       # Am, Dm/A, Bb, E/A: tension, never resolves
pad = np.zeros((N, 2))
for b in range(int(DUR / BAR) + 1):
    i = int(b * BAR * SR); m = min(N, i + int((BAR + 1.6) * SR)); n = m - i
    if n < SR // 2: continue
    tt = np.arange(n) / SR; e = np.minimum(1, tt / 1.6) * np.minimum(1, (n / SR - tt) / 1.6)
    for k, note in enumerate(CH[b % 4]):
        for ch, det in ((0, -.0025), (1, .0025)):
            pad[i:m, ch] += e * sum(np.sin(2 * np.pi * hz(note) * h * (1 + det) * tt + k + h) / h ** 1.6 for h in (1, 2, 3, 4))
air = sosfilt(butter(2, [300, 1800], "band", fs=SR, output="sos"), rng.standard_normal(N)) * lfo(.07, 1)
pulse = np.zeros(N)                                                  # low heartbeat, felt not heard
for p in np.arange(0, DUR, 2.5):
    for o, g in ((0, 1), (.28, .55)):
        i = int((p + o) * SR); x = np.arange(min(N - i, int(.35 * SR))) / SR
        if len(x) > 0: pulse[i:i + len(x)] += g * np.sin(2 * np.pi * (52 + 30 * np.exp(-x / .03)) * x) * np.exp(-x / .09)
g = np.ones(N)
for b in BREATH: g *= 1 - .8 * np.clip(1 - np.abs(t - b - 1) / 1.3, 0, 1) ** .5
edge = np.minimum(1, t / .4) * np.minimum(1, (DUR - t) / .9)
mix = np.stack([(.5 * sub + .5 * pulse) * (.35 + .65 * g) + g * (.11 * pad[:, c] + .05 * air) for c in (0, 1)], 1) * edge[:, None]
mix *= .5 / np.abs(mix).max(); wavfile.write(os.path.join(ROOT, "assets", "music.wav"), SR, (mix * 32767).astype(np.int16)); print("music %.1fs breaths %s" % (DUR, BREATH))

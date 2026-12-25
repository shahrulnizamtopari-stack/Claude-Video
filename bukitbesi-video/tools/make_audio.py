#!/usr/bin/env python3
"""Music, sound effects and final mix for the Bukit Besi railway film. Everything is synthesised here (no samples, no copyright);
only the voice is a recording. Output: renders/mix.wav (48 kHz stereo). All times are film seconds."""
import os, re, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(f"{R}/renders", exist_ok=True)
js = open(f"{R}/assets/timing.js").read(); LEAD = float(re.search(r"LEAD = ([\d.]+)", js)[1])
PAUSES = [tuple(map(float, x)) for x in re.findall(r"\[([\d.]+), ([\d.]+)\]", re.search(r"PAUSES = \[(.*?)\];", js)[1])]; DUR = round(LEAD + 59.96 + sum(d for _, d in PAUSES) + 3.3, 1)
SR = 48000; N = int(SR * DUR); rng = np.random.default_rng(7)
def bus(): return np.zeros((2, N))
def put(b, y, t, g=1.0, pan=0.0):
    i = int(t * SR); s = max(0, -i); i = max(0, i); j = min(N, i + len(y) - s)
    if j <= i: return
    a = (pan + 1) * np.pi / 4; seg = y[s:s + j - i] * g; b[0, i:j] += seg * np.cos(a) * 1.414; b[1, i:j] += seg * np.sin(a) * 1.414
def T(d): return np.arange(int(d * SR)) / SR
def filt(y, lo=None, hi=None, o=2):
    if lo and hi: s = butter(o, [lo, hi], "band", fs=SR, output="sos")
    elif lo: s = butter(o, lo, "high", fs=SR, output="sos")
    else: s = butter(o, hi, "low", fs=SR, output="sos")
    return sosfilt(s, y)
def noise(d): return rng.standard_normal(int(d * SR))
def fade(y, a, r):
    y = y.copy(); a = min(len(y), int(a * SR)); r = min(len(y), int(r * SR))
    if a: y[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    if r: y[-r:] *= np.cos(np.linspace(0, np.pi / 2, r)) ** 2
    return y
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def curve(p): return np.interp(np.arange(N) / SR, [a for a, _ in p], [b for _, b in p])

# film time of a voice second
W = lambda o: LEAD + o + sum(d for t, d in PAUSES if o > t)
RW0, RW1 = W(6.7) + 1.2, W(9.7) + .05
# ---------- music: E minor to G major, 84 BPM (a train rolls at this pace) ----------
BEAT = 60 / 84; BAR = 4 * BEAT; pad, bell, bass, drum, arp = bus(), bus(), bus(), bus(), bus()
def padnote(m, d):
    t = T(d); y = np.zeros(len(t))
    for det in (-0.0035, 0.0, 0.004):
        for k in range(1, 9): y += np.sin(2 * np.pi * hz(m) * k * (1 + det) * t + rng.random() * 6) / k ** 1.55
    return fade(y, 1.1, 1.3)
def gong(m, d=2.6, br=1.0): # bronze kettle: inharmonic partials, a nod to the gamelan of Terengganu
    t = T(d); f = hz(m); y = np.zeros(len(t))
    for r, a, q in ((1, 1, 1.7), (2.01, .5, 2.6), (2.74, .33 * br, 4.2), (3.9, .2 * br, 6), (5.3, .12 * br, 9)): y += a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * q)
    return y * np.minimum(1, t / 0.003)
def pluck(m, d=0.5):
    t = T(d); return sum(np.sin(2 * np.pi * hz(m) * k * t) / k ** 1.3 * np.exp(-t * (6 + 3 * k)) for k in range(1, 6)) * np.minimum(1, t / 0.003)
def taiko(f=46, d=1.3, n=0.5):
    t = T(d); y = np.sin(2 * np.pi * (f * t + 2.4 * (1 - np.exp(-t * 22)))) * np.exp(-t * 4.2); k = int(0.06 * SR); y[:k] += filt(noise(0.06), None, 1800)[:k] * np.linspace(n, 0, k) * 2; return y
# chapters: energy of each layer
A = lambda t: next(v for e, v in [(RW0, "hook"), (18.2, "calm"), (22.0, "calm"), (32.0, "build"), (38.2, "warm"), (45.6, "open"), (52.3, "sad"), (58.3, "then"), (61.6, "calm"), (70.4, "open"), (999, "end")] if t < e)
LV = dict(hook=(.8, .55, .7, .75, .5), calm=(.8, .8, .15, .12, 0), build=(.95, .7, .95, .95, .75), warm=(.9, 1, .6, .4, .6), open=(1.05, 1, 1, 1, .9), sad=(1, .7, .1, .05, 0), then=(1.05, .5, .5, .5, .1), end=(1.05, 1.1, .5, .4, .4))
CH = [(40, [59, 64, 67]), (48, [60, 64, 67]), (43, [59, 62, 67]), (50, [57, 62, 66])]; MEL = [[76, None, 79, 78], [76, None, 74, 72], [74, None, 79, 83], [81, 78, None, 74]]
LAND = W(52.53); START = LAND - 26 * BAR # a bar line falls exactly on "Lepas 55 tahun"
START -= np.ceil(START / BAR) * BAR if START > 0 else 0
b = 0
while START + b * BAR < DUR:
    t0 = START + b * BAR; c = (b - round((LAND - START) / BAR) + 2) % 4; root, tri = CH[c]; a = LV[A(max(0, t0 + .05))]
    for i, m in enumerate(tri + [tri[0] + 12]): put(pad, padnote(m, BAR + 1.1), t0, .036 * a[0], (-.6, .2, .6, -.2)[i])
    put(pad, padnote(root - 12, BAR + .8), t0, .055 * a[0])
    for i in range(4):
        t = t0 + i * BEAT; a = LV[A(max(0, t))]
        if MEL[c][i] and a[1]: put(bell, gong(MEL[c][i] - (12 if b % 2 else 0)), t, .085 * a[1], (-.4, 0, .4, .1)[i])
        if a[3] and i in (0, 2): put(drum, taiko(50 if i == 0 else 60), t, .34 * a[3] * (1 if i == 0 else .6))
        if a[3] > .7: put(drum, taiko(82, .5, .9), t + BEAT * .75, .1 * a[3], .35)
        for h in range(2):
            if a[2]:
                tt = T(BEAT / 2 * .95); y = sum(np.sin(2 * np.pi * hz(root - 12 + (12 if (i * 2 + h) % 8 == 7 else 0)) * k * tt) / k for k in range(1, 6)) * np.exp(-tt * 6); put(bass, fade(y, .004, .03), t + h * BEAT / 2, .13 * a[2])
            if a[3] >= .5: put(drum, filt(noise(.05), 6500) * np.exp(-T(.05) * 80), t + h * BEAT / 2, .045 * a[3], .3 if h else -.3)
        for s in range(4):
            if a[4]: put(arp, pluck(tri[(0, 1, 2, 1, 2, 0, 1, 2)[(i * 4 + s) % 8]] + (24 if s % 4 == 2 else 12)), t + s * BEAT / 4, .052 * a[4], np.sin(i * 4 + s) * .7)
    b += 1
music = pad + bell + bass + drum + arp
music *= curve([(0, 0), (.2, .7), (3.8, .7), (4.3, .25), (4.6, .95), (RW0 - .2, .95), (RW0, .3), (RW1 - .1, .25), (RW1 + .1, .8), (31, 1.05), (32.6, .8), (38.2, .95), (45, 1.05), (46, .8), (50.4, .75), (52.2, .5), (56.6, .8), (58.4, .9), (61, .7), (LAND - .1, .55), (LAND + .05, 1.15), (69, 1.05), (70.4, 1), (DUR - 1.4, .7), (DUR, 0)])

# ---------- effects ----------
fx, amb = bus(), bus()
def whoosh(d=.7, lo=300, hi=3500, pk=.55):
    y = noise(d); t = np.linspace(0, 1, len(y)); lowp = filt(y, lo, hi * .35); high = filt(y, hi * .3, hi); e = np.where(t < pk, (t / pk) ** 2.2, ((1 - t) / (1 - pk)) ** 1.8); return (lowp * (1 - t * .5) + high * t) * e
def boom(d=2.4, f=36): t = T(d); return np.sin(2 * np.pi * (f * t + 3.2 * (1 - np.exp(-t * 9)))) * np.exp(-t * 1.9) * np.minimum(1, t / .003)
def hit(d=1.6): y = boom(d, 42); n = noise(.25) * np.exp(-T(.25) * 24); y[:len(n)] += filt(n, 150, 5000) * .7; return y
def clang(f=310, d=1.3): t = T(d); return sum(a * np.sin(2 * np.pi * f * r * t + r) * np.exp(-t * q) for r, a, q in ((1, 1, 5), (1.52, .8, 6), (2.31, .6, 8), (3.17, .45, 11), (4.6, .3, 16))) * np.minimum(1, t / .001)
def pile(): y = np.zeros(int(1.2 * SR)); k = filt(noise(.09) * np.exp(-T(.09) * 50), 200, 4500); y[:len(k)] += k * 1.3; c = clang(240 + rng.random() * 40, 1.0) * .38; y[:len(c)] += c; h = boom(1.0, 55) * .8; y[:len(h)] += h; return y
def tick(f=2300): t = T(.03); return np.sin(2 * np.pi * f * t) * np.exp(-t * 190)
def horn(d=2.6, f=98): t = T(d); y = sum(np.sin(2 * np.pi * f * k * m * t + k) / k ** .9 for k in range(1, 9) for m in (1, 1.26)); return fade(filt(y, None, 1300), .22, .7)
def motor(d): t = T(d); w = 1 + .012 * np.sin(2 * np.pi * .9 * t); y = sum(np.sin(2 * np.pi * np.cumsum(f * w) / SR) * a for f, a in ((58, 1), (116, .6), (174, .35), (418, .14), (836, .06))); return fade(y + filt(noise(d), 300, 1500) * .35, .7, .6)
def bird(f0=2300, k=3): # small forest whistles
    y = np.zeros(int(.9 * SR))
    for i in range(k): d = .13; t = T(d); f = f0 * (1 + .18 * np.sin(np.pi * t / d + i)) * (1 - .06 * i); n = fade(np.sin(2 * np.pi * np.cumsum(f) / SR), .02, .06); o = int(i * .2 * SR); y[o:o + len(n)] += n
    return y
def rocks(d=1.6): # a load of stone tipped out
    y = np.zeros(int(d * SR))
    for i in range(42): p = filt(noise(.06) * np.exp(-T(.06) * 60), 150, 1200 + 1500 * rng.random()); o = int((rng.random() ** 1.4) * (d - .1) * SR); y[o:o + len(p)] += p * rng.uniform(.3, 1)
    return y
def chime(f=880, d=1.6): t = T(d); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * q) for r, a, q in ((1, 1, 3), (2.76, .4, 6), (5.4, .2, 10))) * np.minimum(1, t / .002)
def whistle(d=1.6, f=520): # three-note steam whistle: breath plus slightly drifting reeds
    t = T(d); rise = 1 - .16 * np.exp(-t * 9) - .05 * np.clip((t - d + .3) / .3, 0, 1); y = sum(a * np.sin(2 * np.pi * np.cumsum(f * m * k * rise * (1 + .004 * np.sin(2 * np.pi * 5.3 * t + m))) / SR) / k ** 1.5 for m, a in ((1, 1), (1.26, .8), (1.5, .7)) for k in (1, 2, 3)); return fade(y * (1 + .12 * filt(noise(d), None, 60) * 8) + filt(noise(d), 900, 5200) * .55, .06, .3)
def chuff(g=1.0, dur=.2): t = T(dur); n = filt(noise(dur), 110, 2300) * np.exp(-t * 17) * np.minimum(1, t / .006); return (n + .6 * np.sin(2 * np.pi * 62 * t) * np.exp(-t * 22)) * g
def engine(b, t0, t1, v, g=.4, pan=0.0, lv=lambda t: 1): # four beats per turn of the wheels, the first one stronger
    t, k = t0, 0
    while t < t1:
        s = max(v(t), .01); per = max(2.95 / s / 2, .11)
        if s > .35: put(b, chuff(1 if k % 4 == 0 else .72 + .12 * rng.random(), min(.34, .16 + per * .35)), t, g * lv(t), pan if np.isscalar(pan) else 0)
        t += per if s > .35 else .1; k += 1
def joints(b, t0, t1, v, g=.12, pan=.2): # wheels over the rail joints: click-clack, click-clack
    t = t0
    while t < t1:
        s = max(v(t), .3)
        for o, a in ((0, 1), (1.05 / s, .8)):
            c = filt(noise(.07) * np.exp(-T(.07) * 60), 180, 3200) + .5 * clang(420 + 30 * rng.random(), .07); put(b, c, t + min(o, .4), g * a, pan)
        t += 7.5 / s
def hiss(d=1.6): return fade(filt(noise(d), 1700, 9500), .05, d * .7)
def hammer(f=640): c = clang(f + rng.random() * 90, .7); n = filt(noise(.03), 800, 7000) * np.linspace(1, 0, int(.03 * SR)); c[:len(n)] += n * .8; return c
def pickaxe(): y = filt(noise(.12) * np.exp(-T(.12) * 42), 160, 2400); c = clang(900 + rng.random() * 300, .12) * .18; return y + c
def cluck(): 
    y = np.zeros(int(.5 * SR))
    for i in range(3): d = .07 + .05 * (i == 2); t = T(d); p = sum(np.sin(2 * np.pi * np.cumsum((430 + 260 * np.sin(np.pi * t / d)) * k) / SR) / k for k in (1, 2, 3, 4)); o = int(i * .14 * SR); y[o:o + len(p)] += fade(p, .01, .03)
    return y
def prop(d, f=78): t = T(d); u = t / d; ph = np.cumsum(f * (1.12 - .2 * u)) / SR; y = sum(np.sin(2 * np.pi * ph * k * m + k) / k ** .75 for k in range(1, 12) for m in (1, 1.013)); return fade(filt(y + filt(noise(d), 120, 1600) * 1.4, 50, 2600) * np.exp(-((u - .42) / .26) ** 2), .3, .8)
def diesel(d, f=27): t = T(d); ph = np.cumsum(f * (1 + .03 * np.sin(2 * np.pi * .4 * t))) / SR; y = np.sign(np.sin(2 * np.pi * ph)) * .5 + sum(np.sin(2 * np.pi * ph * k) / k for k in range(1, 10)); return fade(filt(y + filt(noise(d), 60, 900) * 1.2, 45, 1100), .8, 1)
def electric(d): t = T(d); u = t / d; f = 340 + 190 * np.exp(-((u - .3) / .3) ** 2); y = sum(np.sin(2 * np.pi * np.cumsum(f * k) / SR) / k ** 1.4 for k in (1, 2, 3.02, 5)) * .22 + filt(noise(d), 180, 5200); return fade(y * np.exp(-((u - .28) / .22) ** 2), .2, 1)
def count(t, d, n=16):
    for i in range(n): put(fx, tick(1900 + 40 * i), t + d * (1 - (1 - i / n) ** .4), .05, .1)
tt0 = T(DUR); swell = lambda f, p=0: .5 + .5 * np.sin(2 * np.pi * f * tt0 + p)
def bed(lo, hi, g, pts, mod=None):
    for ch in (0, 1): y = filt(noise(DUR), lo, hi)[:N]; amb[ch] += y * (mod if mod is not None else 1) * curve(pts) * g
# ---- places: forest, river, sea, wind, evening insects ----
cic = 1 + .6 * np.sin(2 * np.pi * 31 * tt0)
bed(3600, 6800, .0085, [(0, .5), (8.4, .5), (9.1, 0), (17.2, 0), (18, .9), (22, .9), (25, .2), (26, 0), (32.4, 0), (33, .6), (37.4, .6), (38.2, .2), (40, .5), (46, .3), (50, .2), (57, .3), (58.4, 1), (60.2, 1), (60.6, 0), (61.6, 0), (62.2, .7), (DUR, .4)], cic * (.7 + .3 * swell(.21)))
bed(4300, 5200, .012, [(0, 0), (39.6, 0), (40.4, 1), (45.6, .6), (46.3, 0), (50, 0), (50.5, .9), (52, 1), (52.6, 0), (DUR, 0)], .4 + .6 * (np.sin(2 * np.pi * 14 * tt0) > 0))
bed(160, 1100, .05, [(0, 0), (18.2, 0), (18.9, 1), (21.7, 1), (22.3, 0), (DUR, 0)], 1 + .5 * swell(.31) * swell(.47, 1))
bed(120, 900, .085, [(0, 0), (27, 0), (27.9, 1), (29.6, .9), (30.4, 0), (DUR, 0)], .4 + .9 * swell(.24))
bed(150, 480, .055, [(0, .15), (10.6, .2), (11.2, 1), (12, .8), (16.6, .7), (17.5, 1.2), (18.4, .2), (24.6, .3), (26, 1.2), (28, .4), (30.4, 1.1), (32.4, .1), (37.5, .4), (38.4, .1), (45.4, .5), (46, .8), (50, .8), (56.6, 1), (58, 1.3), (59, .2), (62, .2), (DUR, .2)])
bed(38, 230, .16, [(0, 0), (9, 0), (9.25, 1), (10.15, 1), (10.35, 0), (60.3, 0), (60.6, 1), (61.4, 1), (61.7, 0), (DUR, 0)])
for t, p, f in ((.5, -.6, 2300), (7.6, .6, 2100), (18.4, .4, 1900), (20.9, -.5, 2500), (22.6, .3, 2700), (33.2, -.7, 2300), (36.6, .6, 2100), (58.8, -.5, 2400), (59.8, .5, 2000), (62.5, .4, 2600), (70.9, -.5, 2200), (71.9, .5, 2500)): put(amb, bird(f, 2 + int(f) % 3), t, .03, p)
# ---- 1. the train leaves the tunnel ----
hall = np.stack([filt(noise(1.5), 90, 2600) * np.exp(-T(1.5) * 3.4) for _ in (0, 1)]); hall /= np.sqrt((hall ** 2).sum(1, keepdims=True)); tr = bus(); v0 = lambda t: 10.4
near = lambda t: np.interp(t, [0, .8, 2.6, 4, 6, 8.2], [.45, .7, 1, .85, .5, .3]); engine(tr, -.05, RW0, v0, .62, -.1, near); joints(tr, 1.4, RW0, v0, .17, .25)
tun = np.stack([fftconvolve(tr[c], hall[c])[:N] for c in (0, 1)]) * curve([(0, 1), (1.2, .8), (2.4, .15), (3, 0), (DUR, 0)]); fx += tr * curve([(0, .55), (1.4, .8), (2.4, 1), (4.2, 1), (4.8, .6), (RW0, .45), (DUR, .45)]) + tun * .9
fx += np.stack([filt(noise(DUR), 60, 420)[:N] for _ in (0, 1)]) * curve([(0, .5), (2.4, 1), (4.2, .8), (RW0, .3), (RW0 + .05, 0), (DUR, 0)]) * .12
put(fx, whistle(1.15), .22, .085, -.1); put(fx, whistle(.5, 520), 1.55, .05, 0); put(fx, hiss(1.8), 2.3, .07, .35)
put(fx, whoosh(.6), 4.2, .45); put(fx, hit(2.2), 4.7, .85)
for i in range(26): put(fx, filt(noise(.035), 900 + rng.random() * 3000, 9000) * np.exp(-T(.035) * 40), 7.8 + i * .025 + rng.random() * .012, .3 * (1 - i / 40), rng.uniform(-.9, .9))
rd = RW1 - RW0; rw = T(rd); sp = np.interp(rw, [0, .7, rd - .8, rd], [.3, 1, 1, .2]); put(fx, fade(np.sin(2 * np.pi * np.cumsum(300 + 1100 * sp + 260 * np.sin(2 * np.pi * np.cumsum(5 + 16 * sp) / SR)) / SR) * .3 + filt(noise(rd)[:len(rw)], 700, 5200) * sp * .5, .25, .3), RW0, .1)
i0, i1 = int(.6 * SR), int(3.0 * SR); put(fx, fade(tr[0, i0:i1][::-1], .05, .4), RW0 - .05, .55); put(fx, boom(3.0, 40)[::-1], RW0, .5); put(fx, hit(2.4), RW1, .55)
# ---- 2. 1927: picks on the red hill ----
for i in range(46): t = 12.2 + i * .096 + rng.random() * .07; put(fx, pickaxe(), t, .22 * rng.uniform(.4, 1) * np.interp(t, [12.2, 13.4, 16, 16.6], [.4, 1, 1, .2]), rng.uniform(-.8, .8))
put(fx, rocks(1.3), 13.7, .2, .5); put(fx, rocks(1.2), 15.2, .18, -.5); put(fx, whoosh(1.6, 150, 2600, .6), 16.35, .4)
# ---- 3. the boat on the sand ----
for t in (19.0, 20.2, 21.3): y = filt(noise(.9), 140, 700) * np.hanning(int(.9 * SR)); put(fx, y, t, .14, .2); put(fx, filt(noise(.5) * np.hanning(int(.5 * SR)), 300, 2400), t + .4, .1, -.2)
# ---- 4. rails, rock, sea ----
put(fx, whoosh(1.0, 200, 2800), 21.7, .35)
for i in range(16): put(fx, hammer(560 if i % 2 else 700), 22.55 + i * .115 + rng.random() * .02, .13, -.5 if i % 2 else .5)
put(fx, hit(2.8), 23.72, .95); put(fx, filt(noise(2.2) * np.exp(-T(2.2) * 2.4), 60, 1500), 23.72, .6); put(fx, rocks(1.8), 23.9, .45, .2); put(fx, hit(1.2), 24.35, .4)
put(fx, whoosh(3.0, 250, 3200, .55), 24.7, .4); put(fx, chime(660, 2), 24.65, .04)
put(fx, horn(2.3), 28.0, .13, .1); put(fx, rocks(2.0), 27.9, .16, -.2)
y = whoosh(2.2, 250, 3000, .5); put(fx, y, 30.3, .35)
for i in range(13): put(fx, chime([659, 784, 988, 1175][i % 4] * (1 if i < 8 else 2), .9), 29.95 + i * .125, .035, -.6 + i * .1)
# ---- 5. the free ride ----
vk = lambda t: 17 if t < 31.6 else 38 * 1.9 / 3.9 * max(1 - (t - 31.6) / 3.9, 0) ** .9; engine(fx, 32.3, 35.5, vk, .5, .2); joints(fx, 32.5, 35.2, vk, .16, .3); put(fx, whistle(.8), 32.45, .06, .2); put(fx, hiss(2.0), 35.3, .08, .3); put(fx, filt(noise(1.1), 1900, 4200) * np.hanning(int(1.1 * SR)), 34.5, .07, .2)
for t, p in ((33.6, -.5), (35.0, -.2), (36.2, -.6), (37.0, .1)): put(fx, cluck(), t, .035, p)
put(fx, whoosh(1.2, 150, 2600, .5), 37.4, .38)
# ---- 6. the town ----
engine(fx, 38.7, 40.2, lambda t: 2.6, .16, .3); put(fx, hiss(1.5), 38.9, .05, .3); put(fx, hit(2), W(33.48), .5)
for i in range(18): put(fx, tick(1500 + 90 * (i % 7)), 39.95 + i * .075 + rng.random() * .03, .07, rng.uniform(-.8, .8))
put(fx, prop(3.9), 41.75, .2, .1)
# ---- 7. the mine runs dry ----
put(fx, whoosh(1.3, 120, 1500, .5), 45.3, .35); put(amb, diesel(4.6), 45.9, .075, .15); put(fx, boom(3, 34), W(39.43), .4); put(fx, hit(2.4), W(43.7), .55)
for i in range(22): put(fx, filt(noise(.025), 700, 5000) * np.linspace(1, 0, int(.025 * SR)), 50.35 + i * .08 + rng.random() * .03, .16 * (1 - i / 34), rng.uniform(-.8, .8))
put(fx, boom(2.6, 30), 52.1, .5)
for i in range(70): put(fx, filt(noise(.07) * np.exp(-T(.07) * 45), 220, 2600), 52.3 + rng.random() * 2.7, .06, rng.uniform(-.8, .8))
for t, f in ((54.95, 300), (55.35, 360), (55.75, 280), (56.1, 330)): put(fx, clang(f, 1.6), t, .17, rng.uniform(-.4, .4)); put(fx, filt(noise(.5), 400, 3200) * np.hanning(int(.5 * SR)), t - .2, .1)
# ---- 8. forest, tunnel, today ----
put(fx, whoosh(2.2, 150, 2600, .6), 56.4, .45); put(fx, boom(2.0, 40)[::-1], 56.6, .3)
for t in (59.0, 59.45, 59.9, 60.35, 60.8, 61.2): put(fx, filt(noise(.1) * np.exp(-T(.1) * 32), 160, 1500), t, .12)
put(fx, whoosh(1.4, 200, 4000, .8), 61.0, .4); put(fx, boom(1.8, 40)[::-1], LAND - 1.8, .35); put(fx, hit(3), LAND, .95)
put(fx, electric(4.6), 64.3, .34, .1)
for i in range(12): put(fx, filt(noise(.06) * np.exp(-T(.06) * 60), 150, 1500), 65.3 + i * .19, .16, .1)
gh = bus(); engine(gh, W(56.4), DUR - 1.2, lambda t: 9 * np.exp(-(t - W(56.4)) / 9) + 2.2, .3, -.3); put(gh, whistle(1.7, 494), W(56.4) + .15, .1, -.35); put(gh, whistle(1.5, 494), 70.15, .07, -.3); fx += .45 * gh + .75 * np.stack([fftconvolve(gh[c], hall[c])[:N] for c in (0, 1)]) # the old engine, far away
put(fx, hit(2.6), 69.5, .4)
for v, d, n in ((22.7, 1, 16), (26.8, .7, 13), (46.02, 1, 18), (52.7, .9, 16)): count(W(v), d, n)

# ---------- space: one soft hall ----------
ir = np.stack([filt(noise(2.4), 200, 5200) * np.exp(-T(2.4) * 2.6) for _ in range(2)]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
wet = lambda x: np.stack([fftconvolve(x[c], ir[c])[:N] for c in (0, 1)])
music = music + .3 * wet(pad + bell * 1.6 + arp + drum * .4) * (np.abs(curve([(0, 1), (DUR - 2, 1), (DUR, 0)]))); fx = fx + .16 * wet(fx)
# ---------- voice: only silence is added, never stretched ----------
with wave.open(f"{R}/assets/voiceover.wav") as f: v = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(float) / 32768; vr = f.getframerate(); assert f.getnchannels() == 1
v = resample_poly(v, SR, vr); v = filt(v, 75); v = v + .22 * filt(v, 3000); parts, last = [np.zeros(int(LEAD * SR))], 0
for t, d in PAUSES: i = int(t * SR); parts += [fade(v[last:i], .004, .004), np.zeros(int(d * SR))]; last = i
vo = np.concatenate(parts + [fade(v[last:], .004, .03)]); vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
env = np.sqrt(fftconvolve(vo ** 2, np.ones(int(.03 * SR)) / (.03 * SR), "same").clip(0)); g = np.where(env > .12, (.12 / env.clip(1e-6)) ** .35, 1); vo *= fftconvolve(g, np.ones(480) / 480, "same") # gentle compression
sp = np.sqrt((vo ** 2)[env > .02].mean()); vo *= .135 / sp
k = np.ones(int(.28 * SR)) / int(.28 * SR); talk = fftconvolve((env > .012).astype(float), k, "same").clip(0, 1); duck = 1 - .52 * talk; duckfx = 1 - .3 * talk
music *= .085 / np.sqrt((music ** 2).mean()); mix = music * duck + (fx * .5 + amb) * duckfx + vo
mix = np.stack([filt(m, 28) for m in mix]);
raw = f"{R}/renders/raw.wav"
def save(p, y):
    with wave.open(p, "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(y, -1, 1).T * 32767).astype("<i2").tobytes())
def lufs(p): return [float(re.findall(k, subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1]) for k in (r"I:\s+(-?[\d.]+) LUFS", r"Peak:\s+(-?[\d.]+) dBFS")]
peak = np.abs(mix).max(); save(raw, mix / peak * .9); L = lufs(raw)[0]; gain = 10 ** ((-14 - L) / 20) * .9 / peak
for _ in range(3): # set level, then a soft limiter; repeat until the loudness lands on -14
    y = mix * gain; pk = np.maximum(np.abs(y[0]), np.abs(y[1])); from scipy.ndimage import maximum_filter1d as mx, uniform_filter1d as uf; G = np.minimum(1, .8 / mx(pk, 481).clip(1e-6)); y = y * uf(G, 481); save(f"{R}/renders/mix.wav", y); L, P = lufs(f"{R}/renders/mix.wav"); print("LUFS", L, "peak", P); gain *= 10 ** ((-14 - L) / 20)
for n, y in (("music", music * duck), ("fx", (fx * .5 + amb) * duckfx), ("voice", np.stack([vo, vo]))): r = [20 * np.log10(np.sqrt((y[:, int(t * SR):int((t + 5) * SR)] ** 2).mean()) + 1e-9) for t in range(0, int(DUR) - 4, 5)]; print(n.ljust(6), " ".join(f"{x:4.0f}" for x in r))

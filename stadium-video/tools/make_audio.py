#!/usr/bin/env python3
"""Music, sound effects and final mix for the Gong Badak stadium film. Everything is synthesised here (no samples, no copyright);
only the voice is a recording. Output: renders/mix.wav (48 kHz stereo). All times are film seconds."""
import os, re, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(f"{R}/renders", exist_ok=True)
js = open(f"{R}/assets/timing.js").read(); LEAD = float(re.search(r"LEAD = ([\d.]+)", js)[1])
PAUSES = [tuple(map(float, x)) for x in re.findall(r"\[([\d.]+), ([\d.]+)\]", re.search(r"PAUSES = \[(.*?)\];", js)[1])]; DUR = round(LEAD + 80.84 + sum(d for _, d in PAUSES) + 3.2, 1)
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
RW0, RW1 = W(8.4) + 1.2, W(9.75); F1, F2, F3 = W(2.75), W(29.4), W(62.3); NIGHT = W(72.25)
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
def whoosh(d=.7, lo=300, hi=3500, pk=.55):
    y = noise(d); t = np.linspace(0, 1, len(y)); lowp = filt(y, lo, hi * .35); high = filt(y, hi * .3, hi); e = np.where(t < pk, (t / pk) ** 2.2, ((1 - t) / (1 - pk)) ** 1.8); return (lowp * (1 - t * .5) + high * t) * e
def boom(d=2.4, f=36): t = T(d); return np.sin(2 * np.pi * (f * t + 3.2 * (1 - np.exp(-t * 9)))) * np.exp(-t * 1.9) * np.minimum(1, t / .003)
def hit(d=1.6): y = boom(d, 42); n = noise(.25) * np.exp(-T(.25) * 24); y[:len(n)] += filt(n, 150, 5000) * .7; return y
def clang(f=310, d=1.3): t = T(d); return sum(a * np.sin(2 * np.pi * f * r * t + r) * np.exp(-t * q) for r, a, q in ((1, 1, 5), (1.52, .8, 6), (2.31, .6, 8), (3.17, .45, 11), (4.6, .3, 16))) * np.minimum(1, t / .001)
def tick(f=2300): t = T(.03); return np.sin(2 * np.pi * f * t) * np.exp(-t * 190)
def bird(f0=2300, k=3): # small forest whistles
    y = np.zeros(int(.9 * SR))
    for i in range(k): d = .13; t = T(d); f = f0 * (1 + .18 * np.sin(np.pi * t / d + i)) * (1 - .06 * i); n = fade(np.sin(2 * np.pi * np.cumsum(f) / SR), .02, .06); o = int(i * .2 * SR); y[o:o + len(n)] += n
    return y
def rocks(d=1.6): # a load of stone tipped out
    y = np.zeros(int(d * SR))
    for i in range(42): p = filt(noise(.06) * np.exp(-T(.06) * 60), 150, 1200 + 1500 * rng.random()); o = int((rng.random() ** 1.4) * (d - .1) * SR); y[o:o + len(p)] += p * rng.uniform(.3, 1)
    return y
def chime(f=880, d=1.6): t = T(d); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * q) for r, a, q in ((1, 1, 3), (2.76, .4, 6), (5.4, .2, 10))) * np.minimum(1, t / .002)
def hammer(f=640): c = clang(f + rng.random() * 90, .7); n = filt(noise(.03), 800, 7000) * np.linspace(1, 0, int(.03 * SR)); c[:len(n)] += n * .8; return c
def hiss(d=1.6): return fade(filt(noise(d), 1700, 9500), .05, d * .7)
# ---------- music: D minor / F major, near 98 BPM; a bar line falls on the rewind's end and on "Tapi stadium tu masih hidup" ----------
BAR = (NIGHT - RW1) / 27; BEAT = BAR / 4; pad, bell, bass, drum, arp = bus(), bus(), bus(), bus(), bus()
A = lambda t: next(v for e, v in [(F1, "calm"), (RW0, "hook"), (RW1, "none"), (16.6, "build"), (22.6, "open"), (28.4, "warm"), (F2, "wait"), (39.6, "fall"), (43.9, "calm"), (45.2, "ask"), (58.0, "probe"), (65.2, "ask"), (F3, "probe"), (73.4, "fall"), (NIGHT, "sad"), (W(75.6), "open"), (87.0, "probe"), (999, "end")] if t < e)
LV = dict(none=(0, 0, 0, 0, 0), calm=(.8, .7, .1, .05, 0), hook=(.9, .2, .8, .9, .4), build=(.9, .7, .8, .85, .7), open=(1.05, 1, 1, 1, .9), warm=(.9, .9, .5, .3, .5), wait=(.55, .2, 0, 0, 0), fall=(.6, 0, .1, .2, 0), ask=(.9, .5, .4, .25, .25), probe=(.85, .35, .95, .7, .8), sad=(1, .7, .15, .05, .1), end=(1.1, 1, .2, .1, .2))
CH = [(38, [57, 62, 65]), (46 - 12, [58, 62, 65]), (41, [57, 60, 65]), (36, [55, 60, 64])]; MEL = [[74, None, 77, 76], [74, None, 72, 70], [72, None, 77, 81], [79, 76, None, 72]]
b = -int(np.ceil(RW1 / BAR)) - 1
while RW1 + b * BAR < DUR:
    t0 = RW1 + b * BAR; c = b % 4; root, tri = CH[c]; a = LV[A(max(0, t0 + .05))]
    if a[0]:
        for i, m in enumerate(tri + [tri[0] + 12]): put(pad, padnote(m, BAR + 1.1), t0, .036 * a[0], (-.6, .2, .6, -.2)[i])
        put(pad, padnote(root, BAR + .8), t0, .055 * a[0])
    for i in range(4):
        t = t0 + i * BEAT; a = LV[A(max(0, t))]
        if MEL[c][i] and a[1]: put(bell, gong(MEL[c][i] - (12 if b % 2 else 0)), t, .08 * a[1], (-.4, 0, .4, .1)[i])
        if a[3] and i in (0, 2): put(drum, taiko(48 if i == 0 else 58), t, .36 * a[3] * (1 if i == 0 else .6))
        if a[3] > .7: put(drum, taiko(82, .5, .9), t + BEAT * .75, .1 * a[3], .35)
        for h in range(2):
            if a[2]:
                tt = T(BEAT / 2 * .95); y = sum(np.sin(2 * np.pi * hz(root + (12 if (i * 2 + h) % 8 == 7 else 0)) * k * tt) / k for k in range(1, 6)) * np.exp(-tt * 6); put(bass, fade(y, .004, .03), t + h * BEAT / 2, .13 * a[2])
            if a[3] >= .5: put(drum, filt(noise(.05), 6500) * np.exp(-T(.05) * 80), t + h * BEAT / 2, .04 * a[3], .3 if h else -.3)
        for s in range(4):
            if a[4]: put(arp, pluck(tri[(0, 1, 2, 1, 2, 0, 1, 2)[(i * 4 + s) % 8]] + (24 if s % 4 == 2 else 12)), t + s * BEAT / 4, .05 * a[4], np.sin(i * 4 + s) * .7)
    b += 1
music = pad + bell + bass + drum + arp
music *= curve([(0, 0), (.25, .7), (F1 - .1, .75), (F1 + .1, .45), (7.6, .6), (8.7, 1), (RW0 - .2, 1), (RW0, .25), (RW1 - .1, .2), (RW1 + .05, .95), (18.5, 1.05), (22.5, 1.1), (28.2, .8), (29.2, .5), (F2 - .4, .35), (F2, .12), (38, .2), (40, .55), (44, .7), (46, .9), (57.8, 1), (59, .8), (65.2, .9), (F3 - .1, .9), (F3 + .1, .15), (71, .3), (73.5, .75), (NIGHT - .1, .6), (NIGHT + .05, 1.15), (81.8, 1.1), (84, .9), (87.0, .95), (87.3, .35), (88.2, 1.0), (DUR - 1.4, .7), (DUR, 0)])

# ---------- effects ----------
fx, amb = bus(), bus(); tt0 = T(DUR); swell = lambda f, p=0: .5 + .5 * np.sin(2 * np.pi * f * tt0 + p)
def bed(lo, hi, g, pts, mod=None, b=None):
    for ch in (0, 1): y = filt(noise(DUR), lo, hi)[:N]; (amb if b is None else b)[ch] += y * (mod if mod is not None else 1) * curve(pts) * g
def groan(d, f=95, dens=(26, 60), seed=1): # steel under load: stick-slip pulses ringing through beam modes
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n); t = 0
    while t < d - .01:
        u = t / d; x[int(t * SR)] = r.uniform(.4, 1); t += 1 / (dens[0] + (dens[1] - dens[0]) * (.5 + .5 * np.sin(2 * np.pi * (u * 1.7 + seed)))) * r.uniform(.8, 1.25)
    k = T(.5); ir = sum(a * np.sin(2 * np.pi * f * m * k + m) * np.exp(-k * q) for m, a, q in ((1, 1, 7), (1.83, .8, 8), (2.76, .7, 9), (4.13, .5, 11), (5.9, .35, 14), (8.7, .22, 18))); y = fftconvolve(x, ir)[:n]; return fade(y / np.abs(y).max(), d * .25, d * .45)
def crack(): # one member lets go
    y = np.zeros(int(.9 * SR)); n = filt(noise(.05) * np.exp(-T(.05) * 90), 500, 9000); y[:len(n)] += n * 1.5; c = clang(180 + rng.random() * 420, .9) * .5; y[:len(c)] += c; return y
def crash(d=3.4, dens=150): # sheet metal and tubes piling up
    y = filt(noise(d), 35, 260) * 1.5; t = np.linspace(0, 1, len(y)); e = np.minimum(1, t / .16) * np.exp(-((t - .16).clip(0)) * 4.2); y *= e
    for i in range(int(dens * d / 3)):
        o = d * (.05 + .8 * rng.beta(1.6, 3.2)); g = np.interp(o / d, t, e); c = clang(140 + 900 * rng.random() ** 1.8, .35 + .5 * rng.random()) * .4 if rng.random() < .55 else filt(noise(.14) * np.exp(-T(.14) * 26), 300, 5200) * .8; i0 = int(o * SR); c = c[:len(y) - i0]; y[i0:i0 + len(c)] += c * g * rng.uniform(.2, 1)
    return fade(y, .01, d * .3)
def glass(d=1.1):
    y = np.zeros(int(d * SR))
    for i in range(46): c = sum(np.sin(2 * np.pi * f * T(.16)) * np.exp(-T(.16) * 40) for f in rng.uniform(2600, 9000, 2)); o = int((rng.random() ** 2.2) * (d - .2) * SR); y[o:o + len(c)] += c * rng.uniform(.1, .5)
    n = filt(noise(.12) * np.exp(-T(.12) * 30), 2500, 12000); y[:len(n)] += n * 1.2; return y
def crowd(d, seed, bright=1.0): # many voices: vowels from filtered buzz, never words
    r = np.random.default_rng(seed); n = int(d * SR); y = np.zeros(n); t = T(d)
    for i in range(34): f = r.uniform(130, 330) * (1 + .05 * np.sin(2 * np.pi * r.uniform(.2, .9) * t + r.random() * 6)); ph = np.cumsum(f) / SR; y += (2 * ((ph + r.random()) % 1) - 1) * (.4 + .6 * np.sin(2 * np.pi * r.uniform(.12, .5) * t + r.random() * 6).clip(0))
    y = filt(y, 480, 950) + .7 * bright * filt(y, 1050, 1500) + .35 * bright * filt(y, 2300, 3000); return y / np.std(y) + .9 * (lambda q: q / np.std(q))(filt(r.standard_normal(n), 500, 3200))
def clapbed(d, rate=170): # clapping hands
    y = np.zeros(int(d * SR))
    for i in range(int(rate * d)): c = filt(noise(.02) * np.exp(-T(.02) * 260), 900, 5200); o = int(rng.random() * (d - .03) * SR); y[o:o + len(c)] += c * rng.uniform(.15, 1)
    return y
def kompang(slap): # hand drums for the opening parade
    t = T(.28); return (filt(noise(.28) * np.exp(-t * 75), 700, 4200) * .9 + np.sin(2 * np.pi * 330 * t) * np.exp(-t * 34) * .5) if slap else (np.sin(2 * np.pi * (165 * t + .5 * (1 - np.exp(-t * 40)))) * np.exp(-t * 17) + filt(noise(.28) * np.exp(-t * 90), 300, 1800) * .5)
def whist(d=.5, f=2950): t = T(d); return fade((np.sin(2 * np.pi * f * t) + np.sin(2 * np.pi * (f + 95) * t)) * (.62 + .38 * np.sin(2 * np.pi * 38 * t)) + filt(noise(d), 2000, 6000) * .25, .015, .06)
def kick(): t = T(.22); return np.sin(2 * np.pi * (72 * t + 1.6 * (1 - np.exp(-t * 60)))) * np.exp(-t * 24) + filt(noise(.22) * np.exp(-t * 110), 250, 2600) * .9
def blip(f=880): t = T(.5); return (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.01 * t)) * np.exp(-t * 9) * np.minimum(1, t / .003)
def alarm(f=196): t = T(1.1); return fade(sum(np.sin(2 * np.pi * f * k * t) / k ** 1.2 for k in range(1, 7)) * np.exp(-t * 3.2), .004, .3)
def hum(d, f=110): t = T(d); return fade(sum(np.sin(2 * np.pi * f * k * t + k) / k ** 1.5 for k in range(1, 9)) * (.7 + .3 * np.sin(2 * np.pi * 7 * t)) + filt(noise(d), 3000, 8000) * .12, .3, .35)
def count(t, d, n=16):
    for i in range(n): put(fx, tick(1900 + 40 * i), t + d * (1 - (1 - i / n) ** .4), .05, .1)
def collapse(t0, g=1.0, near=0.0, land=2.6, seed=3): # groan, cracks running along the roof, then everything lands
    put(fx, groan(2.6, 78, (18, 70), seed), t0 - .5, .34 * g, -.3); put(fx, groan(2.2, 132, (30, 90), seed + 4), t0 + .3, .24 * g, .4); put(fx, boom(2.4, 38), t0, .5 * g)
    t = t0
    while t < t0 + land + 1.2: put(fx, crack(), t, g * rng.uniform(.16, .5) * np.interp(t - t0, [0, 1, land + 1.2], [.6, 1, .5]), rng.uniform(-.9, .9)); t += rng.exponential(.13) + .03
    put(fx, crash(4.6, 230), t0 + land - .5, 1.15 * g); put(fx, boom(3.4, 31), t0 + land, 1.0 * g); put(fx, boom(2.6, 44), t0 + land + 1.25, .6 * g); put(fx, filt(noise(5) * np.exp(-T(5) * .8), 40, 420), t0 + land, .5 * g)
    put(amb, fade(filt(noise(6), 300, 2600), .6, 4.6), t0 + land + .4, .06 * g) # dust rolling out
    for i in range(16): put(fx, clang(260 + 700 * rng.random(), .6), t0 + land + 1.8 + rng.random() ** 1.4 * 3.2, .07 * g, rng.uniform(-.8, .8))
# ---- air of each place ----
bed(150, 480, .05, [(0, .7), (3, .5), (9.9, .3), (11.2, .3), (12, 1), (16, .5), (22, .5), (25, .9), (26, .2), (28.6, .3), (29.4, .5), (F2, .5), (38, .9), (42, .4), (56, .8), (58, .5), (65, .6), (73, .4), (75, .9), (77.6, .3), (82.6, .3), (DUR, .5)])
bed(3600, 6800, .006, [(0, .4), (3, .3), (8, 0), (11.9, 0), (12.3, .9), (14, .2), (28.6, 0), (29.2, 1), (F2, 1), (F2 + .8, 0), (45, 0), (46, .3), (49, .2), (55.6, 0), (73.8, 0), (74.6, .4), (77.4, 0), (DUR, 0)], 1 + .6 * np.sin(2 * np.pi * 31 * tt0))
bed(90, 700, .035, [(0, 0), (25.6, 0), (26.2, 1), (28.4, 1), (28.9, 0), (DUR, 0)])
for t, p, f in ((.4, -.6, 2300), (12.2, .5, 2100), (29.2, -.5, 2500), (30.3, .6, 2200), (31.2, -.7, 2600), (31.95, .4, 2350), (46.2, .5, 2200), (74.6, -.5, 2400)): put(amb, bird(f, 2 + int(f) % 3), t, .035, p)
# ---- 1. the hook ----
put(fx, whoosh(1.6, 150, 1800, .5), .0, .22); collapse(F1, .95, land=2.7); put(fx, hit(1.6), 5.0, .3); put(fx, whoosh(.6), 8.35, .45); put(fx, hit(2.4), 8.78, 1.0)
for i in range(26): put(fx, filt(noise(.035), 900 + rng.random() * 3000, 9000) * np.exp(-T(.035) * 40), RW0 - .45 + i * .025 + rng.random() * .012, .3 * (1 - i / 40), rng.uniform(-.9, .9))
rd = RW1 - RW0; rw = T(rd); sp = np.interp(rw, [0, .7, rd - .5, rd], [.3, 1, 1, .2]); put(fx, fade(np.sin(2 * np.pi * np.cumsum(300 + 1100 * sp + 260 * np.sin(2 * np.pi * np.cumsum(5 + 16 * sp) / SR)) / SR) * .3 + filt(noise(rd)[:len(rw)], 700, 5200) * sp * .5, .25, .3), RW0, .1)
i0, i1 = int((F1 + 1.2) * SR), int((F1 + 1.2 + rd) * SR); put(fx, fade(fx[0, i0:i1][::-1].copy(), .1, .1), RW0, .5); put(fx, boom(2.0, 40)[::-1], RW1 - 2.0, .5); put(fx, hit(2.4), RW1, .55)
# ---- 2. the stadium goes up ----
put(fx, fade(filt(noise(3.9), 36, 190), .6, .8), 13.0, .8); put(fx, whoosh(3.6, 180, 2400, .7), 13.1, .3)
for i in range(26): t = 13.1 + i * .135 + rng.random() * .05; put(fx, hammer(520 + 300 * rng.random()), t, .1 * rng.uniform(.4, 1), rng.uniform(-.8, .8))
for t, g in ((13.9, .35), (14.7, .4), (15.4, .45), (16.75, .8)): put(fx, hit(1.6), t, g)
put(fx, whoosh(1.5, 250, 3400, .75), 15.4, .4); put(fx, groan(1.2, 150, (30, 60), 8), 16.0, .1)
for i in range(64): put(fx, filt(noise(.022) * np.exp(-T(.022) * 170), 700, 4200), 17.05 + 1.7 * (i / 64) ** .85 + rng.random() * .01, .17, -.9 + 1.8 * i / 64) # seats
count(W(15.1), 1.05, 18)
# ---- 3. opening day ----
c = crowd(6.4, 5); put(amb, fade(c, .7, 1.8), 18.7, .035, -.2); put(amb, fade(crowd(5.2, 6, .8), .8, 1.6), 19.2, .03, .3); put(amb, fade(clapbed(4.6), .6, 1.5), 18.9, .09, .1)
s16 = BEAT / 4; t = RW1 + np.ceil((18.9 - RW1) / BEAT) * BEAT; k = 0
while t < 23.0:
    p = "D.sSD.s.DDsSD.sS"[k % 16]
    if p != ".": put(fx, kompang(p in "sS"), t + rng.random() * .006, (.2 if p in "DS" else .12) * np.interp(t, [18.9, 19.6, 22.2, 23], [.3, 1, 1, .15]), .35 if p in "sS" else -.25)
    t += s16; k += 1
for i in range(10): put(fx, filt(noise(.09) * np.exp(-T(.09) * 45), 120, 1400), 19.6 + i * .5263, .09, .2) # marching feet
put(fx, whoosh(1.3, 200, 2800), 22.1, .35); put(fx, chime(660, 1.4), W(21.25), .05, -.5); put(fx, chime(880, 1.4), W(22.15), .05, .5); put(fx, whoosh(1.4, 150, 2200, .6), 25.1, .35)
# ---- 4. 2 June 2009 ----
put(fx, whoosh(1.0, 150, 2200, .5), 28.3, .3); put(fx, hit(2.0), W(26.9), .4); put(fx, groan(1.7, 66, (9, 20), 11), F2 - 1.5, .1, .3); collapse(F2, 1.15, land=2.6, seed=13)
HITC = F2 + 4.17; put(fx, hit(2.2), HITC, 1.1); put(fx, crash(2.2, 120), HITC - .08, .9, .3); put(fx, glass(1.3), HITC + .02, .22, .35); put(fx, boom(2.6, 34), HITC, .8)
put(fx, whoosh(1.2, 200, 2600, .4), 37.0, .3); count(W(32.75), 1.0, 14)
for t, f in ((39.9, 90), (41.0, 120)): put(fx, groan(1.0, f, (10, 24), int(f)), t, .1, .2)
put(fx, glass(.7), 40.9, .05, .2); put(fx, rocks(1.2), 40.3, .12, -.3); put(fx, whoosh(1.3, 150, 2200, .5), 41.6, .28)
# ---- 5. why ----
put(fx, hit(1.8), W(39.3), .45)
for i in range(12): put(fx, filt(noise(.08) * np.exp(-T(.08) * 50), 150, 1500), 45.8 + i * .29 + rng.random() * .08, .08, rng.uniform(-.6, .6)) # footsteps
count(W(40.6), .9, 10)
for i, t in enumerate((W(43.85), W(45.75), W(48.7), W(50.65))): put(fx, hit(1.4), t, .42); put(fx, blip(660 + 110 * i), t + .02, .05)
put(fx, hum(2.4, 110), 49.0, .06); put(fx, groan(1.3, 105, (20, 46), 21), 49.8, .15, .3); put(fx, alarm(147), 49.95, .11, .3)
put(fx, whoosh(.9, 200, 2600), 50.9, .3); put(fx, groan(1.6, 170, (8, 26), 23), 51.6, .11, -.1); put(fx, clang(410, 1.2), 52.2, .09)
for t in (54.35, 54.75, 55.2): put(fx, filt(noise(.16) * np.hanning(int(.16 * SR)), 1800, 7000), t, .09, .2) # paper
put(fx, whoosh(1.0, 200, 3600, .5), 55.5, .4); put(fx, whoosh(2.0, 300, 5200, .8), 55.9, .3)
for i in range(40): put(fx, hammer(560 + 420 * rng.random()), 55.85 + i * .05 + rng.random() * .02, .09 * rng.uniform(.4, 1), rng.uniform(-.8, .8))
put(fx, tick(1500), 55.85, .1)
for i in range(16): put(fx, tick(1700 if i % 2 else 1300), 55.9 + i * .125, .12, .2 if i % 2 else -.2)
put(fx, crash(2.2, 90), 57.93, .55); put(fx, hit(2.2), 57.98, .8)
put(fx, hum(5.8, 98), 59.1, .055)
for i in range(4): put(fx, alarm(147 * 2 ** ((0, 3, 5, 7)[i] / 12)), 60.35 + i * .75, .12, (-.3, 0, .3, -.1)[i]); put(fx, blip(740), 60.35 + i * .75, .04)
put(fx, hit(2.0), W(57.7), .55)
# ---- 6. 20 February 2013 ----
put(fx, whoosh(1.2, 150, 2600, .5), 64.8, .35); put(fx, hit(2.0), W(60.2), .5)
for t, d in ((65.9, .9), (67.0, .7), (67.9, .55)): y = filt(noise(d), 1800, 9000) * (.6 + .4 * np.abs(filt(noise(d), None, 40)) * 6); put(fx, fade(y, .02, .1), t, .045, -.3) # cutting torch
put(fx, clang(330, 1.1), 66.7, .09, .4); put(fx, clang(260, 1.1), 67.6, .08, -.4); collapse(F3, .62, land=2.15, seed=31)
for i in range(16): put(fx, filt(noise(.07) * np.exp(-T(.07) * 60), 140, 1500), F3 + .8 + i * .13 + rng.random() * .05, .12, rng.uniform(-.5, .5)) # running
for i in range(5): t = W(65.0) + i * .13; y = clang(620 + 60 * i, .22) * .3; k = filt(noise(.05) * np.exp(-T(.05) * 80), 400, 3200); y[:len(k)] += k; put(fx, y, t, .2, -.5 + i * .25) # helmets
put(fx, boom(2.6, 34), W(65.0), .45)
# ---- 7. 2018 ----
put(fx, whoosh(1.4, 180, 2600, .5), 73.0, .35); put(fx, hum(3.4, 130.8), 74.1, .05); put(fx, blip(1046), 74.2, .04); q = np.random.default_rng(4)
for i in range(22): put(fx, fade(filt(noise(.04), 1500, 9000), .002, .02), 76.5 + 1.4 * q.random(), .08, q.uniform(-.5, .5))
put(fx, boom(1.8, 46), 77.8, .4)
# ---- 8. tonight ----
put(fx, whoosh(1.2, 200, 3600, .7), NIGHT - 1.0, .4); put(fx, hit(2.6), NIGHT, .7)
for sd, p, g in ((15, -.4, .05), (16, .4, .05), (17, 0, .035)): put(amb, fade(crowd(11.5, sd), 1.0, 5.0), 77.7, g, p)
put(amb, fade(clapbed(5), .8, 2), 78, .05)
put(fx, whist(.28), 78.75, .05, .3); put(fx, whist(.55), 79.1, .05, .3)
for t in (79.75, 80.45, 81.15, 81.85): put(fx, kick(), t, .3, .05)
for i in range(18): put(fx, filt(noise(.06) * np.exp(-T(.06) * 60), 120, 1300), 79.5 + i * .165, .11, -.2 if i % 2 else .2)
k = 0; t = NIGHT # supporters' drum
while t < 82.6:
    if "x..xx.x."[k % 8] == "x": put(amb, taiko(74, .5, .6), t, .11, -.6)
    t += BEAT / 2; k += 1
# ---- 9. many small faults ----
put(fx, whoosh(1.6, 180, 2600, .6), 82.2, .35); put(fx, hum(5.0, 98), 82.7, .06); put(fx, alarm(147), 83.3, .14, .2)
for i in range(3): put(fx, alarm(147 * 2 ** ((3, 5, 7)[i] / 12)), 85.45 + i * .35, .14, (-.3, .3, 0)[i])
put(fx, groan(1.6, 90, (16, 60), 41), 85.9, .14); put(fx, boom(1.6, 40)[::-1], 85.5, .4); put(fx, crash(2.8, 110), 88.0, .3); put(fx, hit(3), 87.1, .8); put(fx, boom(3.0, 30), 88.6, .5); put(fx, chime(587, 2.4), W(80.84) + .3, .05)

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
k = np.ones(int(.28 * SR)) / int(.28 * SR); talk = fftconvolve((env > .012).astype(float), k, "same").clip(0, 1); duck = 1 - .52 * talk; duckfx = 1 - .66 * talk
lowf = np.stack([filt(filt(c, None, 210), None, 210) for c in fx]); fx = lowf * (1 - .25 * talk) / (1 - .66 * talk) + (fx - lowf) * (1 - .82 * talk * curve([(0, 1), (DUR, 1)])) / (1 - .66 * talk) # while the voice speaks: rumble stays, metal steps back
music *= .08 / np.sqrt((music ** 2).mean()); mix = music * duck + (fx * .5 + amb) * duckfx + vo
mix = np.stack([filt(m, 28) for m in mix]);
raw = f"{R}/renders/raw.wav"
def save(p, y):
    with wave.open(p, "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(y, -1, 1).T * 32767).astype("<i2").tobytes())
def lufs(p): return [float(re.findall(k, subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1]) for k in (r"I:\s+(-?[\d.]+) LUFS", r"Peak:\s+(-?[\d.]+) dBFS")]
peak = np.abs(mix).max(); save(raw, mix / peak * .9); L = lufs(raw)[0]; gain = 10 ** ((-14 - L) / 20) * .9 / peak
for _ in range(3): # set level, then a soft limiter; repeat until the loudness lands on -14
    y = mix * gain; pk = np.maximum(np.abs(y[0]), np.abs(y[1])); from scipy.ndimage import maximum_filter1d as mx, uniform_filter1d as uf; G = np.minimum(1, .8 / mx(pk, 481).clip(1e-6)); y = y * uf(G, 481); save(f"{R}/renders/mix.wav", y); L, P = lufs(f"{R}/renders/mix.wav"); print("LUFS", L, "peak", P); gain *= 10 ** ((-14 - L) / 20)
for n, y in (("music", music * duck), ("fx", (fx * .5 + amb) * duckfx), ("voice", np.stack([vo, vo]))): r = [20 * np.log10(np.sqrt((y[:, int(t * SR):int((t + 5) * SR)] ** 2).mean()) + 1e-9) for t in range(0, int(DUR) - 4, 5)]; print(n.ljust(6), " ".join(f"{x:4.0f}" for x in r))
bnd = lambda y: filt(y, 300, 4000); vb, ob = bnd(vo), bnd((music * duck + (fx * .5 + amb) * duckfx).mean(0)); low = [] # how far the voice stands above everything else, second by second, in the speech band
for t in np.arange(0, DUR - 1, .5):
    a, b2 = int(t * SR), int((t + .5) * SR); on = talk[a:b2].mean()
    if on > .7: d = 20 * np.log10(np.sqrt((vb[a:b2] ** 2).mean()) / np.sqrt((ob[a:b2] ** 2).mean() + 1e-12)); low += [(round(float(t), 1), round(float(d), 1))]
print("voice least clear at (s, dB above the rest):", sorted(low, key=lambda x: x[1])[:12])
SB = [(W(float(a)), W(float(b))) for a, b in re.findall(r'\[([\d.]+), ([\d.]+), "', js)]; un = [round(float(t), 2) for t in np.arange(0, DUR - .2, .1) if env[int(t * SR)] > .03 and not any(a - .12 <= t <= b + .15 for a, b in SB)]; print("spoken without a subtitle at", un)

#!/usr/bin/env python3
"""Music, sound effects and final mix for the Kuala Kubu film. Everything is synthesised here (no samples, no copyright);
only the voice is a recording. Output: renders/mix.wav (48 kHz stereo). All times are film seconds."""
import os, re, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(f"{R}/renders", exist_ok=True)
js = open(f"{R}/assets/timing.js").read(); LEAD = float(re.search(r"LEAD = ([\d.]+)", js)[1])
GAPS = [tuple(map(float, x)) for x in re.findall(r"\[([\d.]+), (-?[\d.]+)\]", re.search(r"GAPS = \[(.*?)\];", js)[1])]; PAUSES = []; DUR = round((LEAD + 85.97 + sum(d for _, d in GAPS) + 4.0) * 10) / 10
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
W = lambda o: LEAD + o + sum(d for t, d in GAPS if o > t)
RW0, RW1 = W(14.32), W(15.96) - .05
PE, SO, Y83, ST, MI, DA, DB, RA, BR, BK, WA, MK, SW, DW, CR, RO, R2, BU, F85, TR, PR, AI, Y13, Y17, PJ, Y26, Y2B, PL, KB, K2, GO, MS, TK, NO, CA, SG = [W(v) for v in (5.35, 9.0, 15.96, 18.55, 19.95, 21.85, 24.7, 27.3, 28.9, 30.72, 32.3, 33.55, 34.75, 36.85, 38.45, 41.95, 44.3, 46.55, 49.35, 51.85, 53.15, 54.5, 56.1, 57.66, 59.15, 61.3, 65.2, 66.85, 70.1, 72.5, 74.95, 76.6, 77.78, 78.7, 81.35, 82.95)]; CARD = W(85.6) + .25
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
# ---------- music: C minor / E flat major, near 97 BPM; a bar line falls on the end of the rewind and on the moment the dam gives way ----------
BAR = (BK - RW1) / 6; BEAT = BAR / 4; pad, bell, bass, drum, arp = bus(), bus(), bus(), bus(), bus()
A = lambda t: next(v for e, v in [(PE, "calm"), (SO, "fall"), (W(12.0), "ask"), (RW0, "hook"), (RW1, "none"), (ST, "warm"), (MI, "warm"), (DA, "probe"), (DB, "calm"), (RA, "wait"), (BR, "ask"), (BK, "none"), (DW, "storm"), (CR, "sad"), (RO, "wait"), (BU, "sad"), (F85, "build"), (TR, "fall"), (AI, "open"), (Y13, "ask"), (PJ, "sad"), (Y26, "calm"), (Y2B, "storm"), (PL, "fall"), (KB, "ask"), (GO, "open"), (NO, "calm"), (CA, "warm"), (CARD, "warm"), (999, "end")] if t < e)
LV = dict(none=(0, 0, 0, 0, 0), calm=(.8, .7, .1, .05, 0), hook=(.9, .2, .8, .9, .4), build=(.9, .7, .8, .85, .7), open=(1.05, 1, 1, 1, .9), warm=(.9, .9, .5, .3, .5), wait=(.55, .2, 0, 0, 0), fall=(.6, 0, .1, .2, 0), ask=(.9, .5, .4, .25, .25), probe=(.85, .35, .95, .7, .8), sad=(1, .7, .15, .05, .1), storm=(1.0, 0, 1.0, 1.15, .5), end=(1.1, 1, .2, .1, .2))
CH = [(36, [55, 60, 63]), (44 - 12, [56, 60, 63]), (39, [55, 58, 63]), (34, [53, 58, 62])]; MEL = [[72, 75, None, 74], [72, None, 70, 68], [70, None, 75, 79], [77, None, 74, 70]]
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
music *= curve([(0, 0), (.25, .7), (PE, .8), (SO, .8), (RW0 - .2, 1), (RW0, .25), (RW1 - .1, .2), (RW1 + .1, .8), (DA, 1), (DB, .7), (RA, .5), (BR, .7), (BK - .4, .5), (BK + .1, .25), (WA, .9), (SW, 1), (DW - .1, .9), (DW + .4, .7), (CR, .8), (RO, .7), (BU - .1, .7), (BU + .1, 1), (F85 - .1, 1), (F85 + .1, .6), (TR - .1, .6), (TR + .1, 1.1), (AI, .8), (Y13, .7), (PJ, .8), (Y26 - .1, .7), (Y26 + .1, 1), (PL - .1, .8), (PL, .5), (W(69.1), .4), (KB, 1.1), (GO, .8), (NO, .9), (CA, .9), (SG, 1), (CARD, 1.1), (DUR - 1.7, .75), (DUR, 0)])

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
def blip(f=880): t = T(.5); return (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.01 * t)) * np.exp(-t * 9) * np.minimum(1, t / .003)
def alarm(f=196): t = T(1.1); return fade(sum(np.sin(2 * np.pi * f * k * t) / k ** 1.2 for k in range(1, 7)) * np.exp(-t * 3.2), .004, .3)
def hum(d, f=110): t = T(d); return fade(sum(np.sin(2 * np.pi * f * k * t + k) / k ** 1.5 for k in range(1, 9)) * (.7 + .3 * np.sin(2 * np.pi * 7 * t)) + filt(noise(d), 3000, 8000) * .12, .3, .35)
def count(t, d, n=16):
    for i in range(n): put(fx, tick(1900 + 40 * i), t + d * (1 - (1 - i / n) ** .4), .05, .1)
def drip(f=1500): t = T(.16); return np.sin(2 * np.pi * (f * t + 260 * t * t * 6)) * np.exp(-t * 34)
def boulder(g=1.0): # one block lands
    d = .5; t = T(d); y = np.sin(2 * np.pi * (rng.uniform(55, 95) * t + .8 * (1 - np.exp(-t * 40)))) * np.exp(-t * 13); n = filt(noise(d) * np.exp(-t * 26), 120, 2400); return (y + n * 1.4) * g
def rockfall(d, n, a=1.4): # many blocks, early ones close together
    y = np.zeros(int((d + .6) * SR))
    for _ in range(n): o = int(rng.random() ** a * d * SR); k = boulder(rng.uniform(.15, 1)); y[o:o + len(k)] += k
    return y
def grind(d, rate=5.2, seed=1): # discs crushing granite: low rumble, gritty crackle, slow turn of the head
    r = np.random.default_rng(seed); t = T(d); n = len(t); lo = filt(r.standard_normal(n), 32, 170) * (1 + .35 * np.sin(2 * np.pi * rate * t) + .25 * np.sin(2 * np.pi * rate * 2.63 * t + 1)); cr = np.zeros(n); k = r.integers(0, n, int(d * 420)); cr[k] = r.uniform(-1, 1, len(k)) * r.random(len(k)) ** 3; cr = filt(cr, 350, 4200) * 6; mo = sum(np.sin(2 * np.pi * 98 * m * t + m) / m ** 1.4 for m in range(1, 7)) * .06; return lo * 1.5 + cr * (.6 + .4 * np.sin(2 * np.pi * .55 * t)) + mo
def rush(d, lo=180, hi=7000, seed=2): # water under pressure
    r = np.random.default_rng(seed); n = int(d * SR); w = r.standard_normal(n); e = 1 + .35 * filt(r.standard_normal(n), None, 9) * 22; return filt(w, lo, hi) * np.clip(e, .4, 1.8) + .8 * filt(r.standard_normal(n), 60, 320)
def siren(d): t = T(d); return fade(sum(np.sin(2 * np.pi * np.cumsum(np.where((t * 1.43) % 1 < .5, 620, 500)) / SR * m) / m ** 1.6 for m in range(1, 5)), .02, .1)
def ev(t0, t1, g, f, a=.15, r=.3, pan=0): put(fx, fade(f(t1 - t0 + r), a, r), t0, g, pan)
# ---- the sounds of this film ----
def rollers(d, v=7.0, seed=1): # a rope-hauled car: wheels on rail joints, rope over its rollers, no engine note at all
    r = np.random.default_rng(seed); t = T(d); y = filt(r.standard_normal(len(t)), 60, 420) * .7 + filt(r.standard_normal(len(t)), 900, 3800) * .10; y += .10 * np.sin(2 * np.pi * 232 * t + 1.5 * np.sin(2 * np.pi * 5.1 * t)) * (.6 + .4 * np.sin(2 * np.pi * .7 * t))
    for k in np.arange(.1, d - .2, 2.6 / v): i = int((k + r.uniform(-.02, .02)) * SR); c = filt(r.standard_normal(int(.05 * SR)) * np.exp(-T(.05) * 70), 500, 5000) * .8; i = max(0, i); c = c[:len(y) - i]; y[i:i + len(c)] += c
    return y
def oldcar(d, v=4.5, seed=2): # timber body: slower, more knocks and creaks
    r = np.random.default_rng(seed); t = T(d); y = filt(r.standard_normal(len(t)), 45, 330)
    for k in np.arange(.05, d - .3, 2.5 / v):
        for o, g in ((0, 1), (.13, .7)): i = int((k + o) * SR); c = (np.sin(2 * np.pi * 118 * T(.16)) * np.exp(-T(.16) * 30) + filt(r.standard_normal(int(.16 * SR)), 300, 2600) * np.exp(-T(.16) * 46)) * g * 1.3; c = c[:max(0, len(y) - i)]; y[i:i + len(c)] += c
    g = groan(d, 210, (7, 18), seed) if d > .5 else 0; return y + .22 * g
def steps(d, rate, n=1, seed=3, soft=1.0): # feet on leaves and earth
    r = np.random.default_rng(seed); y = np.zeros(int((d + .3) * SR))
    for p in range(n):
        for k in np.arange(r.random() / rate, d, 1 / rate): c = filt(r.standard_normal(int(.13 * SR)) * np.hanning(int(.13 * SR)) ** 1.5, 180, 3400 * soft) * r.uniform(.4, 1); i = int((k + r.uniform(-.03, .03)) * SR); i = max(i, 0); c = c[:len(y) - i]; y[i:i + len(c)] += c
    return y
def hoof(): d = .11; return (np.sin(2 * np.pi * rng.uniform(150, 210) * T(d)) * np.exp(-T(d) * 46) + filt(noise(d), 250, 1900) * np.exp(-T(d) * 60)) * rng.uniform(.6, 1)
def bamboo(d=.5): t = T(d); f = rng.uniform(330, 520); return fade(filt(np.sign(np.sin(2 * np.pi * np.cumsum(38 + 26 * np.sin(np.pi * t / d)) / SR)), f, f * 2.6), .08, .2)
def pick(): c = clang(rng.uniform(900, 1500), .25) * .4; n = filt(noise(.09) * np.exp(-T(.09) * 55), 200, 3500); c[:len(n)] += n; return c
def engine(d, f=31, seed=1, g=1.0): # a diesel: firing pulses through a heavy box
    r = np.random.default_rng(seed); t = T(d); w = f * (1 + .05 * np.sin(2 * np.pi * .4 * t + seed) + .02 * np.sin(2 * np.pi * 3 * t)); ph = np.cumsum(w) / SR; y = sum(np.sin(2 * np.pi * ph * k + k * k) / k ** .8 for k in range(1, 12)) * .35; return (y + filt(r.standard_normal(len(t)), 90, 900) * (.35 + .3 * np.sin(2 * np.pi * ph))) * g
def horn(f=410, d=.45): t = T(d); return fade(filt(sum(np.sign(np.sin(2 * np.pi * f * m * t)) for m in (1, 1.26)), 350, 2600), .015, .06)
def traffic(d, seed=1): # many idling engines and tyres, no single car stands out
    r = np.random.default_rng(seed); t = T(d); y = filt(r.standard_normal(len(t)), 45, 260) * 1.2 + filt(r.standard_normal(len(t)), 400, 1700) * .16
    for i in range(6): y += .05 * np.sin(2 * np.pi * np.cumsum(r.uniform(24, 42) * (1 + .05 * np.sin(2 * np.pi * r.uniform(.1, .5) * t))) / SR + i) * (1 + np.sin(2 * np.pi * r.uniform(.1, .4) * t + i))
    return y
def pencil(d, seed=1): r = np.random.default_rng(seed); t = T(d); e = np.clip(np.sin(2 * np.pi * 2.1 * t + 2 * np.sin(2 * np.pi * .7 * t)), 0, 1) ** .5; return filt(r.standard_normal(len(t)), 1800, 6500) * e
def lap(d, seed=1): r = np.random.default_rng(seed); t = T(d); return filt(r.standard_normal(len(t)), 260, 1500) * (.35 + .65 * np.clip(np.sin(2 * np.pi * .55 * t) + .5 * np.sin(2 * np.pi * .83 * t + 1), 0, 2))
def rewind(t0, t1):
    rd = t1 - t0; rw = T(rd); sp = np.interp(rw, [0, .3, rd - .3, rd], [.3, 1, 1, .2]); put(fx, fade(np.sin(2 * np.pi * np.cumsum(300 + 1100 * sp + 260 * np.sin(2 * np.pi * np.cumsum(5 + 16 * sp) / SR)) / SR) * .3 + filt(noise(rd)[:len(rw)], 700, 5200) * sp * .5, .15, .2), t0, .14); put(fx, boom(1.1, 40)[::-1], t1 - 1.1, .5); put(fx, hit(2.2), t1, .45)
def cut(t, g=.3): put(fx, whoosh(.7, 180, 3000), t - .35, g)
def train(d, v0=.6, seed=9): # an electric train that is not really there: motor whine and rubber tyres, airy
    t = T(d); u = t / d; f = 180 + 260 * (1 - np.exp(-u * 3)); y = .3 * np.sin(2 * np.pi * np.cumsum(f) / SR) + .2 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR + 1) + .12 * np.sin(2 * np.pi * np.cumsum(f * 3.01) / SR); return y * (.7 + .3 * np.sin(2 * np.pi * 5.5 * t)) + filt(noise(d)[:len(t)], 200, 1400) * .8
def bikebell(): return sum((lambda c, o: np.concatenate([np.zeros(int(o * SR)), c, np.zeros(int((.16 - o) * SR))]))(chime(2100, .9), o) for o in (0, .09))
def freewheel(d): # ticking hub
    y = np.zeros(int(d * SR))
    for k in np.arange(0, d - .02, .045): c = tick(3400)[:900]; i = int(k * SR); y[i:i + len(c)] += c
    return y
def murmur(d, seed): c = crowd(d, seed, .8); return fade(c / 6, .4, .5)
# ---- water, weather, old engines ----
def thunder(d=4.0, seed=1):
    r = np.random.default_rng(seed); t = T(d); e = np.exp(-t * 1.1) * (1 - np.exp(-t * 14)); m = 1 + .8 * filt(r.standard_normal(len(t)), None, 7) * 26; return (filt(r.standard_normal(len(t)), 28, 130) * 3.0 + filt(r.standard_normal(len(t)), 120, 520) * .7 * np.exp(-t * 2.4)) * e * np.clip(m, .25, 2.2)
def roar(d, seed=1, f=1.0): # a great deal of water: deep body, slow surges, spray on top
    r = np.random.default_rng(seed); n = int(d * SR); s = 1 + .5 * filt(r.standard_normal(n), None, 1.6) * 46; return (filt(r.standard_normal(n), 34, 190) * 2.6 + filt(r.standard_normal(n), 180, 1100) * .75 * f + filt(r.standard_normal(n), 1600, 7500) * .28 * f) * np.clip(s, .45, 1.7)
def snap(d=.7): # a trunk breaks
    t = T(d); n = noise(d); return filt(n, 700, 6500) * np.exp(-t * 60) * 1.6 + filt(n, 140, 900) * np.exp(-t * 15) * 1.4 + np.sin(2 * np.pi * 74 * t) * np.exp(-t * 12) * .8
def chuff(d, r0=3.2, r1=3.2, seed=3): # a steam engine: four beats to the turn
    r = np.random.default_rng(seed); y = np.zeros(int((d + .4) * SR)); t = 0.05; k = 0
    while t < d: n = int(.2 * SR); c = filt(r.standard_normal(n), 160, 2200) * np.exp(-np.arange(n) / SR * 20) * np.minimum(1, np.arange(n) / 200) * (1.25 if k % 4 == 0 else .8); i = int(t * SR); y[i:i + n] += c; t += 1 / np.interp(t / d, [0, 1], [r0, r1]) / 1.0; k += 1
    return y
def whistle(d=1.1): t = T(d); v = 1 + .004 * np.sin(2 * np.pi * 5 * t) - .03 * np.exp(-t * 14); return fade(sum(np.sin(2 * np.pi * f * np.cumsum(v) / SR) for f in (587, 740, 880)) * .3 + filt(noise(d)[:len(t)], 1500, 6000) * .25, .06, .3)
def frogs(d, seed=5):
    r = np.random.default_rng(seed); y = np.zeros(int(d * SR))
    for _ in range(int(d * 7)): dd = .11; t = T(dd); f = r.uniform(420, 900); c = np.sin(2 * np.pi * f * t) * np.sin(np.pi * t / dd) ** 2 * (.5 + .5 * np.sign(np.sin(2 * np.pi * 62 * t))) * r.uniform(.2, 1); i = int(r.random() * (d - .15) * SR); y[i:i + len(c)] += c
    return y
# ---- air of each place ----
bed(150, 480, .045, [(0, .8), (PE, .3), (SO, .8), (RW0, .3), (RW1, .5), (DA, .7), (RA, .3), (DW - .1, .3), (DW, .9), (RO, .7), (BU, .5), (F85, .2), (TR, .4), (AI, .2), (PJ, .5), (Y26, .2), (PL - .1, .2), (PL, 0), (KB - .1, 0), (KB, .6), (DUR - 1.5, .6), (DUR, 0)])
bed(3600, 6800, .007, [(0, .5), (PE - .1, .5), (PE, 0), (SO, .6), (RW0, .1), (RW1, .5), (DA, .8), (RA - .1, .6), (RA, 0), (DW, 0), (CR, .5), (RO, .5), (BU, .4), (F85, 0), (TR, .3), (AI, 0), (PJ, .4), (Y26, 0), (KB - .1, 0), (KB, .4), (GO, .6), (CA, .8), (DUR, .5)], 1 + .6 * np.sin(2 * np.pi * 31 * tt0))
RN = [(0, 0), (PE - .1, 0), (PE + .1, .7), (SO - .1, .7), (SO, 0), (RA - .15, 0), (RA + .1, 1), (BK, .9), (WA, .7), (DW - .2, .6), (DW + .3, 0), (F85 - .1, 0), (F85 + .1, .8), (TR - .1, .7), (TR, 0), (AI - .1, 0), (AI + .1, .7), (PJ - .1, .7), (PJ, 0), (Y26 - .1, 0), (Y26 + .1, 1.1), (PL - .1, 1), (PL, 0), (DUR, 0)]
bed(900, 9000, .030, RN); bed(300, 1200, .022, RN)
RV = [(0, .3), (PE - .1, .3), (PE + .1, 0), (SO, 0), (F85, .1), (TR - .1, .9), (TR, 0), (AI, .2), (Y13, .7), (Y17, .9), (PJ - .1, .9), (PJ, 0), (Y26, .4), (Y2B, 1.2), (PL - .1, 1.2), (PL, 0), (NO, 0), (CA, .3), (DUR - 1, .25), (DUR, 0)]
bed(60, 700, .055, RV, .75 + .25 * swell(.31, 1)); bed(700, 3200, .012, RV)
for i, t in enumerate([.7, 2.3, 3.9, SO + .8, SO + 2.6, Y83 + .5, Y83 + 1.8, DA + .6, DA + 2.2, DB + 1.0, BU + .8, PJ + .5, PJ + 1.6, KB + 1.2, GO + .7, GO + 2.0, NO + .8, CA + .4, CA + 1.5, SG + 1.2, SG + 3.1]): put(amb, bird(2100 + (i * 173) % 520, 2 + i % 3), t, .032, (-.7, .5, -.3, .7)[i % 4])
put(amb, fade(lap(PE, 3), .1, .3), 0, .07); put(amb, fade(lap(RO - CR, 5), .3, .3), CR, .09); put(amb, fade(lap(DW and CR - DW, 6), .4, .3), DW, .08); put(amb, fade(lap(DUR - CA, 9), .3, .8), CA, .06); put(amb, fade(frogs(RO - CR), .4, .4), CR, .05); put(amb, fade(frogs(DUR - SG, 8), .8, .8), SG, .02)
# ---- 1. today; it did break; the question ----
put(fx, hit(1.6), .02, .5); put(fx, whoosh(1.5, 180, 3600, .5), 0, .3); put(fx, blip(740), W(2.35), .05)
T7 = W(7.0) - .08; put(fx, whoosh(.6, 120, 2600), PE - .4, .4); put(fx, thunder(3, 4), PE, .25); put(fx, groan(T7 - PE, 74, (10, 40), 3), PE, .13)
def breach(t0, d, g=1.0, s=1):
    for i, o in enumerate((-.35, -.12, 0, .16, .3, .55, .8, 1.15)): put(fx, snap(), t0 + o, .5 * g * (1.3 if o == 0 else .8), (-.5, .4, 0, .6, -.3, .2, -.6, .5)[i])
    put(fx, hit(2.8), t0, 1.0 * g); put(fx, fade(roar(d + .5, s), .25, .5), t0, .30 * g)
    for i in range(12): put(fx, boulder(.8), t0 + .2 + i * .11, .3 * g, rng.uniform(-.7, .7))
breach(T7, SO - T7, .85, 2); put(fx, whoosh(.7, 180, 3000), SO - .35, .3)
put(fx, whoosh(.6), W(12.0) - .45, .45); put(fx, hit(2.4), W(12.0) + .02, 1.0)
for i in range(26): put(fx, filt(noise(.035), 900 + rng.random() * 3000, 9000) * np.exp(-T(.035) * 40), RW0 - .42 + i * .025 + rng.random() * .012, .3 * (1 - i / 40), rng.uniform(-.9, .9))
rewind(RW0, RW1)
# ---- 2. the town, the mine, the dam ----
put(amb, murmur(MI - Y83 + .3, 11), Y83, .05); cut(ST); put(fx, fade(steps(MI - ST, 1.8, 5, 4, .8), .05, .1), ST, .10); put(fx, fade(oldcar(MI - ST, 1.6, 5), .1, .2), ST, .10, -.3); cut(MI)
for i in range(13): put(fx, pick(), MI + .1 + i * .15 + rng.random() * .05, .05, rng.uniform(-.8, .8))
put(amb, murmur(DA - MI + .2, 14), MI, .05); put(fx, fade(rush(DA - MI, 300, 3800, 6), .2, .3), MI, .012)
cut(DA, .35); put(fx, fade(steps(DB - DA, 1.6, 1, 6), .1, .2), DA + .1, .05); cut(DB, .3); count(W(25.0), .8, 22); put(fx, hit(2.0), W(25.8), .5)
for i, o in enumerate((.35, 1.2, 1.9)): put(fx, groan(.8, 88 + 14 * i, (6, 20), i + 3), DB + o, .035, (-.4, .4, 0)[i])
# ---- 3. rain; over the top; it goes ----
put(fx, thunder(4.4, 1), RA - .1, .6); put(fx, hit(2), W(27.6), .5); put(fx, fade(steps(BR - RA, 2.3, 3, 8), .1, .2), RA, .08); cut(BR, .3); put(fx, fade(rush(BK - BR + .4, 180, 6500, 3), .3, .3), BR, .035); put(fx, thunder(3.4, 6), BR + .7, .4)
for i, o in enumerate((.3, .8, 1.3)): put(fx, groan(.9, 66 + 8 * i, (12, 50), i + 8), BR + o, .10, (-.3, .3, 0)[i])
T31 = W(31.05) - .04; put(fx, boom(1.2, 34)[::-1], T31 - 1.2, .5); breach(T31, WA - T31, 1.25, 5)
put(fx, whoosh(.5, 80, 1800), WA - .3, .5); put(fx, fade(roar(DW - WA + .3, 7), .1, .6), WA, .34); d = MK - WA; put(fx, whoosh(d + .5, 50, 1500, .8), WA, .7); put(fx, hit(2.4), MK - .15, .6)
for i in range(9): put(fx, snap(), WA + .4 + i * .27 + rng.random() * .1, .3, rng.uniform(-.8, .8))
put(fx, blip(660), W(33.0), .05); count(W(34.98), .7, 20); put(fx, hit(2.4), W(35.68), .8); put(fx, groan(1.6, 82, (8, 30), 5), SW + .3, .10, .4); put(fx, thunder(4, 9), SW + .2, .35)
put(fx, whoosh(1.6, 80, 1400, .25), DW - .3, .3); [put(fx, drip(1100 + (k * 217) % 700), DW + .3 + k * .27, .035, (-.6, .4, -.2, .7)[k % 4]) for k in range(6)]
# ---- 4. the legend; old wood ----
put(fx, boom(2.6, 34), CR, .45); put(fx, chime(415, 3), CR + .1, .03); put(fx, fade(filt(noise(RO - CR), 90, 420), .8, .6), CR, .06); put(fx, fade(rush(1.6, 250, 1800, 4), .5, .8), CR + 1.7, .012)
cut(RO, .3); put(fx, fade(rush(BU - RO, 700, 8000, 12), .2, .3), RO, .014); [put(fx, drip(1300 + (k * 317) % 900), RO + .2 + k * .31, .045, (-.6, .4, -.2, .7)[k % 4]) for k in range(14)]
for i, o in enumerate((.6, 2.0, 3.1, 4.0)): put(fx, groan(.9, 96 + 12 * i, (5, 18), i + 13), RO + o, .05, (-.4, .4, 0, .3)[i])
put(fx, snap(.5), W(45.6), .14, .3)
# ---- 5. built again, flooded again; the train ----
put(fx, whoosh(1.2, 180, 4200, .8), BU - .7, .35); put(fx, hit(2.2), BU + .02, .5)
for i in range(26): put(fx, fade(filt(noise(.12) * np.exp(-T(.12) * 46), 260, 2600), .001, .03) + .5 * np.sin(2 * np.pi * rng.uniform(170, 260) * T(.12)) * np.exp(-T(.12) * 40), BU + .1 + i * .10 + rng.random() * .03, .12, rng.uniform(-.8, .8))
put(amb, murmur(F85 - BU + .2, 21), BU, .05)
put(fx, whoosh(.6, 100, 2000), F85 - .35, .4); put(fx, thunder(3.6, 11), F85, .45); put(fx, hit(2.4), W(49.6), .7)
cut(TR, .3); put(fx, hit(2.2), W(52.05), .5); put(fx, whistle(1.0), TR + .12, .13, -.3); put(fx, fade(chuff(PR - TR + .2, 5.0, 3.6), .05, .3), TR, .30, -.1); put(fx, hiss(1.0), PR - .7, .05, .2); put(fx, fade(rollers(PR - TR, 6), .05, .3), TR, .08)
cut(PR, .25); put(amb, murmur(AI - PR + .3, 23), PR, .09); put(fx, fade(steps(AI - PR, 1.9, 6, 4, .8), .05, .1), PR, .10); put(fx, fade(oldcar(AI - PR, 1.7, 7), .1, .2), PR, .08, .3)
cut(AI, .3); put(fx, thunder(3.4, 13), AI, .35)
for t, g in ((Y13, .8), (Y17, .95)): put(fx, whoosh(.5, 90, 2200), t - .3, .4); put(fx, hit(2.4), t + .02, g); put(fx, fade(rush(1.3, 90, 1800, int(t)), .15, .5), t, .05)
cut(PJ, .35); put(fx, fade(steps(Y26 - PJ, 1.7, 4, 9, .9), .05, .2), PJ, .10); put(fx, fade(oldcar(Y26 - PJ, 1.4, 11), .1, .2), PJ, .13, .2)
# ---- 6. December 1926; the decision ----
put(fx, whoosh(.8, 80, 2000), Y26 - .5, .5); put(fx, hit(2.8), Y26 + .02, .9); put(fx, thunder(4.6, 15), Y26 + .1, .6); put(fx, thunder(4, 17), Y26 + 2.6, .4); put(fx, fade(roar(PL - Y26, 19, .8), .8, .4), Y26, .12)
for i in range(5): put(fx, boulder(.7), Y2B + .2 + i * .33, .18, rng.uniform(-.6, .6))
put(fx, whoosh(.7, 200, 3200), PL - .4, .3); put(fx, fade(pencil(1.05, 6), .03, .08), PL + .15, .12, .1); put(fx, fade(pencil(.8, 8), .03, .08), W(68.0), .11, .2); put(fx, hit(2.4), W(69.19), .9); put(fx, fade(pencil(.75, 9), .03, .08), W(68.95), .10)
# ---- 7. the new town; what is left; today ----
put(fx, whoosh(1.5, 200, 4800, .8), KB - .9, .4); put(fx, hit(2.4), KB + .02, .7)
for i in range(20): put(fx, boulder(.45), KB + .15 + i * .11, .14, rng.uniform(-.8, .8)); put(fx, hammer(560 + 22 * (i % 6)), KB + .2 + i * .11, .025, rng.uniform(-.8, .8))
cut(K2, .25); put(amb, murmur(GO - K2, 31), K2, .05); put(fx, hit(2), W(73.6), .4)
put(fx, whoosh(1.7, 150, 3000, .5), GO + .1, .32); put(fx, chime(523, 2.6), MS, .05, -.2); put(fx, whoosh(.5, 300, 4000), MS - .3, .2); put(fx, chime(622, 2.6), TK, .05, .2); put(fx, whoosh(.5, 300, 4000), TK - .3, .2)
cut(NO, .3); put(fx, whoosh(1.9, 200, 4200, .6), NO, .22); cut(CA, .3); cut(SG, .25); put(fx, hit(2.0), SG + .02, .4); put(fx, hit(2.6), CARD, .5); put(fx, chime(523, 2.8), CARD + .05, .06)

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
k = np.ones(int(.28 * SR)) / int(.28 * SR); talk = fftconvolve((env > .012).astype(float), k, "same").clip(0, 1); duck = 1 - .62 * talk; duckfx = 1 - .66 * talk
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
SB = [(W(float(a)), W(float(b))) for a, b in re.findall(r'\[([\d.]+), ([\d.]+), "', js)]; un = [round(float(t), 2) for t in np.arange(0, DUR - .2, .1) if t * SR < N and env[int(t * SR)] > .03 and not any(a - .12 <= t <= b + .15 for a, b in SB)]; print("spoken without a subtitle at", un)

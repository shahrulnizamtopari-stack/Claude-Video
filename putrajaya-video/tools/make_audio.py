#!/usr/bin/env python3
"""Music, sound effects and final mix for the Putrajaya film. Everything is synthesised here (no samples, no copyright);
only the voice is a recording. Output: renders/mix.wav (48 kHz stereo). All times are film seconds."""
import os, re, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(f"{R}/renders", exist_ok=True)
js = open(f"{R}/assets/timing.js").read(); LEAD = float(re.search(r"LEAD = ([\d.]+)", js)[1])
GAPS = [tuple(map(float, x)) for x in re.findall(r"\[([\d.]+), (-?[\d.]+)\]", re.search(r"GAPS = \[(.*?)\];", js)[1])]; PAUSES = []; DUR = round((LEAD + 79.9 + sum(d for _, d in GAPS) + 3.6) * 10) / 10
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
RW0, RW1 = W(10.75) + 1.05, W(11.45) - .05; RX0, RX1 = W(54.75), W(56.55)
S1, S2, S3, B1, B2, C1, C2, C3, E1, E2, F1, F2, G1, G2, G3, H1, H2, H3, J1, J2, J3, L1, L2, L3, L4, L5, L6 = [W(v) for v in (2.9, 4.95, 8.75, 14.05, 17.1, 21.7, 25.15, 27.3, 31.35, 34.2, 35.85, 37.0, 40.75, 42.05, 43.35, 46.95, 48.95, 51.55, 54.0, 59.3, 61.4, 64.2, 66.9, 72.1, 74.4, 77.4, 78.75)]; L7 = W(79.9) + .35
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
# ---------- music: D minor / F major, near 98 BPM; a bar line falls on the rewind's end and on June 1999 ----------
BAR = (W(44.98) - RW1) / 13; BEAT = BAR / 4; pad, bell, bass, drum, arp = bus(), bus(), bus(), bus(), bus()
A = lambda t: next(v for e, v in [(S1, "calm"), (S3, "open"), (RW0, "hook"), (RW1, "none"), (B1, "calm"), (B2, "ask"), (C1, "probe"), (C2, "calm"), (C3, "warm"), (W(30.2), "calm"), (E1, "ask"), (E2, "probe"), (F2, "sad"), (G1, "build"), (G3, "warm"), (H1, "build"), (H3, "open"), (J1, "sad"), (RX0, "ask"), (RX1, "none"), (J3, "sad"), (L1, "ask"), (L2, "probe"), (L3, "build"), (L4, "wait"), (L5, "calm"), (L7, "warm"), (999, "end")] if t < e)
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
music *= curve([(0, 0), (.25, .6), (S1, .9), (S2, 1), (RW0 - .2, 1), (RW0, .25), (RW1 - .1, .2), (RW1 + .1, .7), (B2, .8), (C1, .9), (C3, 1), (W(30.2), .7), (W(30.3), .3), (E1, .7), (E2, .9), (F2 - .1, .8), (F2, 1.1), (G3, 1), (W(44.9), 1.15), (H2, 1.1), (H3 - .1, 1.1), (H3 + .1, .5), (RX0, .6), (RX0 + .1, .2), (RX1, .2), (RX1 + .3, .6), (J3, .7), (L2, .8), (L3 - .1, .95), (L3, .35), (L4, .5), (L5, .8), (L7, 1.1), (DUR - 1.6, .7), (DUR, 0)])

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
# ---- air of each place ----
bed(150, 480, .05, [(0, .7), (S3, .7), (RW0, .3), (RW1, .5), (C1, .3), (C3, .9), (E1, .7), (E2, .4), (F2, .5), (H3 - .2, .5), (H3 + .3, 1.3), (RX0, 1), (RX1, .6), (J3, .5), (L3, .2), (L5, .6), (DUR - 1.5, .7), (DUR, 0)])
bed(3600, 6800, .007, [(0, .2), (RW0, .1), (E2 - .1, 0), (E2 + .1, 1.2), (F2 - .1, 1), (F2 + .1, .1), (RX1, .2), (J2, 1.2), (J3 - .1, 1.2), (J3 + .1, 0), (L5, 0), (L5 + .2, .6), (L6, .1), (L7, .6), (DUR, 0)], 1 + .6 * np.sin(2 * np.pi * 31 * tt0))
for i, t in enumerate([.9, 2.1, S1 + .5, RW1 - .1, E2 + .3, E2 + 1.2, F1 + .4, RX1 + .5, RX1 + 1.8, J2 + .3, J2 + 1.4, L5 + .3, L7 + 1.2, L7 + 2.6]): put(amb, bird(2100 + (i * 173) % 520, 2 + i % 3), t, .034, (-.7, .5, -.3, .7)[i % 4])
# ---- 1. lake, mosque, eighty thousand, the question ----
put(fx, hit(1.6), .02, .5); put(fx, whoosh(1.5, 180, 3600, .5), 0, .3); put(amb, fade(lap(S2 + .3, 3), .1, .4), 0, .06); cut(S1); put(fx, whoosh(1.1, 180, 3400, .5), S2 - .5, .45); count(W(5.35), 1.1, 30); put(fx, hit(2.2), W(6.45), .5); put(fx, chime(587, 2), W(6.45), .05)
put(fx, whoosh(.6), W(8.95) - .45, .45); put(fx, hit(2.4), W(8.95) + .02, 1.0)
for i in range(26): put(fx, filt(noise(.035), 900 + rng.random() * 3000, 9000) * np.exp(-T(.035) * 40), RW0 - .42 + i * .025 + rng.random() * .012, .3 * (1 - i / 40), rng.uniform(-.9, .9))
rewind(RW0, RW1)
# ---- 2. old Kuala Lumpur ----
put(amb, fade(traffic(B2 - RW1, 4), .2, .2), RW1, .10)
for i in range(9): put(fx, blip(620 + 40 * i), W(11.75) + i * .17 + .3, .05, -.6 + .15 * i)
cut(B1); put(fx, fade(traffic(B2 - B1, 5), .1, .15), B1, .26); put(fx, horn(392), B1 + .9, .035, -.5); put(fx, horn(440, .3), B1 + 2.1, .03, .5); put(fx, horn(440, .5), B1 + 2.5, .03, .5)
# ---- 3. the plan on the desk; whose idea ----
cut(B2, .35); put(fx, fade(pencil(W(20.5) - B2, 6), .2, .3), B2 + .1, .05, .2); put(fx, blip(740), W(17.5), .05); put(fx, hit(2.2), W(20.85), .9); cut(C1); put(amb, fade(traffic(C2 - C1, 7), .3, .3), C1, .06); put(fx, hit(1.6), W(22.05), .4); put(fx, chime(587, 2), W(23.8), .05)
put(fx, whoosh(C3 - C2, 240, 5200, .7), C2 - .1, .35); put(fx, chime(880, 2), C2 + .3, .04, -.3); put(fx, chime(1174, 2), C2 + .8, .035, .3)
# ---- 4. the map ----
put(fx, whoosh(1.0, 180, 3000), C3 - .4, .4); put(fx, blip(740), W(28.6) + .35, .07); put(fx, alarm(), W(30.3), .10); put(fx, hit(2), W(30.3), .7); put(fx, whoosh(1.4, 160, 3400, .5), W(30.6), .45)
for t, f in ((E1 + .55, 740), (E1 + .9, 784)): put(fx, blip(f), t, .06)
put(fx, whoosh(1.1, 500, 6000, .7), W(32.2), .22); put(fx, blip(988), W(33.05) + .3, .08)
# ---- 5. the estate, then August 1995 ----
cut(E2); put(fx, drip(), E2 + .7, .03, -.3); put(fx, drip(1300), E2 + 1.5, .03, -.3); cut(F1, .22); put(fx, whoosh(.9, 140, 2600), F2 - .4, .4); put(fx, hit(2.4), W(37.4), .9)
for i in range(4): put(fx, fade(engine(G1 - F2, 24 + 5 * i, i + 3), .15, .3), F2, .09, (-.6, .5, -.1, .7)[i])
put(fx, rocks(1.5), F2 + 1.0, .2, .3); put(fx, rocks(1.3), F2 + 2.4, .16, -.4); put(fx, clang(230, 1), F2 + 1.9, .07, .2)
# ---- 6. dam and lake ----
cut(G1); put(fx, fade(engine(G2 - G1, 27, 9), .1, .3), G1, .10, .3); put(fx, fade(lap(G2 - G1, 5), .1, .2), G1, .08); put(fx, fade(rush(G3 - G2 + .5, 140, 4200, 6), .5, .5), G2 - .1, .22); put(fx, hit(2), W(42.17), .5); put(fx, chime(494, 2), W(42.2), .05)
# ---- 7. Perdana Putra rises; June 1999 ----
put(fx, whoosh(.9, 180, 3200), G3 - .4, .35); put(fx, fade(engine(H1 - G3, 26, 12), .2, .6), G3, .10, -.3); d = W(44.9) - G3
for i in range(16): put(fx, hammer(560 + 20 * i), G3 + .1 + i * .15 + rng.random() * .04, .055, rng.uniform(-.8, .8))
for i in range(5): put(fx, boulder(.9), G3 + .2 + i * .42, .3, rng.uniform(-.5, .5))
put(fx, whoosh(1.5, 160, 4200, .85), W(44.98) - 1.3, .4); put(fx, hit(2.8), W(44.98), 1.0); put(fx, chime(587, 2.6), W(44.98), .07); cut(H1); u = T(H2 - H1); put(fx, fade((filt(noise(H2 - H1), 120, 1600) * .8 + engine(H2 - H1, 42, 15) * .4)[:len(u)] * np.exp(-u * 1.2), .1, .3), H1, .3, .3); put(fx, hit(1.6), W(47.1), .4)
# ---- 8. ministries; "a waste" ----
cut(H2)
for i in range(8): put(fx, boulder(.9), H2 + .2 + i * .27, .3 + .02 * i, -.6 + .17 * i); put(fx, whoosh(.5, 200, 2600), H2 + i * .27, .08, -.6 + .17 * i)
put(fx, whoosh(.9, 140, 1600), H3 - .4, .3); put(amb, fade(filt(noise(J1 - H3), 200, 800) * (1 + .5 * np.sin(2 * np.pi * .45 * T(J1 - H3))), .3, .3), H3, .06); put(fx, alarm(147), W(51.95), .05)
# ---- 9. back once more ----
cut(J1, .25); rewind(RX0, RX1); put(fx, hit(2.4), W(56.95), .5); cut(J2, .22); put(fx, drip(), J2 + .6, .03, -.3)
# ---- 10. everybody into the city ----
put(fx, whoosh(1.0, 160, 3000), J3 - .4, .4); put(fx, fade(traffic(L1 - J3, 21) * np.interp(T(L1 - J3), [0, L1 - J3], [.4, 1.2]), .1, .2), J3, .3); count(W(61.7), .9, 24); put(fx, hit(2), W(62.6), .5); cut(L1); put(fx, fade(traffic(L2 - L1, 22), .1, .15), L1, .28); put(fx, fade(engine(L2 - L1, 29, 23), .1, .2), L1, .07, .4); put(fx, horn(420, .4), L1 + 1.4, .03, -.5)
cut(L2); tr = L3 - L2; put(fx, fade(traffic(tr, 24) * np.interp(T(tr), [0, tr], [.6, .95]), .1, .08), L2, .22); r2 = np.random.default_rng(5)
for i in range(18): put(fx, horn(r2.uniform(330, 520), r2.uniform(.2, .7)), L2 + .8 + (tr - 1.4) * (1 - (1 - i / 18) ** 1.7), .007 + .0008 * i, r2.uniform(-.9, .9))
put(fx, whoosh(2.2, 140, 3600, .9), L3 - 2.3, .35); put(fx, hit(2), W(70.05), .6)
# ---- 11. today ----
put(fx, hit(2.4), L3, .5); put(amb, fade(filt(noise(L4 - L3), 1200, 8000), .15, .25), L3, .05); put(fx, fade(traffic(L4 - L3, 26), .1, .2), L3, .2); cut(L4, .22); put(fx, fade(traffic(L5 - L4, 27), .1, .3), L4, .2); put(fx, horn(400, .35), L4 + 1.0, .025, .5)
put(fx, whoosh(1.2, 180, 3400, .5), L5 - .5, .4); put(amb, fade(lap(L6 - L5, 8), .1, .2), L5, .07); put(fx, chime(587, 2.4), L5 + .1, .06); cut(L6)
for i in range(12): put(fx, blip(520 + 45 * i), L6 + .1 + i * .085, .04, (-.7, .6, -.3, .4)[i % 4])
put(fx, whoosh(1.2, 200, 4600, .6), L6 + .1, .35); put(fx, whoosh(2.2, 150, 3200, .4), L7 - .5, .45); put(fx, hit(2.4), W(79.9) + .65, .4); put(fx, chime(587, 2.6), W(79.9) + .7, .06); put(amb, fade(lap(DUR - L7, 9), .3, .8), L7, .06)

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
SB = [(W(float(a)), W(float(b))) for a, b in re.findall(r'\[([\d.]+), ([\d.]+), "', js)]; un = [round(float(t), 2) for t in np.arange(0, DUR - .2, .1) if t * SR < N and env[int(t * SR)] > .03 and not any(a - .12 <= t <= b + .15 for a, b in SB)]; print("spoken without a subtitle at", un)

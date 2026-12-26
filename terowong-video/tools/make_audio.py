#!/usr/bin/env python3
"""Music, sound effects and final mix for the Titiwangsa water tunnel film. Everything is synthesised here (no samples, no copyright);
only the voice is a recording. Output: renders/mix.wav (48 kHz stereo). All times are film seconds."""
import os, re, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(f"{R}/renders", exist_ok=True)
js = open(f"{R}/assets/timing.js").read(); LEAD = float(re.search(r"LEAD = ([\d.]+)", js)[1])
PAUSES = [tuple(map(float, x)) for x in re.findall(r"\[([\d.]+), ([\d.]+)\]", re.search(r"PAUSES = \[(.*?)\];", js)[1])]; DUR = round((LEAD + 98.0 + sum(d for _, d in PAUSES) + 2.9) * 10) / 10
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
RW0, RW1 = W(15.1) + .85, W(16.5); A1, B0, H0, POP, JAM, BRK, OPEN = W(4.12), W(6.95), W(26.42), W(52.55), W(58.0), W(74.25), W(93.75); NIGHT = BRK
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
BAR = (NIGHT - RW1) / 24; BEAT = BAR / 4; pad, bell, bass, drum, arp = bus(), bus(), bus(), bus(), bus()
A = lambda t: next(v for e, v in [(A1, "calm"), (B0, "open"), (RW0, "hook"), (RW1, "none"), (W(21.2), "ask"), (W(24.0), "warm"), (W(34.7), "build"), (W(40.0), "probe"), (W(45.7), "ask"), (W(50.1), "warm"), (POP, "wait"), (W(55.0), "fall"), (JAM, "probe"), (W(64.6), "sad"), (W(71.0), "build"), (BRK, "wait"), (W(82.2), "open"), (W(86.7), "build"), (W(92.0), "open"), (999, "end")] if t < e)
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
music *= curve([(0, 0), (.3, .5), (A1 - .1, .6), (A1 + .2, .95), (B0, 1), (RW0 - .2, 1), (RW0, .25), (RW1 - .1, .2), (RW1 + .05, .9), (W(21), .9), (W(26.2), 1.0), (H0, 1.1), (W(34.5), 1.05), (W(36.6), .55), (W(40), .6), (W(41), .85), (W(50), .95), (W(51.4), .5), (POP - .3, .2), (POP, .1), (W(55), .35), (W(57), .7), (JAM - .1, .5), (JAM + .1, .15), (W(61), .6), (W(64.5), .8), (W(66), 1.05), (W(70.8), 1.15), (W(72), .7), (BRK - .4, .25), (BRK, .15), (BRK + 1.6, .5), (W(75.3), 1.0), (W(82), 1.1), (W(84), .8), (W(86.6), .8), (W(87), 1.05), (W(91.8), 1), (W(92.3), .5), (DUR - 1.4, .55), (DUR, 0)])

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
# ---- air of each place ----
bed(150, 480, .05, [(0, .1), (A1 - .2, .1), (A1 + .2, .9), (B0 + 1, .9), (B0 + 2.5, .4), (RW0, .3), (RW1, .6), (W(21), .6), (W(24), .9), (H0 - .1, 1.0), (H0 + .2, 0), (W(86.7), 0), (W(87.2), .8), (W(91.9), .6), (W(92.2), .1), (DUR, .1)])
bed(3600, 6800, .006, [(0, 0), (A1, 0), (A1 + .3, 1), (B0 + .5, .4), (W(8.5), 0), (W(21.2), 0), (W(21.6), 1.1), (W(24.4), .3), (W(26), 0), (W(86.8), 0), (W(87.4), .8), (W(90), .5), (W(91.8), .7), (W(92.1), 0), (DUR, 0)], 1 + .6 * np.sin(2 * np.pi * 31 * tt0))
bed(60, 230, .05, [(0, 0), (H0, 0), (H0 + .3, .8), (W(34.7), .8), (W(34.9), .3), (W(40), .5), (W(47), .7), (W(55), .5), (W(61.2), .5), (W(82), .5), (W(82.4), .3), (W(84), 0), (DUR, 0)], 1 + .3 * swell(.21))
bed(110, 900, .02, [(0, 0), (RW1, 0), (RW1 + .5, 1), (W(20.8), 1), (W(21.3), 0), (W(90), 0), (W(91), .6), (W(92), 0), (DUR, 0)]) # city
bed(400, 3200, .022, [(0, 0), (W(21.2), 0), (W(21.5), 1), (W(23.4), .8), (W(24.4), 0), (DUR, 0)], 1 + .4 * swell(.7)) # river
for t, p, f in ((A1 + .5, -.6, 2300), (A1 + 1.6, .5, 2100), (W(6.6), -.4, 2500), (W(21.5), .5, 2200), (W(22.7), -.7, 2600), (W(23.4), .4, 2350), (W(87.4), -.5, 2200), (W(88.9), .5, 2400)): put(amb, bird(f, 2 + int(f) % 3), t, .035, p)
# ---- 1. the tap, the range, the cut ----
tap = lambda d, s: filt(np.random.default_rng(s).standard_normal(int(d * SR)), 1300, 8500) * .6 + filt(np.random.default_rng(s + 1).standard_normal(int(d * SR)), 260, 1100) * (1 + .3 * np.sin(2 * np.pi * 11 * T(d)) + .25 * np.sin(2 * np.pi * 17.3 * T(d)))
put(fx, fade(tap(A1 + .2, 3), .05, .25), 0, .1); put(fx, whoosh(1.2, 260, 5200, .8), A1 - .95, .5); put(fx, whoosh(1.4, 160, 2600, .3), A1, .3)
put(fx, boom(3, 32), B0 + .1, .9); put(fx, fade(filt(noise(2.6), 34, 210), .3, 1.2), B0 + .1, .9); put(fx, rockfall(1.6, 60, 1.0), B0 + .15, .22); put(fx, fade(groan(1.6, 62, (14, 30), 4), .2, .5), B0, .16)
put(fx, hum(W(12.4) - W(8.0), 146.8), W(8.0), .05); put(fx, whoosh(W(12.4) - W(8.2), 300, 3600, .9), W(8.2), .12); count(W(10.35), 1.0, 18); put(fx, chime(587, 2), W(10.35), .05)
put(fx, whoosh(.6), W(13.4) - .45, .45); put(fx, hit(2.4), W(13.4) + .02, 1.0)
for i in range(26): put(fx, filt(noise(.035), 900 + rng.random() * 3000, 9000) * np.exp(-T(.035) * 40), RW0 - .42 + i * .025 + rng.random() * .012, .3 * (1 - i / 40), rng.uniform(-.9, .9))
rd = RW1 - RW0; rw = T(rd); sp = np.interp(rw, [0, .5, rd - .4, rd], [.3, 1, 1, .2]); put(fx, fade(np.sin(2 * np.pi * np.cumsum(300 + 1100 * sp + 260 * np.sin(2 * np.pi * np.cumsum(5 + 16 * sp) / SR)) / SR) * .3 + filt(noise(rd)[:len(rw)], 700, 5200) * sp * .5, .15, .2), RW0, .14)
i0, i1 = int((B0 + .1) * SR), int((B0 + .1 + rd) * SR); put(fx, fade(fx[0, i0:i1][::-1].copy(), .1, .1), RW0, .5); put(fx, boom(2.0, 40)[::-1], RW1 - 2.0, .5); put(fx, hit(2.4), RW1, .55)
# ---- 2. the city, the river, the wall of mountains ----
put(fx, whoosh(1.0, 200, 2600), W(21.25) - .6, .3); put(fx, whoosh(W(26.4) - W(23.8), 160, 3200, .85), W(23.8), .55); put(fx, hit(2.2), H0 - .05, .8); put(fx, rockfall(.7, 22), H0 - .05, .2)
# ---- 3. the machine ----
ev(H0, W(34.7), .05, lambda d: hum(d, 98)); ev(H0 + .1, W(34.7), .035, lambda d: groan(d, 58, (5, 9), 7)); put(fx, hit(1.8), W(26.6) + .1, .4)
put(fx, whoosh(W(32.4) - W(29.3), 170, 3000, .45), W(29.3), .5); count(W(30.6), .9, 20)
for i in range(17): t = W(29.45) + .5 + (W(32.4) - W(29.45) - 1.1) * (i / 16); put(fx, filt(noise(.18) * np.hanning(int(.18 * SR)), 200, 1500), t, .16, -.5 if i % 2 else .5) # wagons pass
put(fx, hit(2.4), W(32.42), .85); put(fx, clang(190, 1.6), W(32.42), .09); count(W(32.5), .9, 14)
# ---- 4. rock fights back ----
put(fx, whoosh(.7, 150, 2200), W(34.72) - .45, .35); ev(W(34.72), W(36.68), .5, lambda d: grind(d, 5.2, 3)); put(fx, rockfall(1.7, 40, 1.0), W(34.8), .14)
wa, wb = W(36.62), W(40.02); put(fx, crack(), wa - .1, .5); put(fx, boom(2.4, 36), wa, .9); put(fx, fade(rush(wb - wa + .3), .06, .4), wa, .42, -.15); put(fx, fade(rush(wb - wa - .6, 700, 9000, 5), .1, .4), wa + .75, .2, .5); put(fx, siren(2.4), wa + .7, .018, .4); count(W(38.24), .7, 12)
for i in range(9): put(fx, filt(noise(.12) * np.exp(-T(.12) * 30), 300, 3000), W(37.25) + i * .31, .13, rng.uniform(-.4, .4)) # running in water
# ---- 5. heat ----
put(fx, whoosh(.9, 150, 2200), W(40.02) - .5, .3); ev(W(40.1), W(45.7), .04, lambda d: hum(d, 73.4)); ev(W(40.1), W(45.7), .035, lambda d: hiss(d))
for i in range(15): put(fx, drip(rng.uniform(900, 2100)), W(40.2) + i * .4 + rng.random() * .2, .05, rng.uniform(-.8, .8))
put(fx, whoosh(.9, 400, 6800, .6), W(42.15), .4); put(fx, blip(740), W(42.34), .06); put(fx, blip(880), W(43.98), .06); count(W(42.34), .8, 12); count(W(43.98), .8, 12)
for i in range(9): put(fx, thump := np.sin(2 * np.pi * 52 * T(.3)) * np.exp(-T(.3) * 16), W(42.4) + i * .62, .34); put(fx, thump, W(42.4) + i * .62 + .17, .2) # heartbeat
# ---- 6. the weight above ----
put(fx, whoosh(W(50.1) - W(46.6), 120, 2400, .8), W(46.6), .5); put(fx, fade(groan(3.4, 48, (6, 14), 12), .6, .8), W(46.9), .14); put(fx, hit(2), W(47.3), .5); count(W(47.46), 1.9, 34)
# ---- 7. the wall bursts ----
for t, g in ((W(50.5), .10), (W(51.0), .16), (W(51.45), .15), (W(51.8), .22), (W(52.05), .3), (W(52.25), .34), (W(52.4), .42)): put(fx, crack(), t, g, rng.uniform(-.2, .7))
put(fx, fade(groan(2.2, 54, (8, 34), 15), .5, .1), POP - 2.2, .22, .3); put(fx, hit(2.4), POP, 1.2); put(fx, boom(3.2, 30), POP, 1.1); put(fx, crack(), POP, 1.1, .3); put(fx, filt(noise(.5) * np.exp(-T(.5) * 12), 200, 9000), POP, .8, .3); put(fx, rockfall(2.3, 130, 1.5), POP + .1, .6, .2); put(fx, rocks(2.2), POP + .3, .5, .3); put(amb, fade(filt(noise(3.4), 300, 2600), .2, 2.6), POP + .2, .06)
for i in range(8): put(fx, filt(noise(.08) * np.exp(-T(.08) * 50), 150, 1500), POP + .35 + i * .24, .1, -.5)
# ---- 8. April 2013 ----
g = grind(W(56.9) - W(55.0) + .6, 5.2, 9); u = np.linspace(0, 1, len(g)); idx = np.cumsum(np.interp(u, [0, .5, 1], [1, .95, .12])); g = np.interp(np.clip(idx, 0, len(g) - 1), np.arange(len(g)), g) * np.interp(u, [0, .55, 1], [1, .9, .1]); put(fx, fade(g, .08, .3), W(55.0), .5); put(fx, hit(1.6), W(55.23), .4)
for i in range(3): put(fx, siren(.62), W(55.55) + i * .8, .03, .3)
roll = grind(JAM - W(56.75), 9, 21); put(fx, fade(filt(roll, 200, 3000), .1, .05), W(56.75), .2); put(fx, fade(groan(JAM - W(56.75) + .1, 240, (30, 90), 22), .5, .05), W(56.75), .16); put(fx, clang(240, 1.8), JAM, .4); put(fx, clang(137, 2.2), JAM, .4); put(fx, hit(2.2), JAM, 1.1); put(fx, filt(noise(.6) * np.exp(-T(.6) * 9), 2500, 11000), JAM, .3); put(fx, boom(2.8, 32), JAM, .8)
put(fx, fade(boom(3, 28)[::-1], .5, .05), W(59.22) - 1.0, .12); put(fx, hit(2.0), W(59.3), .4); ev(W(59.3), W(61.1), .05, lambda d: hum(d, 55))
put(fx, whoosh(.8, 150, 2000), W(61.15) - .45, .3)
for i in range(13): t = W(61.35) + i * .27 + rng.random() * .12; put(fx, hammer(480 + 420 * rng.random()) if i % 3 else clang(760, .3), t, .055 * rng.uniform(.5, 1), rng.uniform(-.7, .7))
for i in range(30): put(fx, clang(1500 + 300 * rng.random(), .09), W(61.4) + i * .095, .02, .3) # hoist chain
put(fx, clang(165, 1.8), W(64.35), .16)
# ---- 9. from both sides ----
t = T(1.4); put(fx, fade(sum(np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, 1.4], [28, 98])) / SR * m) / m ** 1.3 for m in range(1, 7)), .3, .3), W(64.65), .12); ev(W(65.1), W(66.5), .5, lambda d: grind(d, 5.2, 11), .5); put(fx, hit(1.8), W(64.8), .5)
put(fx, whoosh(.8, 150, 2200), W(66.5) - .45, .35); put(fx, fade(grind(W(71.0) - W(66.5), 5.2, 13), .3, .4), W(66.5), .2, -.75); put(fx, fade(grind(W(71.0) - W(68.6), 4.6, 14), .3, .4), W(68.6), .2, .75); put(fx, hit(1.8), W(66.63), .4); put(fx, hit(1.8), W(68.68), .4); put(fx, whoosh(W(71.0) - W(69.2), 200, 4200, .92), W(69.2), .5)
q0 = W(71.05); put(fx, hit(2.0), W(71.22), .6); g = grind(BRK - q0, 5.2, 15); put(fx, fade(filt(g, None, 420) * np.linspace(.5, 1.4, len(g)), .3, .05), q0, .55) # the machine, heard through rock
for i in range(10): put(fx, crack(), BRK - 1.9 * (1 - i / 10) ** 1.5 - .05, .06 + .035 * i, rng.uniform(-.5, .5))
for i in range(12): put(fx, boulder(.3), BRK - 1.6 + i * .13, .16, rng.uniform(-.5, .5))
put(fx, hit(2.6), BRK, 1.3); put(fx, boom(3.6, 29), BRK, 1.2); put(fx, rockfall(3.0, 200, 1.5), BRK + .05, .7); put(fx, rocks(2.6), BRK + .25, .5, -.3); put(fx, rocks(2.4), BRK + .5, .4, .4); put(fx, fade(grind(1.9, 5.2, 16), .3, .8), BRK + .4, .3); put(amb, fade(filt(noise(4), 300, 2600), .2, 3), BRK + .3, .06)
ch = W(75.0) + .9; put(amb, fade(crowd(3.2, 5), .35, 1.9), ch, .045, -.2); put(amb, fade(crowd(3.0, 6), .4, 1.9), ch + .1, .04, .3); put(amb, fade(clapbed(3.0, 60), .4, 1.6), ch, .13)
# ---- 10. through ----
put(fx, whoosh(.8, 150, 2400), W(78.2) - .45, .35); put(fx, hit(2.2), W(78.34), .5); put(fx, whoosh(W(82.2) - W(78.3), 200, 3400, .85), W(78.3), .4); count(W(78.34), 1.4, 26)
for i in range(18): t = W(78.3) + (W(82.2) - W(78.3)) * i / 18; put(fx, filt(noise(.16) * np.hanning(int(.16 * SR)), 180, 1300), t, .1, -.4 if i % 2 else .4)
put(fx, hit(2.2), W(80.8), .5); put(fx, chime(587, 2), W(80.85), .05); put(fx, whoosh(.8, 200, 3600, .5), W(80.75) - .4, .3); f0_, f1_ = W(82.35), W(86.78); r = rush(f1_ - f0_ + .3, 90, 5200, 31); r *= np.interp(np.arange(len(r)) / SR, [0, .4, W(84.9) - f0_, W(85.8) - f0_, f1_ - f0_ + .3], [.04, .1, .5, 1.25, 1.1]); put(fx, fade(r, .1, .3), f0_, .55); rr = filt(noise(f1_ - f0_), 28, 120) * np.linspace(.1, 1.3, int((f1_ - f0_) * SR)); put(fx, fade(rr, .3, .3), f0_, .9); put(fx, hit(2.2), W(82.5), .5); put(fx, boom(2.6, 34), W(85.55), .8)
# ---- 11. Selangor ----
put(fx, whoosh(1.2, 200, 4200, .4), f1_ - .35, .5); put(amb, fade(tap(W(90) - W(86.8), 41), .4, 1.6), W(86.8), .012); count(W(87.6), 1.6, 28); put(fx, whoosh(2.4, 160, 2400, .6), W(89.0), .3)
for i in range(12): put(fx, chime(587 * 2 ** ((0, 3, 5, 7, 10, 12)[i % 6] / 12), 1.4), W(90.0) + i * .15, .012, -.8 + 1.6 * (i * .37 % 1)) # lights come on
# ---- 12. home ----
put(fx, clang(1250, .18), OPEN - .1, .035); put(fx, filt(noise(.2) * np.hanning(int(.2 * SR)), 900, 3200), OPEN - .16, .08); put(fx, fade(tap(DUR - OPEN, 3), .12, .4), OPEN, .1); put(fx, hit(2.2), W(98.0) + .1, .3); put(fx, chime(587, 2.2), W(98.0) + .15, .05)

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

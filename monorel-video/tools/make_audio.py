#!/usr/bin/env python3
"""Music, sound effects and final mix for the monorail bridge film. Everything is synthesised here (no samples, no copyright);
only the voice is a recording. Output: renders/mix.wav (48 kHz stereo). All times are film seconds."""
import os, re, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(f"{R}/renders", exist_ok=True)
js = open(f"{R}/assets/timing.js").read(); LEAD = float(re.search(r"LEAD = ([\d.]+)", js)[1])
GAPS = [tuple(map(float, x)) for x in re.findall(r"\[([\d.]+), (-?[\d.]+)\]", re.search(r"GAPS = \[(.*?)\];", js)[1])]; PAUSES = []; DUR = round((LEAD + 71.9 + sum(d for _, d in GAPS) + 3.9) * 10) / 10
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
RW0, RW1 = W(9.42), W(10.95) - .05
A1, A2, A4, B1, B2, B3, C1, C2, C3, C4, D1, D2, D3, E1, E2, E3, F1, F2, F3, G1, G2, G3, H1, H2, H3 = [W(v) for v in (3.42, 6.5, 16.36, 18.7, 20.2, 22.44, 24.4, 26.6, 30.55, 33.45, 35.15, 41.55, 42.58, 43.62, 45.5, 51.15, 53.8, 56.4, 58.8, 61.8, 63.3, 64.66, 65.85, 68.33, 70.45)]; H4 = W(71.95) + .15; CARD = W(72.1) + .45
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
BAR = (C3 - RW1) / 8; BEAT = BAR / 4; pad, bell, bass, drum, arp = bus(), bus(), bus(), bus(), bus()
A = lambda t: next(v for e, v in [(A1, "calm"), (A2, "ask"), (RW0, "hook"), (RW1, "none"), (A4, "probe"), (B1, "build"), (C2, "open"), (C3, "wait"), (C4, "sad"), (D1, "none"), (D2, "sad"), (E1, "ask"), (E2, "wait"), (E3, "sad"), (W(52.7), "none"), (F1, "warm"), (F2, "build"), (F3, "warm"), (H1, "open"), (H2, "calm"), (H3, "wait"), (H4, "warm"), (999, "end")] if t < e)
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
music *= curve([(0, 0), (.25, .7), (A1, .9), (A2, 1), (RW0 - .2, 1), (RW0, .25), (RW1 - .1, .2), (RW1 + .1, .8), (B1, 1), (C2 - .1, 1.1), (C2 + .1, .6), (C3 - .05, .7), (C3 + .05, .35), (D1, .4), (D2, .95), (E1, .6), (E2, .5), (E3, .5), (W(52.7), .3), (W(52.8), 1.0), (F2, 1.1), (F3, 1.1), (G3, 1.1), (H1, .8), (H2 + .3, .7), (H3 - .1, .35), (H3 + .2, .9), (H4, 1.1), (DUR - 1.7, .75), (DUR, 0)])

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
# ---- air of each place ----
bed(150, 480, .05, [(0, .8), (RW0, .3), (RW1, .15), (A4 - .1, .15), (A4, .7), (C2 - .1, .8), (C2, .1), (C3 - .1, .1), (C3, 1.2), (D1, 1.4), (E2 - .1, .9), (E2, .1), (E3 - .1, .1), (E3, .5), (F1, .8), (H1, .5), (DUR - 1.5, .6), (DUR, 0)])
bed(3600, 6800, .007, [(0, .3), (RW0, .1), (RW1, 0), (D1, .2), (E1, .8), (E2 - .1, .8), (E2, 0), (E3, .5), (F1, .1), (H1 - .1, .1), (H1, .9), (H3, 1.1), (DUR, 0)], 1 + .6 * np.sin(2 * np.pi * 31 * tt0))
for i, t in enumerate([.7, 2.3, A2 + .8, D1 + .8, D1 + 2.9, D1 + 4.6, D2 + .4, E1 + .7, W(52.9), W(53.4), F2 + 1.4, F3 + 1.0, G1 + .4, G3 + .3]): put(amb, bird(2100 + (i * 173) % 520, 2 + i % 3), t, .034, (-.7, .5, -.3, .7)[i % 4])
put(amb, fade(lap(A2, 3), .1, .4), 0, .07); put(amb, fade(lap(C2 - B1, 4), .2, .3), B1, .07); put(amb, fade(lap(E2 - D2, 5), .2, .3), D2, .07); put(amb, fade(lap(F1 - E3, 6), .3, .3), E3, .08); put(amb, fade(lap(H3 - H2, 7), .2, .3), H2, .07); put(amb, fade(lap(DUR - H4, 9), .3, .8), H4, .07)
# ---- 1. bridge, the train of light, the question ----
put(fx, hit(1.6), .02, .5); put(fx, whoosh(1.5, 180, 3600, .5), 0, .3); cut(A1); d = A2 - A1; put(fx, fade(train(d) * np.interp(T(d), [0, d * .6, d], [.3, 1, .15]), .2, .5), A1, .13, .2); put(fx, chime(880, 2), A1 + .2, .04, .4); put(fx, whoosh(1.3, 400, 7000, .3), A1 + d * .62, .25)
for i in range(14): put(fx, chime(1100 + 130 * (i % 5), .7), A1 + d * .66 + i * .06, .012, rng.uniform(-.7, .7))
put(fx, whoosh(.6), W(6.9) - .45, .45); put(fx, hit(2.4), W(6.9) + .02, 1.0)
for i in range(26): put(fx, filt(noise(.035), 900 + rng.random() * 3000, 9000) * np.exp(-T(.035) * 40), RW0 - .42 + i * .025 + rng.random() * .012, .3 * (1 - i / 40), rng.uniform(-.9, .9))
rewind(RW0, RW1)
# ---- 2. the plan on the desk; the price ----
put(fx, fade(pencil(W(15.0) - RW1, 6), .2, .3), RW1 + .2, .06, .2); put(fx, blip(740), W(12.45), .06); count(W(14.1), .8, 20); put(fx, hit(2), W(14.9), .45); put(fx, blip(660), W(14.0), .05, -.4); put(fx, blip(880), W(15.0), .05, .4)
cut(A4, .4); put(fx, fade(engine(B1 - A4, 26, 3), .15, .3), A4, .09, -.4); put(fx, fade(engine(B1 - A4, 33, 5), .15, .3), A4, .06, .5); count(W(16.75), .8, 24); put(fx, hit(2.2), W(17.55), .6); put(fx, clang(230, 1), A4 + 1.2, .07, .3); put(fx, boulder(.9), A4 + 1.7, .35, .1)
# ---- 3. towers, cables, deck, the span ----
put(fx, whoosh(1.5, 150, 3800, .8), B1 - .1, .4); put(fx, hit(2.2), B1 + .1, .6)
for i in range(9): put(fx, hammer(520 + 24 * i), B1 + .1 + i * .15, .05, rng.uniform(-.7, .7))
cut(B2); put(fx, fade(whoosh(.9, 700, 6500, .6), .05, .2), B2 + .1, .3)
for i in range(3): put(fx, groan(.8, 150 + 40 * i, seed=i + 2), B2 + .1 + i * .25, .05, -.4 + .4 * i)
for i in range(8): t = B2 + (B3 - B2) * (.34 + .075 * i); put(fx, boulder(.8), t, .28, rng.uniform(-.5, .5)); put(fx, clang(260 + 30 * i, .8), t + .02, .05, rng.uniform(-.5, .5))
cut(B3); put(fx, whoosh(1.0, 260, 5200, .7), B3 + .1, .3); count(W(22.9), 1.0, 26); put(fx, hit(2.0), W(23.9), .5); cut(C1, .13); put(fx, fade(rush(C2 - C1, 200, 2600, 8), .3, .5), C1, .007)
# ---- 4. tunnel; 2004 ----
cut(C2, .22); put(fx, hum(C3 - C2, 100), C2, .02); dr = lambda a, b, n, s: [put(fx, drip(1100 + (k * 217) % 700), a + (b - a) * (k + .5 * ((k * s) % 7) / 7) / n, .05, (-.6, .4, -.2, .7)[k % 4]) for k in range(n)]; dr(C2 + .3, C3, 6, 3)
put(fx, whoosh(.8, 120, 1600), C3 - .4, .4); put(fx, hit(2.6), W(30.98), .9); d = C4 - C3 + .3; tt = T(d); put(fx, fade(np.sin(2 * np.pi * np.cumsum(120 * np.exp(-tt * .55)) / SR) * .5 + filt(noise(d)[:len(tt)], 60, 400) * np.exp(-tt * .8), .1, .4), C3, .2) # machines run down
put(fx, hit(2.0), W(32.34), .5); cut(C4, .25); put(fx, hit(2.8), W(33.81), .7); put(amb, fade(filt(noise(D1 - C4), 200, 900) * (1 + .6 * np.sin(2 * np.pi * .5 * T(D1 - C4))), .2, .4), C4, .09); put(fx, groan(1.2, 92, seed=7), C4 + .5, .035)
# ---- 5. twenty years in six seconds ----
d = D2 - D1; put(fx, fade(whoosh(d, 120, 2400, .7), .4, .4), D1, .2)
for i in range(28): put(fx, tick(1500 + 300 * (i % 2)), D1 + .25 + i * (d - .5) / 28, .10, .3 if i % 2 else -.3)
put(fx, blip(660), W(37.25), .05, -.4); put(fx, blip(740), W(38.5), .05, .4); put(fx, hit(2.2), W(39.79), .45)
for t, g in ((D2, .6), (D3, .75), (E1, 1.0)): put(fx, hit(2.2), t, g); put(fx, whoosh(.4, 200, 3000), t - .25, .2)
# ---- 6. the answer; dark; sunrise ----
cut(E2, .4); dr(E2 + .3, E3, 11, 5); put(fx, fade(filt(noise(E3 - E2), 70, 300), .5, .5), E2, .10); put(fx, alarm(147), W(45.66), .07); put(fx, hit(2.6), W(48.41), .9); put(fx, groan(1.6, 70, seed=4), W(49.0), .05)
put(fx, boom(2.4, 34), E3, .5); put(fx, whoosh(1.2, 200, 5200, .85), W(52.83) - 1.0, .4); put(fx, hit(2.6), W(52.83), .9); put(fx, chime(587, 2.6), W(52.83), .07)
for i in range(7): put(fx, hammer(700 + 25 * i), W(52.95) + i * .13, .045, rng.uniform(-.8, .8))
# ---- 7. repair; walkway ----
cut(F1); count(W(53.95), .7, 18); put(fx, hit(2), W(54.65), .6)
for i in range(12): put(fx, hammer(620 + 22 * (i % 5)), F1 + .15 + i * .2 + rng.random() * .05, .045, rng.uniform(-.8, .8))
put(fx, fade(filt(noise(1.9), 2500, 9000) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 1.6 * T(1.9)))), .1, .2), F1 + .3, .04, .3); cut(F2); put(fx, whoosh(1.3, 240, 5600, .7), F2, .35)
for i in range(16): put(fx, clang(900 + 40 * i, .3), F2 + .08 + i * .065, .022, .5 if i % 2 else -.5)
put(fx, hit(1.8), W(57.79), .5); put(fx, fade(steps(F3 - F2 - 1.1, 1.9, 4, 3, .7), .05, .2), F2 + 1.2, .06)
# ---- 8. open: people, bicycles ----
cut(F3, .4); put(fx, hit(2.6), F3 + .05, .8); put(fx, chime(587, 2.6), F3 + .1, .08); put(fx, chime(880, 2.4), F3 + .25, .05, .4); put(amb, murmur(G1 - F3 + .3, 11), F3, .10); put(amb, clapbed(1.6, 120), F3 + .5, .05); cut(G1, .25); put(amb, murmur(G2 - G1 + .3, 12), G1, .07); put(fx, fade(steps(G2 - G1, 1.9, 5, 4, .7), .05, .1), G1, .10)
cut(G2, .3); d = G3 - G2; put(fx, fade(freewheel(d), .05, .15), G2, .05, .2); put(fx, fade(filt(noise(d), 180, 1600), .1, .2), G2, .10); put(fx, bikebell(), G2 + .12, .10, .3); put(fx, whoosh(1.0, 160, 3000), G3 - .4, .35); put(fx, hit(2), W(64.84), .6); put(amb, murmur(H1 - G3 + .2, 13), G3, .06)
# ---- 9. dusk: it comes once more, and goes out; night ----
put(fx, whoosh(1.4, 150, 2600, .5), H1 - .6, .35); d = H2 - H1; put(fx, fade(train(d + .6, seed=4) * np.interp(T(d + .6), [0, d + .6], [.1, 1]), .3, .4), H1, .14, .3); put(fx, hit(2), H2 + .02, .4); count(W(68.5), .7, 18); d = H3 - H2; put(fx, fade(whoosh(d, 300, 6000, .4), .2, .5), H2 + .3, .28)
for i in range(22): put(fx, chime(900 + 110 * (i % 7), .8), H2 + .45 + i * .06, .014, rng.uniform(-.8, .8))
put(fx, clang(90, .5), H3, .10); put(fx, hit(2.4), H3 + .02, .8); put(fx, hum(1.1, 100), H3, .035); put(fx, whoosh(2.0, 150, 3200, .4), H4 - .5, .4); put(fx, hit(2.4), CARD, .4); put(fx, chime(587, 2.6), CARD + .05, .06)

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

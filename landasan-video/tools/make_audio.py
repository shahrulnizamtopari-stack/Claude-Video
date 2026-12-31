#!/usr/bin/env python3
"""Music, sound effects and final mix for the East Coast railway film. Everything is synthesised here (no samples, no copyright);
only the voice is a recording. Output: renders/mix.wav (48 kHz stereo). All times are film seconds."""
import os, re, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(f"{R}/renders", exist_ok=True)
js = open(f"{R}/assets/timing.js").read(); LEAD = float(re.search(r"LEAD = ([\d.]+)", js)[1])
GAPS = [tuple(map(float, x)) for x in re.findall(r"\[([\d.]+), (-?[\d.]+)\]", re.search(r"GAPS = \[(.*?)\];", js)[1])]; PAUSES = []; DUR = round((LEAD + 87.86 + sum(d for _, d in GAPS) + 4.0) * 10) / 10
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
RW0, RW1 = W(9.32), W(11.56) - .08
CUT = {n: (round(W(float(a)) * 30) / 30 if float(a) else 0.0) for n, a in re.findall(r'\["(\w+)", "\w+", ([\d.]+)\]', js)}
PE, TJ, S10, BH, TB, JB, RL, SB, GB, SU, DR, LT, SM, BS, KP, CB, MT, HN, OR, MA, SP, KS, DA, PS, N53, SN, JG, BW, AK = [CUT[k] for k in ("peta", "tajuk", "1910", "bahau", "tebas", "jambatan", "rel", "sambung", "golden", "sumpit", "darat", "letup", "siam", "besi", "kupas", "cabut", "muat", "hantar", "orang", "maut", "sepi", "kosong", "darurat", "pasang", "1953", "stesen", "jungle", "bawah", "akhir")]; BL = W(40.0); TI = W(6.52); CARD = W(88.3) + .25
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
# ---------- music: C minor / E flat major, near 101 BPM; a bar line falls on the end of the rewind and on the moment the bridge is blown ----------
BAR = (BL - RW1) / 12; BEAT = BAR / 4; pad, bell, bass, drum, arp = bus(), bus(), bus(), bus(), bus()
A = lambda t: next(v for e, v in [(.8, "wait"), (PE, "ask"), (TJ, "calm"), (RW0, "ask"), (RW1, "hook"), (S10 + .1, "none"), (TB, "warm"), (SB, "build"), (GB, "open"), (SU, "open"), (DR, "calm"), (LT, "probe"), (BL, "ask"), (BL + 2, "none"), (BS, "probe"), (KP, "wait"), (HN, "storm"), (OR, "probe"), (MA, "sad"), (SP, "sad"), (KS, "wait"), (DA, "sad"), (PS, "probe"), (N53, "build"), (JG, "open"), (BW, "open"), (AK, "calm"), (CARD, "warm"), (999, "end")] if t < e)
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
music *= curve([(0, 0), (.25, .7), (.9, 1), (PE, .9), (TJ, .8), (RW0 - .2, 1), (RW0, .25), (RW1 - .1, .2), (RW1 + .1, .8), (TB, .9), (SB, 1.05), (GB, 1.1), (SU, .8), (DR, .8), (LT, .9), (BL - .5, .5), (BL + .1, .2), (SM, .8), (BS, .8), (KP, 1), (HN, .95), (OR, .85), (MA, .8), (SP, .65), (KS, .7), (DA, .75), (PS, .9), (N53 - .1, .9), (N53 + .1, 1.15), (JG, 1.05), (BW, .8), (AK, .9), (CARD, 1.1), (DUR - 1.7, .75), (DUR, 0)])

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
def ring(f=520, g=1.0): # a rail dropped or struck: long, bright, slightly out of tune with itself
    t = T(1.8); c = sum(a * np.sin(2 * np.pi * f * r * t + r) * np.exp(-t * q) for r, a, q in ((1, .8, 3.2), (1.004, .5, 3.0), (2.76, .7, 4.5), (5.4, .4, 7), (8.9, .2, 12))) * np.minimum(1, t / .001); n = filt(noise(.05) * np.exp(-T(.05) * 60), 250, 6000); c[:len(n)] += n * 1.4; return c * g
def clack(d, v, g=1.0, seed=4): # wheels over rail joints: pairs of knocks, two bogies to a coach
    r = np.random.default_rng(seed); t = T(d); y = filt(r.standard_normal(len(t)), 55, 380) * .55 + filt(r.standard_normal(len(t)), 900, 3600) * .07
    for k in np.arange(.06, d - .3, 10.0 / v):
        for o in (0, 1.8 / v): i = int((k + o) * SR); c = filt(r.standard_normal(int(.09 * SR)) * np.exp(-T(.09) * 55), 180, 3600) * 1.1 + np.sin(2 * np.pi * 96 * T(.09)) * np.exp(-T(.09) * 34) * .9; c = c[:max(0, len(y) - i)]; y[i:i + len(c)] += c * g
    return y
# ---- air of each place ----
FOREST = [(0, .7), (PE - .05, .7), (PE, 0), (TJ, 0), (TJ + .1, .7), (RW0, .2), (RW1, .6), (BH - .05, .6), (BH, 0), (TB, 0), (TB + .05, .7), (JB, .3), (SB - .05, .6), (SB, 0), (GB, 0), (GB + .05, .7), (SU, 1.1), (DR - .05, 1.1), (DR, 0), (BS, 0), (BS + .05, .6), (KP - .05, .6), (KP, 0), (CB, 0), (CB + .05, .6), (HN - .05, .6), (HN, 0), (OR, 0), (OR + .05, .9), (MA, .8), (KS, .9), (N53, .6), (JG, .7), (CARD, .8), (DUR - 1.4, .7), (DUR, 0)]
bed(150, 480, .045, FOREST); bed(3600, 6800, .009, FOREST, 1 + .6 * np.sin(2 * np.pi * 31 * tt0)); bed(5200, 8200, .006, [(0, 0), (GB, 0), (SU, 1), (DR - .05, 1), (DR, 0), (OR, 0), (OR + .05, 1), (MA, .3), (KS, .5), (N53, 0), (DUR, 0)], 1 + .8 * np.sin(2 * np.pi * 17 * tt0))
MAPW = [(0, 0)] + [q for a, b in ((PE, TJ), (BH, TB), (SB, GB), (SM, BS), (KP, CB), (HN, OR)) for q in ((a, 0), (a + .1, .8), (b - .1, .8), (b, 0))] + [(DUR, 0)]; bed(70, 340, .035, MAPW)
SEA = [(0, 0), (DR - .1, 0), (DR + .1, 1), (LT - .1, 1), (LT + .05, 0), (DUR, 0)]; bed(90, 900, .07, SEA, .35 + .65 * swell(.23, 1)); bed(900, 5200, .022, SEA, .25 + .75 * swell(.23, 1.5) ** 2)
RIV = [(0, 0), (JB, 0), (JB + .05, .5), (RL - .05, .5), (RL, 0), (LT, 0), (LT + .05, .7), (SM - .05, .7), (SM, 0), (MA, 0), (MA + .1, .5), (SP, .6), (KS - .1, .6), (KS, 0), (DUR, 0)]; bed(120, 1100, .035, RIV)
for i, t in enumerate([.5, 2.4, TJ + .6, TJ + 2, S10 + .3, TB + .5, GB + .5, SU + .5, SU + 1.6, SU + 3.1, BS + 1.1, KS + .6, KS + 1.9, DA + .5, JG + .6, JG + 2.4, AK + .4, AK + 3.2, CARD + .8]): put(amb, bird(2100 + (i * 173) % 520, 2 + i % 3), t, .034, (-.7, .5, -.3, .7)[i % 4])
put(amb, fade(frogs(MA - OR), .3, .4), OR, .04)
# ---- 1. the rails tear loose; how much; the question ----
put(fx, groan(.9, 120, (8, 50), 3), .05, .10); put(fx, whoosh(.9, 90, 2400, .85), .0, .35); put(fx, hit(2.4), .8, .95); put(fx, fade(roar(PE - .8 + .1, 5, .6), .05, .5), .8, .09)
for i in range(34): u = i / 34; put(fx, ring(rng.uniform(240, 640), rng.uniform(.4, 1)), .82 + 2.7 * u ** .72 + rng.random() * .03, .13 * (1 - .75 * u), rng.uniform(-.7, .8)); put(fx, boulder(.7), .84 + 2.6 * u ** .72, .20 * (1 - .7 * u), rng.uniform(-.7, .7))
cut(PE, .35); count(W(3.4), .9, 22); put(fx, hit(2.0), W(4.3), .55); cut(TJ, .25); put(fx, fade(clack(RW0 - TJ, 15), .4, .5), TJ, .05, .3)
put(fx, whoosh(.6), TI - .45, .45); put(fx, hit(2.4), TI + .02, 1.0)
for i in range(26): put(fx, filt(noise(.035), 900 + rng.random() * 3000, 9000) * np.exp(-T(.035) * 40), RW0 - .42 + i * .025 + rng.random() * .012, .3 * (1 - i / 40), rng.uniform(-.9, .9))
rewind(RW0, RW1)
# ---- 2. the line is built ----
put(fx, fade(chuff(BH - S10 + .1, 3.4, 5.4), .4, .15), S10, .26, .1); put(fx, whistle(1.1), S10 + .55, .14, .1); put(fx, fade(clack(BH - S10, 11), .6, .1), S10, .13)
cut(BH, .3); put(fx, hit(1.8), W(15.0), .4); put(fx, chime(523, 2), W(15.95), .05, -.2)
cut(TB, .3)
for i in range(15): put(fx, pick(), TB + .08 + i * .16 + rng.random() * .05, .10, rng.uniform(-.8, .8))
put(fx, snap(), TB + .5, .22, -.4); put(fx, snap(), TB + 1.55, .22, .5); put(fx, boulder(1), TB + 2.0, .4, .4); put(amb, murmur(JB - TB + .2, 14), TB, .05)
for i in range(5): put(fx, hit(1.4), JB + .06 + i * .172, .42 + .05 * i, (-.4, -.2, 0, .2, .4)[i]); put(fx, ring(210 + 30 * i), JB + .06 + i * .172, .12)
for i in range(6): put(fx, ring(470 + 40 * (i % 3)), RL + .02 + i * .3, .14, (-.3, .3)[i % 2])
for i in range(16): put(fx, hammer(620 + 30 * (i % 5)), RL + .05 + i * .115 + rng.random() * .03, .05, rng.uniform(-.7, .7))
put(fx, fade(steps(SB - RL, 2.2, 6, 4, .8), .05, .1), RL, .09); cut(SB, .3); count(W(22.25), 2.2, 34); put(fx, whoosh(2.2, 150, 2600, .9), W(24.75) - 2.0, .22); put(fx, hit(2.6), W(24.75), .75); put(fx, ring(392), W(24.75), .22); put(fx, chime(784, 2.6), W(24.75), .06)
# ---- 3. the Golden Blowpipe; the hunter ----
cut(GB, .25); put(fx, fade(chuff(SU - GB + .1, 4.4, 3.6), .3, .15), GB, .30, -.1); put(fx, whistle(1.4), GB + .35, .17, -.2); put(fx, fade(clack(SU - GB, 11), .4, .1), GB, .15); put(fx, hiss(1.2), SU - 1.1, .05, -.2); put(amb, murmur(SU - GB, 21), GB, .05)
cut(SU, .25); put(fx, fade(steps(1.2, 1.4, 1, 6), .05, .1), SU + .2, .05); pf = fade(filt(noise(.16), 500, 4200), .004, .12); put(fx, pf, W(33.3), .28); put(fx, whoosh(.4, 900, 5200, .3), W(33.3) + .03, .10, .3)
# ---- 4. December 1941 ----
put(fx, whoosh(.9, 70, 1500), DR - .5, .4); put(fx, boom(2.8, 34), DR, .55); put(fx, fade(engine(LT - DR, 27, 3), .4, .6), DR, .055, .2); put(fx, thunder(3.6, 5), DR + .6, .16); put(fx, thunder(3.2, 8), DR + 2.6, .16)
put(fx, fade(rush(1.6, 200, 3800, 4), .1, .9), W(37.4), .022); put(fx, hit(2.0), W(37.21), .4); put(fx, fade(steps(1.8, 2.8, 5, 8), .1, .2), LT - 1.8, .08)
cut(LT, .3); [put(fx, tick(1500), LT + .25 + k * .25, .05) for k in range(5)]
for i, o in enumerate((-.04, 0, .09, .2)): put(fx, snap(), BL + o, .9, (-.4, 0, .3, -.2)[i])
put(fx, hit(3.0), BL, 1.35); put(fx, thunder(4.2, 21), BL + .02, 1.1); put(fx, groan(1.7, 70, (14, 60), 9), BL + .15, .22, -.2); put(fx, crash(2.6, 120), BL + .35, .42); put(fx, boom(2.0, 38), BL + 1.4, .9); put(fx, fade(rush(1.8, 120, 5200, 9), .03, 1.4), BL + 1.4, .09)
for i in range(16): put(fx, clang(200 + 600 * rng.random(), .8), BL + .5 + 1.6 * rng.random(), .07, rng.uniform(-.8, .8))
# ---- 5. another line; the rails go ----
cut(SM, .3); put(fx, whoosh(1.6, 120, 2000, .8), W(43.4) - 1.3, .25); put(fx, pencil(W(46.3) - W(43.6), 6) * .6, W(43.6), .05); put(fx, hit(2.2), W(46.3), .5); count(W(45.16), .8, 20)
cut(BS, .3)
for i, o in enumerate((.25, .95, 1.6, 2.2)): put(fx, groan(.7, 170 + 30 * i, (8, 34), i + 5), BS + o, .11, (-.4, .4, -.1, .3)[i]); put(fx, ring(300 + 50 * i), BS + o + .45, .15, (-.4, .4, -.1, .3)[i])
put(fx, fade(steps(KP - BS, 1.7, 5, 4, .8), .05, .1), BS, .06); put(fx, whoosh(.9, 80, 2200, .8), KP - .3, .35); put(fx, groan(1.4, 92, (10, 44), 15), KP + .3, .14); put(fx, hit(2.4), W(51.51), .6)
for i in range(9): put(fx, ring(rng.uniform(260, 520)), CB + .05 + i * .135, .09, rng.uniform(-.7, .7))
put(fx, fade(steps(MT - CB, 2.2, 6, 8, .8), .05, .1), CB, .09); cut(MT, .25); put(fx, fade(chuff(HN - MT + .1, 2.2, 3.0), .05, .15), MT, .26, .3); put(fx, hiss(.9), MT + .05, .05, .3); put(fx, fade(clack(HN - MT, 5.5), .1, .1), MT, .14)
cut(HN, .3); put(fx, whoosh(1.3, 200, 3600, .6), HN + .05, .25); put(fx, hit(2.0), W(55.35), .5); put(fx, whoosh(1.1, 200, 3600, .6), W(55.4), .25); put(fx, hit(2.0), W(56.4), .5)
# ---- 6. and people ----
put(fx, boom(2.6, 34), OR, .4); put(fx, fade(clack(MA - OR + .3, 7), .2, .4), OR, .13); put(fx, whistle(1.5), OR + .12, .035, .5); cut(MA, .2)
for i in range(13): put(fx, pick() if i % 3 else hammer(560), MA + .15 + i * .26 + rng.random() * .06, .045, rng.uniform(-.6, .8))
put(fx, boom(3, 31), SP, .5); put(fx, chime(311, 3.2), SP + .1, .04)
# ---- 7. empty; put back ----
cut(KS, .22); put(fx, fade(filt(noise(DA - KS), 200, 1500), .6, .4), KS, .02); cut(DA, .22); put(fx, fade(steps(PS - DA, 1.9, 6, 9, .8), .05, .1), DA, .13); cut(PS, .3)
for i in range(7): put(fx, ring(430 + 35 * (i % 4)), PS + .03 + i * .385, .20, (-.3, .3)[i % 2])
for i in range(20): put(fx, hammer(600 + 28 * (i % 6)), PS + .1 + i * .13 + rng.random() * .03, .07, rng.uniform(-.7, .7))
put(fx, whoosh(1.2, 150, 3600, .85), N53 - 1.0, .4); put(fx, hit(2.6), N53 + .02, .75); put(fx, whistle(1.7), N53 + .2, .20, .1); put(fx, fade(chuff(SN - N53 + .1, 6.2, 6.6), .05, .2), N53, .34); put(fx, fade(clack(SN - N53, 21), .05, .2), N53, .20)
cut(SN, .25); put(fx, fade(chuff(JG - SN, 3.4, 1.6), .05, .3), SN, .26, .3); put(fx, whistle(.9), SN + .5, .10, .3); put(amb, murmur(JG - SN + .2, 31) * 1.2, SN, .11); put(fx, hiss(1.5), SN + 1.3, .06, .3); put(fx, bikebell(), SN + .95, .03, -.4)
# ---- 8. today ----
cut(JG, .3); put(fx, hit(2.0), JG + .02, .4); put(fx, fade(engine(BW - JG + .3, 34, 5), .3, .4), JG, .06); put(fx, fade(clack(BW - JG, 24), .3, .3), JG, .15); put(fx, fade(horn(330, .9) + .8 * horn(392, .9), .05, .3), JG + .6, .045, .2)
put(fx, fade(clack(AK - BW + .1, 16) * 1.2, .05, .15), BW, .24); cut(AK, .25)
P0 = W(86.7); put(fx, whoosh(1.4, 60, 1600, .9), P0 - 1.2, .45); d = DUR - P0; e = np.exp(-((T(d) - .5) / 1.7) ** 2) + .32 * np.exp(-((T(d) - 3) / 2.4) ** 2); put(fx, (clack(d, 21, 1.3) + engine(d, 36, 9, .5))[:len(e)] * e, P0, .34, .2); put(fx, hit(2.6), CARD, .45); put(fx, chime(523, 2.8), CARD + .05, .06)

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

#!/usr/bin/env python3
"""Music, sound effects and final mix for the sunken warships film. Everything is synthesised here (no samples, no copyright);
only the voice is a recording. Output: renders/mix.wav (48 kHz stereo). All times are film seconds."""
import os, re, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(f"{R}/renders", exist_ok=True)
js = open(f"{R}/assets/timing.js").read(); LEAD = float(re.search(r"LEAD = ([\d.]+)", js)[1])
GAPS = [tuple(map(float, x)) for x in re.findall(r"\[([\d.]+), (-?[\d.]+)\]", re.search(r"GAPS = \[(.*?)\];", js)[1])]; PAUSES = GAPS; DUR = round((LEAD + 79.84 + sum(d for _, d in GAPS) + 3.9) * 10) / 10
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
RW0, RW1 = W(11.87) + .1, W(13.69) + .25
CUT = {n: (round(W(float(a)) * 30) / 30 if float(a) else 0.0) for n, a in re.findall(r'\["(\w+)", "\w+", ([\d.]+)\]', js)}
TJ, UN, KB, LY, RP, LG, PS, BM, TO, KN, K1, K2, SU, KU, BD, P13, BH, LT, CK, KR, GD, DS, KI, AK = [CUT[k] for k in ("tajuk", "undur", "kb", "layar", "repulse", "langit", "pesawat", "bom", "torpedo", "kena", "karam1", "karam2", "sunyi", "kubur", "bendera", "2013", "badan", "letup", "cengkam", "korek", "geladak", "disyaki", "kini", "akhir")]
TI = W(9.0) + .05; CARD = W(79.84) + .15; BT = W(31.35) + .12; TD = W(32.72); HT = KN - .22; PG = W(50.95); EX = W(57.0); VA = W(77.5); SF = RW1 - .38 # SF: the hull breaks the surface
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
BAR = (HT - RW1) / 8; BEAT = BAR / 4; pad, bell, bass, drum, arp = bus(), bus(), bus(), bus(), bus()
A = lambda t: next(v for e, v in [(W(5.4), "ask"), (TJ, "sad"), (RW0, "ask"), (RW1, "hook"), (KB - .05, "warm"), (LY, "probe"), (LG, "open"), (PS, "wait"), (BM, "build"), (KN, "storm"), (HT + 1.4, "none"), (K2, "ask"), (SU, "sad"), (KU, "none"), (P13, "calm"), (BH, "wait"), (LT, "probe"), (CK, "ask"), (KR, "probe"), (GD, "build"), (DS, "probe"), (KI, "wait"), (AK, "sad"), (VA, "open"), (CARD, "warm"), (999, "end")] if t < e)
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
music *= curve([(0, 0), (.3, .8), (TJ, .9), (RW0 - .2, 1), (RW0, .25), (RW1 - .1, .2), (RW1 + .1, 1.1), (KB, .9), (LY, 1), (LG, 1), (PS, .8), (BM, 1), (HT - .1, 1), (HT + .05, .25), (K1 + .6, .7), (K2, .9), (SU - .3, .8), (SU + .2, .35), (KU, .5), (BD, .9), (P13, .9), (PG, .5), (BH, .85), (EX, .7), (EX + .1, .3), (CK, .8), (KR, .95), (DS, .8), (KI, .8), (AK, .9), (VA, 1.05), (CARD, 1.1), (DUR - 1.7, .75), (DUR, 0)])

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
# ---- under water ----
def breath(n, seed=1): # a diver: a dry breath in through the valve, then a burst of bubbles going up
    r = np.random.default_rng(seed); out = np.zeros(int(n * 3.3 * SR))
    for i in range(n):
        d = 1.0; a = fade(filt(r.standard_normal(int(d * SR)), 900, 3600), .18, .2) * .35 + fade(filt(r.standard_normal(int(d * SR)), 300, 900), .2, .2) * .25; o = int(i * 3.3 * SR); out[o:o + len(a)] += a
        for _ in range(95): dd = r.uniform(.03, .1); t = T(dd); f = r.uniform(180, 900); c = np.sin(2 * np.pi * (f * t + f * 2.2 * t * t)) * np.sin(np.pi * t / dd) * r.uniform(.15, 1); k = o + int((1.25 + r.random() ** 1.5 * 1.5) * SR); c = c[:max(0, len(out) - k)]; out[k:k + len(c)] += c * .5
    return out
def sub(d, seed=1): r = np.random.default_rng(seed); t = T(d); return filt(r.standard_normal(len(t)), 24, 110) * 2.4 * (1 + .4 * np.sin(2 * np.pi * .21 * t)) + filt(r.standard_normal(len(t)), 110, 420) * .5
def splash(d=3.2, seed=1): # a tall column of water: crack, roar, then rain coming back
    r = np.random.default_rng(seed); t = T(d); n = r.standard_normal(len(t)); return (filt(n, 40, 260) * 2.2 * np.exp(-t * 2.4) + filt(n, 300, 2400) * np.exp(-t * 2.0) + filt(n, 1800, 8000) * .5 * (np.exp(-t * 5) + .5 * np.exp(-((t - 1.5) / .6) ** 2))) * np.minimum(1, t / .01)
def muffled(d=4.5, seed=1): # an explosion heard through water: a hard thud, then a long bubble pulse
    r = np.random.default_rng(seed); t = T(d); n = r.standard_normal(len(t)); return filt(n, 22, 150) * 4 * np.exp(-t * 1.5) + filt(n, 150, 900) * 1.6 * np.exp(-t * 9) + 1.3 * np.sin(2 * np.pi * (31 * t + 2.5 * (1 - np.exp(-t * 14)))) * np.exp(-t * 1.6) + .8 * filt(r.standard_normal(len(t)), 90, 700) * np.exp(-((t - .9) / .55) ** 2)
def bombers(d, seed=1): # many pairs of radial engines, slightly out of step
    r = np.random.default_rng(seed); t = T(d); y = np.zeros(len(t))
    for i in range(16): f = r.uniform(84, 99); y += sum(np.sin(2 * np.pi * f * k * t + r.random() * 6) / k ** 1.05 for k in range(1, 9)) * (.7 + .3 * np.sin(2 * np.pi * r.uniform(.2, .8) * t + i))
    return filt(y / 9 + .35 * filt(r.standard_normal(len(t)), 80, 700), 50, 1500)
def fall(d): t = T(d); u = t / d; return fade(np.sin(2 * np.pi * np.cumsum(1500 - 900 * u ** 1.3) / SR) * .5 + filt(noise(d)[:len(t)], 700, 3200) * .25, .15, .02) * (.35 + .65 * u)
def flak(d, seed=3): # guns, far off
    r = np.random.default_rng(seed); y = np.zeros(int((d + 1) * SR))
    for k in np.arange(0, d, .13): c = filt(r.standard_normal(int(.5 * SR)) * np.exp(-T(.5) * r.uniform(9, 20)), 60, r.uniform(500, 1400)); i = int((k + r.uniform(0, .1)) * SR); y[i:i + len(c)] += c * r.uniform(.2, 1)
    return y
def chain(d, seed=2): # cables and steel under load
    r = np.random.default_rng(seed); y = np.zeros(int((d + .4) * SR))
    for k in np.arange(0, d, .085): c = clang(r.uniform(420, 1300), .3) * r.uniform(.15, .6); i = int((k + r.uniform(0, .04)) * SR); y[i:i + len(c)] += c
    return y
# ---- air of each place: the sea above, the deep below ----
UW = [(0, 1), (SF - .2, 1), (SF, 0), (KU - .35, 0), (KU - .2, 1), (KR - .03, 1), (KR, 0), (KI - .02, 0), (KI, 1), (AK - .05, 1), (AK, 0), (DUR, 0)]
for ch in (0, 1): amb[ch] += sub(DUR, 11 + ch)[:N] * curve(UW) * .085
SEA = [(0, 0), (SF - .1, 0), (SF + .1, 1.1), (KB - .05, 1), (KB, 0), (LY, 0), (LY + .05, 1.1), (LG + .8, 1), (PS - .1, .15), (PS, 0), (BM, 0), (BM + .1, .6), (TO, 1), (K1, 1.1), (SU - .1, 1.1), (SU + .2, .55), (KU - .4, .55), (KU - .2, 0), (KR - .02, 0), (KR, 1), (GD, .7), (KI - .03, .6), (KI, 0), (AK, 0), (AK + .1, .8), (DUR - 1.5, .8), (DUR, 0)]
bed(90, 900, .07, SEA, .35 + .65 * swell(.23, 1)); bed(900, 5200, .022, SEA, .25 + .75 * swell(.23, 1.5) ** 2)
WIND = [(0, 0), (LG, 0), (LG + 1.5, .9), (PS, 1.2), (BM - .1, 1.2), (BM + 1, .7), (TO, 0), (DUR, 0)]; bed(200, 1100, .045, WIND, .6 + .4 * swell(.31)); bed(70, 340, .035, [(0, 0), (KB - .02, 0), (KB + .05, .8), (LY - .05, .8), (LY, 0), (DUR, 0)])
# ---- 1. the wreck, and how it goes ----
put(amb, breath(3, 4), .1, .15, -.25); put(fx, boom(3.2, 30), 0.02, .55); put(fx, groan(2.4, 62, (5, 14), 4), .4, .07, .3); count(W(3.12), .9, 20); put(fx, hit(1.8), W(3.95), .35)
put(fx, groan(2.9, 78, (6, 26), 6), W(5.5), .16); put(fx, fade(muffled(4.0, 3), .5, 1.5), W(5.9), .30); put(fx, chain(1.8, 9), W(6.0), .035)
for i in range(14): put(fx, filt(clang(rng.uniform(140, 420), 1.1), None, 1400), W(5.8) + 2.3 * (i / 14) ** .8, .10 * (1 - i / 20), rng.uniform(-.7, .7))
put(fx, whoosh(.6), TI - .45, .45); put(fx, hit(2.4), TI + .02, 1.0); put(amb, breath(1, 8), TI + .5, .12, .2)
for i in range(26): put(fx, filt(noise(.035), 900 + rng.random() * 3000, 9000) * np.exp(-T(.035) * 40), RW0 - .42 + i * .025 + rng.random() * .012, .3 * (1 - i / 40), rng.uniform(-.9, .9))
rewind(RW0, RW1); put(fx, groan(1.6, 70, (8, 40), 12), RW0 + .5, .16); put(fx, splash(3.4, 5), SF - .05, .30); put(fx, hit(2.6), SF, .55); put(fx, fade(filt(sum(np.sign(np.sin(2 * np.pi * f * T(1.7))) for f in (147, 185)), 100, 900), .12, .5), RW1 + .35, .05, .2) # ship's horn
# ---- 2. December 1941 ----
cut(KB, .3); put(fx, hit(2.0), W(16.12), .4); put(fx, thunder(3.0, 5), W(16.4), .10); put(fx, whoosh(1.5, 120, 2000, .9), W(16.0), .16); put(fx, chime(523, 2), W(18.24), .05, .3); put(fx, whoosh(1.4, 120, 2000, .8), W(18.3), .12, .3)
cut(LY, .3); put(fx, boom(2.6, 34), LY, .5); put(fx, fade(engine(LG - LY, 19, 3, .9), .2, .3), LY, .06); put(fx, fade(rush(LG - LY + .5, 160, 4200, 6), .1, .4), LY, .035); cut(RP, .12); put(fx, hit(1.8), RP - .06, .16)
put(fx, whoosh(2.6, 120, 1800, .6), LG + .5, .25); put(fx, boom(3, 29), LG + 1.6, .35)
# ---- 3. the attack ----
b0 = bombers(KN - PS + .2, 4); put(fx, fade(b0, 1.0, .3) * np.interp(np.arange(len(b0)) / SR, [0, .6, BM - PS, TO - PS, TO - PS + .1, KN - PS], [.5, 1, 1, .5, 1.3, .8]), PS - .1, .075); count(W(28.3), 1.0, 24); put(fx, hit(2), PS, .4)
cut(BM, .25)
for i in range(6): put(fx, fall(BT - BM - .1), BM + .02 + i * .05, .05, (-.7, -.4, -.1, .2, .5, .8)[i])
for i in range(7): put(fx, splash(2.6, 20 + i), BT + i * .055, .20, (-.6, .6, -.3, .4, 0, -.7, .7)[i]); put(fx, boom(2.2, 38), BT + i * .055, .30)
put(fx, hit(2.6), BT + .22, .9); put(fx, thunder(3.0, 12), BT + .2, .3); put(fx, flak(KN - PS, 5), BM, .09, .3)
put(fx, fade(rush(.5, 200, 3000, 2), .02, .3), TD + .95, .05); e = engine(KN - TO, 44, 6); put(fx, fade(e, .05, .3), TO, .10, .2); put(fx, splash(1.4, 31), TD + 1.35, .12, .2); put(fx, fade(filt(noise(.9), 500, 2600), .3, .02), HT - .9, .06)
for o, g in ((0, 1.3), (.28, .8)): put(fx, hit(3.0), HT + o, g); put(fx, splash(4.0, 40 + int(o * 9)), HT + o, .55 * g); put(fx, thunder(3.4, 41), HT + o, .5 * g)
put(fx, groan(2.2, 64, (8, 34), 15), K1 - .1, .26); put(fx, fade(roar(SU - K1 + .6, 5, .7), .2, .9), K1, .085); put(fx, thunder(3.2, 17), K1 + .7, .14); put(fx, crash(2.4, 50), K1 + .9, .07)
put(fx, groan(3.0, 52, (6, 30), 19), K2 + .05, .30); put(fx, crash(3.0, 70), K2 + 1.0, .09); put(fx, boom(3.2, 28), K2 + 2.4, .5); put(fx, splash(3.0, 52), K2 + 2.2, .14); put(fx, fade(roar(1.6, 9, .5), .3, 1.1), SU - .4, .05)
put(fx, gong(48, 4.5), W(38.95), .14); put(fx, gong(36, 5), W(38.95), .16); put(fx, whoosh(.6, 90, 900, .4), KU - .5, .22); put(fx, fade(filt(noise(1.4), 60, 500), .05, 1.1), KU - .32, .12)
# ---- 4. the grave, and what was taken ----
put(amb, breath(3, 14), KU + .3, .15, -.3); put(fx, groan(2.6, 58, (4, 10), 22), KU + .6, .05, .4); put(fx, chime(660, 2.4), BD + .5, .035, .2); put(amb, breath(1, 19), BD + 2.9, .12, .2)
put(fx, whoosh(1.0, 60, 700, .8), PG - .9, .2); put(fx, muffled(3.2, 8), PG - .42, .40); put(fx, filt(clang(150, 1.6), None, 1600), PG - .3, .25, -.3); put(fx, filt(clang(118, 1.8), None, 1300), PG - .22, .22, .3); put(fx, hit(1.8), PG, .4)
cut(BH, .2)
for i in range(3): put(fx, muffled(2.6, 30 + i), BH + .12 + i * .5, .28, (-.3, .3, 0)[i]); put(fx, filt(crash(1.6, 40), None, 1500), BH + .2 + i * .5, .12)
cut(LT, .2); put(fx, hit(3.2), EX, 1.3); put(fx, muffled(5.0, 41), EX, .9); put(fx, filt(crash(3.0, 90), None, 1700), EX + .15, .22); put(amb, fade(breath(1, 23)[int(1.1 * SR):], .1, .5), EX + .5, .25)
cut(CK, .2); put(fx, chain(1.4, 5), CK + .05, .06, .1); put(fx, hit(2.2), CK + 1.0, .8); put(fx, filt(crash(2.4, 70), None, 1900), CK + 1.02, .22); put(fx, groan(1.9, 84, (10, 40), 27), CK + 1.3, .18); put(fx, chain(1.5, 7), CK + 1.7, .055)
# ---- 5. 2023; what is left; lost twice ----
cut(KR, .35); put(fx, fade(engine(DS - KR, 23, 9, .8), .3, .5), KR, .045, -.2); put(fx, fade(engine(GD - KR, 52, 10, .7), .3, .5), KR, .035, .4); put(fx, chime(587, 2), W(62.3), .05); put(fx, groan(.9, 150, (5, 12), 31), KR + 1.2, .04, .2)
cut(GD, .25); put(fx, crash(2.0, 26), GD + .1, .06); put(fx, ring(300), W(66.3), .10, -.2); put(fx, ring(340), W(66.5), .07, .2); cut(DS, .2); put(fx, boom(2.6, 32), DS + .1, .5)
cut(KI, .25); put(amb, breath(2, 33), KI + .1, .16, -.2); put(fx, boom(3.2, 29), W(72.1), .4); put(fx, chime(440, 3), W(72.2), .05); put(fx, gong(51, 4), W(72.2), .05)
put(fx, whoosh(1.0, 90, 1500, .9), AK - .9, .25); put(fx, boom(2.6, 33), AK, .45); put(fx, groan(2.0, 56, (4, 12), 37), AK + .9, .05)
put(fx, whoosh(2.6, 500, 6500, .35), VA - .1, .13); put(fx, boom(3.4, 28), VA + .1, .5)
for i in range(22): put(fx, chime(1046 * 2 ** (rng.integers(0, 12) / 12), 1.2), VA + .1 + i * .11, .012, rng.uniform(-.8, .8))
put(fx, hit(2.4), CARD, .5); put(fx, gong(60, 3.5), CARD, .10); put(fx, gong(67, 3), CARD + .6, .07); put(fx, gong(72, 3), CARD + 1.2, .07)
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
for a, b, g in ((23.75, 24.7, .5), (60.35, 61.25, .7)):  # soft words: pull everything else down a little more
    tt = np.arange(len(duck)) / SR; dip = 1 - (1 - g) * np.clip((tt - a) / .15, 0, 1) * np.clip((b - tt) / .25, 0, 1); duck = duck * dip; duckfx = duckfx * dip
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

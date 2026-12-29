#!/usr/bin/env python3
"""Sound for the floating mosque film: no music, every action has its own sound. All effects are synthesised here (no samples); only the voice is a recording.
Output: renders/mix.wav (48 kHz stereo). All times are film seconds; W(x) turns a voice second into a film second."""
import os, re, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(f"{R}/renders", exist_ok=True)
js = open(f"{R}/assets/timing.js").read(); DUR = float(re.search(r"DUR = ([\d.]+)", js)[1]); LEAD = float(re.search(r"LEAD = ([\d.]+)", js)[1])
PAUSES = [tuple(map(float, x)) for x in re.findall(r"\[([\d.]+), (-?[\d.]+)\]", re.search(r"PAUSES = \[(.*?)\];", js)[1])]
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
def curve(p): return np.interp(np.arange(N) / SR, [a for a, _ in p], [b for _, b in p])
W = lambda o: LEAD + o + sum(max(d, min(0, t - o)) if d < 0 else d * (o > t) for t, d in PAUSES)
CUT = {n: 0.0 if t <= 0 else round(W(t) * 30) / 30 for n, t in ((a, float(b.replace("-LEAD", "-1"))) for a, b in re.findall(r'\["(\w+)", ([-\w.]+)\]', re.search(r"CUTS = \[(.*?)\]\.map", js)[1]))}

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

def creak(d=1.4, f0=90, f1=150): # steel under load: a slow stick-slip train through metal resonances
    t = T(d); r = np.interp(t, [0, d * .5, d], [16, 38, 20]) * (1 + .25 * np.interp(t, np.linspace(0, d, 12), rng.standard_normal(12))); ph = np.cumsum(r) / SR; im = np.diff(np.floor(ph), prepend=0) * (0.6 + 0.4 * rng.random(len(t))); y = np.zeros(len(t))
    for f, q in ((f0 * 2.1, 14), (f1 * 3.3, 18), (f0 * 7.7, 26), (f1 * 11, 34)): k = T(.2); y += fftconvolve(im, np.sin(2 * np.pi * f * k) * np.exp(-k * q))[:len(t)]
    return fade(y / (np.abs(y).max() + 1e-9), .15, .35)
def slide(d=.5, bright=1.0): # steel shoe on a polished rail
    t = T(d); e = np.sin(np.pi * np.linspace(0, 1, len(t))) ** .8; y = filt(noise(d), 700, 5200 * bright) * .8 + filt(noise(d), 120, 420) * 1.1; y += .25 * np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, d], [520, 760])) / SR); return y * e
def clunk(f=130): y = boom(.5, 70) * .8; c = clang(f * 2.4, .5) * .35; y[:len(c)] += c; k = filt(noise(.05) * np.exp(-T(.05) * 70), 300, 6000); y[:len(k)] += k; return y
def rumble(d): return fade(filt(noise(d), 24, 95), .3, .5) * 3
def stones(d, n): 
    y = np.zeros(int((d + .3) * SR))
    for _ in range(n): f = rng.uniform(500, 2600); k = T(.07); i = int(rng.random() * d * SR); y[i:i + len(k)] += (np.sin(2 * np.pi * f * k) * .5 + filt(noise(.07), 400, 5000)[:len(k)]) * np.exp(-k * rng.uniform(55, 120)) * rng.uniform(.15, 1) ** 2
    return y
def drill(d): t = T(d); y = filt(noise(d), 60, 900) * (1 + .6 * np.sin(2 * np.pi * 11 * t)) + .5 * sum(np.sin(2 * np.pi * 47 * k * t + k) / k for k in (1, 2, 3, 5)); return fade(y, .15, .25)
def gust(d): t = np.linspace(0, 1, int(d * SR)); return (filt(noise(d), 160, 700) + .5 * filt(noise(d), 700, 2400) * t) * np.sin(np.pi * t) ** 1.4
def step(): k = T(.09); return (filt(noise(.09), 90, 1300)[:len(k)]) * np.exp(-k * 55)
def bell(d=.5): t = T(d); return (np.sign(np.sin(2 * np.pi * 9 * t)) * .5 + .5) * sum(np.sin(2 * np.pi * f * t) * a for f, a in ((1250, 1), (2510, .5), (3790, .3)))
C = CUT; E = 0.06
def bed(segs): # [(from, to, gain)]
    p = [(0, 0)]; 
    for a, b, g in segs: p += [(max(0, a - E), 0), (a, g), (b - E, g), (b, 0)]
    return curve(sorted(p))
def st(lo, hi): return np.stack([filt(noise(DUR), lo, hi)[:N] for _ in (0, 1)])
air = st(70, 520); hiss = st(1200, 6500); low = st(28, 110); wnd = st(170, 620) * (1 + .5 * np.sin(2 * np.pi * .43 * T(DUR)[:N]))
def carhorn(d=.35, f=420): t = T(d); return fade(filt(sum(np.sign(np.sin(2 * np.pi * f * m * t)) * a for m, a in ((1, 1), (1.26, .8))), 350, 3200), .012, .05) * .5
def idle(d, f=27): # many engines ticking over
    t = T(d); y = np.zeros(len(t))
    for k in range(6): g = f * rng.uniform(.8, 1.35); p = 2 * np.pi * np.cumsum(g * (1 + .03 * np.sin(2 * np.pi * rng.uniform(.2, .7) * t + k))) / SR; y += sum(np.sin(p * h + k * h) / h ** .8 for h in (1, 2, 3, 4, 6))
    return fade(filt(y, 40, 420) * .22 + filt(noise(d), 90, 700) * .3, .12, .12)
def bike(d=1.3, f0=95, f1=170): t = T(d); f = np.interp(t, [0, d * .55, d], [f0, f1, f1 * .72]); p = 2 * np.pi * np.cumsum(f) / SR; y = sum(np.sin(p * h + h) / h ** .7 for h in range(1, 9)) * (1 + .3 * np.sin(p / 2)); return filt(y, 90, 2600) * np.sin(np.pi * np.linspace(0, 1, len(t))) ** 1.6 * .5
def train(d=2.2, pk=.5, f=300): # rolling steel, motor whine and rail joints, passing at pk
    t = T(d); x = np.linspace(0, 1, len(t)); e = np.exp(-((x - pk) / .26) ** 2); dop = 1.07 - .14 * ss_(x, pk - .18, pk + .18); y = filt(noise(d), 60, 480) * 1.3 + filt(noise(d), 600, 3800) * .45; p = 2 * np.pi * np.cumsum(f * dop) / SR; y += .22 * (np.sin(p) + .6 * np.sin(2.51 * p) + .3 * np.sin(4.02 * p)); y *= e
    for q in np.arange(.12, d - .1, .27): put1(y, filt(noise(.06) * np.exp(-T(.06) * 55), 120, 1800) * 1.6 * np.exp(-((q / d - pk) / .28) ** 2), q); put1(y, filt(noise(.06) * np.exp(-T(.06) * 55), 120, 1800) * 1.3 * np.exp(-((q / d - pk) / .28) ** 2), q + .07)
    return y
def ss_(x, a, b): k = np.clip((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)
def put1(y, z, t): i = int(t * SR); j = min(len(y), i + len(z)); y[i:j] += z[:j - i]
def drip(f=1100, d=.5): t = T(d); return np.sin(2 * np.pi * np.interp(t, [0, .05, d], [f, f * 1.9, f * 2.0]) * t) * np.exp(-t * 26) * np.minimum(1, t / .002)
def bubbles(d, n, lo=90, hi=420): # thick liquid
    y = np.zeros(int((d + .3) * SR))
    for _ in range(n): f = rng.uniform(lo, hi); L = rng.uniform(.05, .16); k = T(L); i = int(rng.random() * d * SR); y[i:i + len(k)] += np.sin(2 * np.pi * np.cumsum(np.linspace(f, f * 1.7, len(k))) / SR) * np.sin(np.pi * k / L) ** 1.5 * rng.uniform(.2, 1)
    return y
def pourm(d, lo=120, hi=1700): return fade(filt(noise(d), lo, hi) * (1 + .6 * np.interp(T(d), np.linspace(0, d, int(d * 26)), rng.standard_normal(int(d * 26)))), .1, .12) * .55 + bubbles(d, int(60 * d))[:int(d * SR)] * .5
def tbm(d): # the big machine: slow heavy motor with grinding rock
    t = T(d); y = sum(np.sin(2 * np.pi * f * t * (1 + .004 * np.sin(2 * np.pi * .7 * t)) + f) * a for f, a in ((31, 1), (62, .8), (93, .4), (155, .25), (310, .1))); y += filt(noise(d), 80, 1100) * (.55 + .4 * np.sin(2 * np.pi * 3.1 * t) ** 2); return fade(y, .25, .2) * .6
def beep(f=2350, d=.11): return fade(np.sin(2 * np.pi * f * T(d)), .004, .02)
def door(): # two soft tones and the doors
    y = np.zeros(int(1.1 * SR))
    for i, f in enumerate((988, 784)): t = T(.4); put1(y, np.sin(2 * np.pi * f * t) * np.exp(-t * 9) * .7, i * .16)
    put1(y, fade(filt(noise(.5), 500, 4500), .12, .2) * .35, .42); put1(y, clunk(150) * .5, .86); return y
def pumpm(d): t = T(d); g = np.maximum(0, np.sin(2 * np.pi * 1.9 * t)) ** 2; return fade(filt(noise(d), 50, 380) * g * 2.2 + .5 * motor(d), .1, .15)
C = CUT; E = 0.05
def bed(segs): # [(from, to, gain)]
    p = [(0, 0)]
    for a, b, g in segs: p += [(max(0, a - E), 0), (a, g), (b - E, g), (b, 0)]
    return curve(sorted(p))
def st(lo, hi): return np.stack([filt(noise(DUR), lo, hi)[:N] for _ in (0, 1)])
def thunder(d=2.6): # dry crack, then the roll
    y = np.zeros(int(d * SR)); t = T(d)
    for q in (0, .018, .05, .085, .15, .21): put1(y, filt(noise(.12) * np.exp(-T(.12) * 38), 300, 9000) * rng.uniform(.6, 1.2), q)
    return y + filt(noise(d), 35, 420) * np.exp(-t * 1.5) * (1 + .7 * np.interp(t, np.linspace(0, d, 22), rng.standard_normal(22))) * 1.5 + boom(d, 38) * .9
def siren(d): t = T(d); f = 620 + 260 * np.sin(2 * np.pi * .9 * t - 1.2); p = 2 * np.pi * np.cumsum(f) / SR; return fade(filt(sum(np.sin(p * h) / h for h in (1, 2, 3, 4)), 300, 3600), .06, .1)
def hyd(d): t = T(d); return fade(filt(noise(d), 1500, 6500) * .35 + motor(d) * .35 + .18 * np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, d], [180, 290])) / SR), .05, .1)
def crack(): k = T(.16); return filt(noise(.16) * np.exp(-k * 60), 500, 7000) + .4 * np.sin(2 * np.pi * 210 * k) * np.exp(-k * 45)
def waves(a, b, g, lo=120, hi=1500, per=2.3): # slow swell of water noise, wide
    d = b - a; t = T(d)
    for p in (-.7, 0, .7): y = filt(noise(d), lo, hi) * (.45 + .55 * np.sin(2 * np.pi * t / per + p * 3 + rng.random()) ** 2); put(fx, fade(y, .06, .08), a, g, p)
def splash(d=1.4): t = T(d); y = filt(noise(d), 180, 5200) * np.exp(-t * 3.2) * np.minimum(1, t / .015) + .5 * filt(noise(d), 60, 420) * np.exp(-t * 2.2); y += bubbles(d, 50, 200, 900)[:len(t)] * .25; return y
def under(d): t = T(d); return fade(filt(noise(d), 25, 210) * 1.5 + .35 * np.sin(2 * np.pi * 52 * t + 2 * np.sin(2 * np.pi * .3 * t)), .06, .1) # the dull weight of deep water
def muf(y, hi=520): return filt(y, None, hi) * 1.6
def groan(d=1.8, f=48): t = T(d); k = f * (1 + .22 * np.sin(2 * np.pi * .55 * t) + .05 * np.interp(t, np.linspace(0, d, 14), rng.standard_normal(14))); p = 2 * np.pi * np.cumsum(k) / SR; return fade(filt(sum(np.sin(p * h + h) / h ** .7 for h in range(1, 12)), 60, 1100), .25, .5) * .4
def diesel(d, f=38): t = T(d); p = 2 * np.pi * np.cumsum(f * (1 + .01 * np.sin(2 * np.pi * .5 * t))) / SR; return fade((sum(np.sin(p * h + h) / h ** .8 for h in range(1, 9)) * (1 + .5 * np.sin(p / 2)) * .35 + filt(noise(d), 80, 500) * .4), .08, .12)
def rain(d): return fade(filt(noise(d), 1500, 9000), .05, .06)
def weld(d): t = T(d); return fade(filt(noise(d), 1800, 8000) * (rng.random(len(t)) > .35) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 100 * t))), .02, .03)
air = st(90, 700); hiss = st(1400, 6500); low = st(28, 120); wnd = st(170, 620) * (1 + .5 * np.sin(2 * np.pi * .43 * T(DUR)[:N]))
def L(k): ks = list(C); i = ks.index(k); return (C[ks[i + 1]] if i + 1 < len(ks) else DUR) - C[k]
def span(k): return C[k], C[k] + L(k)
def ticks(t, n=9, g=.09, f=1300):
    for i in range(n): put(fx, tick(f + 80 * i), t + i * .055, g)
def drop(k, lo=90, hi=1100, g=.4): put(fx, whoosh(.7, lo, hi, .7), C[k] - .4, g) # a short push into the next shot
def hum(d, f0, f1): t = T(d); p = 2 * np.pi * np.cumsum(np.interp(t, [0, d], [f0, f1])) / SR; return fade(sum(np.sin(p * h + h) / h ** 1.3 for h in range(1, 7)), .1, .1) * .5
amb += wnd * bed([(*span(k), g) for k, g in (("1", .7), ("2", .6), ("3", .8), ("4", .6), ("5", .6), ("6", .6), ("7", .8), ("8", .6), ("9", .8), ("11", 1.2), ("15", .6), ("16", .8), ("17", .5), ("21", .5), ("24", .7), ("25", .7), ("27", .7))]) * .045
amb += air * bed([(*span(k), g) for k, g in (("4", .8), ("5", .8), ("6", .8), ("17", .9), ("21", .8), ("23", .7), ("27", .6))]) * .035
amb += low * bed([(*span(k), g) for k, g in (("12", .9), ("13", .9), ("14", .9), ("18", .8), ("19", .8), ("20", .8), ("23", .5))]) * .10
def lap(a, d, g): # small lake waves against concrete
    waves(a, a + d, g, 260, 1500, 1.7)
    for _ in range(int(d * 3)): put(fx, drip(rng.uniform(420, 900), .25), a + rng.random() * d, g * .9, rng.uniform(-.8, .8))
def bird(f=2900, n=4): # a few short sweeps
    y = np.zeros(int(1.2 * SR))
    for i in range(n): t = T(.09); put1(y, np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, .045, .09], [f, f * 1.28, f * 1.02])) / SR) * np.sin(np.pi * t / .09) ** 2, i * .13 + rng.random() * .03)
    return y
def cave(d, n): # drops falling in a wide, low, wet room
    for _ in range(n): t = d[0] + rng.random() * d[1]; f = rng.uniform(700, 1700); p = rng.uniform(-.8, .8); put(fx, drip(f, .4), t, .17, p); put(fx, drip(f, .4), t + .19, .06, -p)
def suck(d): t = np.linspace(0, 1, int(d * SR)); return (filt(noise(d), 90, 900) * (1 - t * .4) + bubbles(d, int(80 * d), 110, 700)[:len(t)] * .5) * np.sin(np.pi * t ** .8) ** .7
def flap(d=.35): t = T(d); return filt(noise(d), 700, 6000) * np.exp(-t * 9) * (.5 + .5 * np.sin(2 * np.pi * 34 * t) ** 2)
def paper(): k = T(.22); return filt(noise(.22), 1800, 8000) * np.sin(np.pi * k / .22) ** 2 * (.6 + .4 * np.sin(2 * np.pi * 47 * k))
def bang(f=200): k = T(.12); y = np.zeros(int(.6 * SR)); put1(y, filt(noise(.12) * np.exp(-k * 45), 250, 5000), 0); put1(y, clang(f, .5) * .45, 0); return y
for k, g in (("1", .08), ("2", .06), ("5", .05), ("6", .05), ("7", .08), ("8", .08), ("9", .07), ("15", .05), ("16", .06), ("24", .08), ("25", .07)): lap(C[k], L(k), g)
for k, t, f, p in (("1", .2, 2900, .6), ("2", .5, 3300, -.6), ("7", 1.4, 2700, .7), ("9", .3, 3100, -.6), ("15", .4, 3000, .6), ("16", 1.2, 3400, -.5), ("25", .5, 2900, .6), ("27", 1.0, 3100, -.6)): put(fx, bird(f, 3 + int(rng.random() * 3)), C[k] + t, .035, p)
# 1: a mosque on still water, and the water goes
put(fx, hit(2.2), 0, .42); put(fx, suck(1.75), .5, .55); put(fx, whoosh(1.7, 60, 900, .6), .5, .34); cave((1.5, .8), 6); put(fx, boom(1.4, 34), 1.95, .42)
# 2: white paint off, concrete under it
drop("2"); d = L("2"); put(fx, slide(d * .8, .7), C["2"] + .1, .16); put(fx, pourm(d * .85, 500, 4200), C["2"] + .1, .12); put(fx, clunk(90), C["2"] + d * .82, .40)
# 3: on the water, and down
d = L("3"); put(fx, splash(1.4), C["3"], .42); put(fx, hit(1.8), C["3"] + .02, .42); put(fx, groan(1.7, 40), C["3"] + .1, .42); put(fx, bubbles(d - .2, 150, 70, 420), C["3"] + .2, .32); put(fx, pourm(d, 70, 700), C["3"] + .1, .26); put(fx, boom(1.4, 31), W(5.80), .55)
# 4: five blows of the hammer
d = L("4"); drop("4", 60, 800, .4); put(fx, diesel(d), C["4"], .20, .2)
for i in range(6):
    t = C["4"] + (i - .35) * d / 5
    if t > C["4"] - .02 and t < C["5"] - .05: put(fx, pile(), t, .62, .05); put(fx, boom(.8, 48), t + .01, .35); put(fx, filt(splash(.5), 200, 3000), t + .03, .06)
# 5: beams land one after another
d = L("5"); drop("5"); put(fx, motor(d), C["5"], .12, .5)
for i in range(9): put(fx, clunk(130 - 5 * i), C["5"] + .08 + i * (d - .2) / 9, .16 + .015 * i, .7 - .16 * i)
# 6: floor panels
d = L("6")
for i in range(7): put(fx, clunk(84 - 3 * i), C["6"] + .04 + i * (d - .25) / 7, .22 + .02 * i, .6 - .18 * i); put(fx, filt(noise(.12) * np.exp(-T(.12) * 30), 200, 2400), C["6"] + .04 + i * (d - .25) / 7, .10, .6 - .18 * i)
for i in range(16): put(fx, step(), C["6"] + rng.random() * d, .14 * rng.random(), rng.uniform(-.2, .9))
put(fx, hit(1.4), C["6"] + d * .92, .45)
# 7: up in the air on its legs
d = L("7"); put(fx, whoosh(.9, 60, 900, .5), C["7"] - .2, .42); put(fx, gust(2.6), C["7"] + .3, .20); put(fx, creak(1.0, 60, 100), C["7"] + 1.2, .08, .3)
for q in (0, .16): t = T(.13); put(fx, fade(filt(np.sign(np.sin(2 * np.pi * 148 * t)) + np.sign(np.sin(2 * np.pi * 157 * t)), 90, 1800), .004, .03), W(14.45) + q, .15)
# 8: down until it almost touches
d = L("8"); put(fx, hyd(d * .7), C["8"] + .1, .16); put(fx, whoosh(1.5, 50, 700, .8), C["8"] + .05, .34); put(fx, clunk(72), C["8"] + d * .72, .50); put(fx, splash(.8), C["8"] + d * .72, .12); put(fx, boom(1.2, 36), C["8"] + d * .72, .45)
# 9: far away; almost nothing
put(fx, gust(1.6), C["9"], .14)
# 10: one thousand people (footsteps and cloth, no voices)
d = L("10"); drop("10", 80, 900, .3); put(fx, whoosh(1.0, 60, 900, .45), C["10"], .26)
for i in range(240): t = rng.random() ** .8 * d; put(fx, step(), C["10"] + t, .16 * rng.random(), rng.uniform(-.9, .9))
for i in range(26): put(fx, flap(.25), C["10"] + rng.random() * d * .9, .012, rng.uniform(-.8, .8))
ticks(C["10"] + .15, 8, .06, 1100); put(fx, hit(1.6), W(20.55), .42)
# 11: the sea behind the trees
d = L("11"); drop("11", 120, 1500, .4); waves(C["11"], C["12"], .20, 90, 2600, 2.6); put(fx, slide(.6, .7), C["11"] + .5, .12); put(fx, tick(1700), C["11"] + 1.1, .10); put(fx, boom(1.0, 40), C["11"] + 1.1, .22)
# 12: salt water creeps in
d = L("12"); put(fx, splash(.6), C["12"] - .05, .22); put(fx, under(d), C["12"], .42); put(fx, bubbles(d, 90, 150, 900), C["12"], .22); put(fx, pourm(d, 90, 700), C["12"] + .1, .18)
# 13: the bar rusts
d = L("13"); put(fx, under(d), C["13"], .38); put(fx, stones(d, 240), C["13"], .10); put(fx, filt(noise(d), 2500, 8000) * np.linspace(.2, 1, int(d * SR)) * .5, C["13"], .06); put(fx, creak(1.2, 110, 180), C["13"] + .1, .22)
# 14: it swells, the concrete lets go
d = L("14"); x = C["14"] + W(29.10) - W(28.06); put(fx, creak(1.0, 70, 130), C["14"], .40); put(fx, groan(1.0, 46), C["14"], .32)
for i, q in enumerate((.18, .36, .5, .62, .72, .80)): put(fx, crack(), C["14"] + q, .20 + .05 * i, .3)
put(fx, crack(), x, .85, .2); put(fx, hit(2.0), x, .90); put(fx, stones(1.3, 170), x + .05, .34, .3); put(fx, splash(1.2), x + .42, .30, .4); put(fx, boom(1.5, 30), x + .02, .5)
# 15: nothing to see up here
d = L("15")
for i in range(26): put(fx, step(), C["15"] + rng.random() * d, .13 * rng.random(), rng.uniform(-.6, .8))
# 16: thirty-two years in two seconds
d = L("16"); put(fx, whoosh(d, 60, 1500, .7), C["16"] - .1, .34); ticks(C["16"] + .2, 28, .07, 900); put(fx, hit(1.6), C["17"] - .25, .40)
# 17: pumps
d = L("17"); put(fx, clunk(95), C["17"] + .02, .45, .2); put(fx, diesel(d, 41), C["17"], .30, .3); put(fx, diesel(d, 36), C["17"], .22, -.3); put(fx, pumpm(d), C["17"], .16); put(fx, pourm(d, 160, 2400), C["17"] + .1, .16, -.4); put(fx, suck(d * .9), C["17"] + .1, .26)
# 18 to 20: under the floor, a wide wet room
put(fx, whoosh(1.0, 50, 700, .6), C["18"] - .25, .46); cave((C["18"], L("18")), 12); put(fx, hit(1.8), W(39.58), .62); put(fx, clunk(76), W(39.58), .30)
cave((C["19"], .6), 4); put(fx, hit(1.4), C["19"], .62); put(fx, clunk(98), C["19"], .30); cave((C["20"], .5), 4); put(fx, hit(1.4), C["20"], .55); put(fx, stones(.35, 40), C["20"], .20)
# 21: the fish
d = L("21"); put(fx, clunk(150), C["21"] + .02, .25, .3)
for i in range(11): put(fx, filt(flap(.22), 300, 3800), C["21"] + .05 + i * .125 + rng.random() * .04, .22 * rng.uniform(.5, 1), rng.uniform(-.4, .6)); put(fx, drip(rng.uniform(260, 480), .16), C["21"] + .06 + i * .125, .10)
for i in range(12): put(fx, step(), C["21"] + rng.random() * d, .16 * rng.random(), rng.uniform(-.8, .5))
# 22: notes into the box
for s in (.05, .42, .80, 1.12): put(fx, paper(), C["22"] + s, .15, -.1); put(fx, paper(), C["22"] + s + .38, .20, .1); put(fx, filt(noise(.07) * np.exp(-T(.07) * 60), 120, 1400), C["22"] + s + .60, .22)
put(fx, clunk(170), C["22"], .16)
# 23: repair
d = L("23"); drop("23", 60, 900, .4); cave((C["23"], d), 5); put(fx, weld(.8), C["23"] + .15, .10, -.4); put(fx, weld(.75), C["23"] + 1.3, .10, -.4)
for t, f, p in ((.10, 210, .4), (.52, 240, .4), (.94, 205, .4), (1.18, 330, -.5), (1.50, 215, .3), (1.92, 260, .5)): put(fx, bang(f), C["23"] + t, .28, p)
put(fx, creak(.7, 120, 190), C["23"] + 1.2, .10, .4)
# 24: the water comes back
d = L("24"); put(fx, pourm(d * .8, 80, 1500), C["24"], .24); put(fx, bubbles(d * .75, 160, 100, 620), C["24"] + .05, .20); put(fx, whoosh(2.0, 60, 900, .75), C["24"] + .05, .42); put(fx, hit(2.4), W(49.55), .62); put(fx, splash(1.0), W(49.55), .12)
# 25: the mosque
put(fx, hit(2.6), C["25"] + .02, .55); put(fx, gust(2.2), C["25"] + .2, .12)
# 26: one knock, then nothing
put(fx, clunk(80), C["26"], 1.0)
# 27: the people who did it
for i in range(120): p = -1 if i % 2 else 1; t = rng.random() * 1.0; put(fx, step(), C["27"] + .02 + t, .30 * rng.random(), p * rng.uniform(.2, 1) * (1 - t / 1.2))
put(fx, hit(3), W(54.16), .70); put(fx, gust(1.8), C["27"] + .4, .14)

ir = np.stack([filt(noise(2.4), 200, 5200) * np.exp(-T(2.4) * 2.6) for _ in range(2)]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
wet = lambda x: np.stack([fftconvolve(x[c], ir[c])[:N] for c in (0, 1)])
fx = fx + .15 * wet(fx)
with wave.open(f"{R}/assets/voiceover.wav") as f: v = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(float) / 32768; vr = f.getframerate(); assert f.getnchannels() == 1
v = resample_poly(v, SR, vr); v = filt(v, 75); v = v + .22 * filt(v, 3000); parts, last = [np.zeros(int(LEAD * SR))], 0
for t, d in PAUSES: i = int(t * SR); parts += [fade(v[last:i], .004, .004), np.zeros(int(max(0, d) * SR))]; last = i + int(max(0, -d) * SR)
vo = np.concatenate(parts + [v[last:]]); vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
env = np.sqrt(fftconvolve(vo ** 2, np.ones(int(.03 * SR)) / (.03 * SR), "same").clip(0)); g = np.where(env > .12, (.12 / env.clip(1e-6)) ** .35, 1); vo *= fftconvolve(g, np.ones(480) / 480, "same") # gentle compression
sp = np.sqrt((vo ** 2)[env > .02].mean()); vo *= .15 / sp
k = np.ones(int(.2 * SR)) / int(.2 * SR); talk = fftconvolve((env > .012).astype(float), k, "same").clip(0, 1); duck = 1 - .45 * talk
S = fx * .42 + amb; S *= curve([(0, 1), (DUR - .7, 1), (DUR, 0)])
# complete silence under "Tak." after the knock
S *= curve([(0, 1), (C["26"] + .20, 1), (C["26"] + .33, 0), (C["27"] - .02, 0), (C["27"], 1), (DUR, 1)])
mix = S * duck + vo; mix = np.stack([filt(m, 28) for m in mix])
raw = f"{R}/renders/raw.wav"
def save(p, y):
    with wave.open(p, "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(y, -1, 1).T * 32767).astype("<i2").tobytes())
def lufs(p): return [float(re.findall(k, subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1]) for k in (r"I:\s+(-?[\d.]+) LUFS", r"Peak:\s+(-?[\d.]+) dBFS")]
peak = np.abs(mix).max(); save(raw, mix / peak * .9); L = lufs(raw)[0]; gain = 10 ** ((-14 - L) / 20) * .9 / peak
for _ in range(3): # set level, then a soft limiter; repeat until the loudness lands on -14
    y = mix * gain; pk = np.maximum(np.abs(y[0]), np.abs(y[1])); from scipy.ndimage import maximum_filter1d as mx, uniform_filter1d as uf; G = np.minimum(1, .8 / mx(pk, 481).clip(1e-6)); y = y * uf(G, 481); save(f"{R}/renders/mix.wav", y); L, P = lufs(f"{R}/renders/mix.wav"); print("LUFS", L, "peak", P); gain *= 10 ** ((-14 - L) / 20)
for n, y in (("fx", S * duck), ("voice", np.stack([vo, vo]))): r = [20 * np.log10(np.sqrt((y[:, int(t * SR):int((t + 4) * SR)] ** 2).mean()) + 1e-9) for t in range(0, int(DUR) - 3, 4)]; print(n.ljust(6), " ".join(f"{x:4.0f}" for x in r))

bp = lambda y: filt(y, 300, 4000)
print("speech band, voice minus fx (dB):", " ".join(f"{k}:{20 * np.log10(np.sqrt((bp(vo)[int(C[k] * SR):int(C[k] * SR) + SR] ** 2).mean()) / np.sqrt((bp((S * duck)[0])[int(C[k] * SR):int(C[k] * SR) + SR] ** 2).mean() + 1e-12)):.0f}" for k in C if k != "26"))
save(f"{R}/renders/vo.wav", np.stack([vo, vo]))

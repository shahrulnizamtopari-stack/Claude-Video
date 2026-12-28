#!/usr/bin/env python3
"""Sound for the RTS Link film: no music, every action has its own sound. All effects are synthesised here (no samples); only the voice is a recording.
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
amb += wnd * bed([(*span("1"), 1.0), (*span("2"), .7), (*span("3"), .8), (*span("4"), 1.1), (*span("6"), .5), (*span("9"), .5), (*span("10"), .6), (*span("12"), .9), (*span("13"), .8), (*span("14"), .5), (*span("17"), .4), (*span("18"), .6), (*span("19"), .9), (*span("20"), 1.2), (*span("21"), .6), (*span("22"), .6), (*span("24"), 1.0)]) * .045
amb += air * bed([(*span("11"), .9), (*span("12"), .7), (*span("15"), .9), (*span("16"), .9), (*span("17"), .8), (*span("18"), .8)]) * .040
amb += hiss * bed([(*span("1"), .4), (*span("4"), .3), (*span("20"), .4), (*span("24"), .4)]) * .009
amb += low * bed([(*span("5"), .9), (*span("7"), .9), (*span("8"), .9)]) * .10
for k, g in (("1", .13), ("2", .14), ("3", .14), ("6", .08), ("9", .10), ("10", .13), ("13", .10), ("14", .07), ("19", .10), ("20", .10), ("22", .06), ("24", .06)): waves(*span(k), g)
# 1: a railway that stops in the middle of the strait
put(fx, hit(2.4), 0, .55); put(fx, gust(2.6), .1, .22); put(fx, creak(1.2, 60, 100), 1.5, .12, .3); put(fx, horn(1.7, 96), 2.0, .045, .5)
# 2 and 3: a crane working on each side
d = L("2"); drop("2"); put(fx, motor(d), C["2"], .16, .5); put(fx, clunk(110), C["2"] + .1, .45, .2); put(fx, clang(300, .8), C["2"] + .62, .13, .5)
d = L("3"); drop("3"); put(fx, motor(d), C["3"], .16, -.5); put(fx, clunk(92), C["3"] + .1, .45, -.2); put(fx, clang(250, .8), C["3"] + .75, .13, -.5)
# 4: two lines, two tones closing in on each other
d = L("4"); drop("4", 60, 700, .5); put(fx, hum(d, 98, 147), C["4"], .12, -.7); put(fx, hum(d, 196, 147), C["4"], .10, .7)
for i in range(7): put(fx, slide(.16, .7), C["4"] + .08 + i * .2, .10, -.5 if i % 2 else .5)
put(fx, clunk(120), C["4"] + d - .16, .40)
# 5: a pier straight onto the mud
d = L("5"); put(fx, splash(1.2), C["5"], .32); put(fx, hit(1.8), C["5"] + .03, .55); put(fx, under(d), C["5"], .45); put(fx, groan(2.1, 38), C["5"] + .5, .42); put(fx, creak(1.6, 42, 70), C["5"] + .85, .30, .2); put(fx, bubbles(d - .4, 130, 70, 380), C["5"] + .4, .32); put(fx, pourm(1.6, 60, 420), C["5"] + 1.0, .22); put(fx, boom(1.3, 32), C["5"] + d - .45, .55)
# 6: the drill on its platform
d = L("6"); drop("6"); put(fx, clunk(85), C["6"] + .02, .55); put(fx, motor(d), C["6"], .20, -.2); put(fx, drill(d), C["6"], .22, .1); put(fx, clang(210, .7), C["6"] + .7, .12, .5)
# 7: and down it goes
d = L("7"); put(fx, drill(d) * np.linspace(1, .7, int(d * SR)), C["7"], .26); put(fx, tbm(d), C["7"], .30); put(fx, stones(d - .2, 120), C["7"] + .1, .13); put(fx, whoosh(1.5, 40, 500, .8), C["7"] + .1, .45); put(fx, tick(1500), W(13.45), .12); put(fx, tick(1700), W(13.45) + .07, .12)
for i in range(10): put(fx, tick(1000 - 45 * i), W(14.55) + i * .06, .09, .3)
put(fx, boom(1.3, 36), C["7"] + d * .9, .60); put(fx, clunk(70), C["7"] + d * .9, .35)
# 8: concrete comes up
d = L("8"); put(fx, clunk(95), C["8"], .32); put(fx, pourm(d + .1, 80, 1300), C["8"] - .03, .27); put(fx, bubbles(d, 90, 80, 420), C["8"], .17); put(fx, pumpm(d), C["8"], .16)
# 9: the pier climbs out of the water
d = L("9"); put(fx, hyd(d - .1), C["9"], .16); put(fx, whoosh(1.1, 60, 900, .85), C["9"] + .05, .4); put(fx, motor(d), C["9"], .10, -.4)
for i in range(3): put(fx, clunk(120 - 14 * i), C["9"] + .22 + i * .36, .32 + .1 * i, .1)
put(fx, hit(2.0), C["9"] + d * .9, .70)
# 10: too heavy
d = L("10"); drop("10"); put(fx, motor(d), C["10"], .30, .3); put(fx, creak(1.5, 95, 170), C["10"] + .15, .36, -.2); put(fx, groan(1.9, 44), C["10"] + .7, .36); put(fx, creak(1.3, 60, 110), C["10"] + 1.65, .42, .2); y = T(1.4); put(fx, fade(np.sin(2 * np.pi * np.cumsum(np.interp(y, [0, 1.4], [230, 430])) / SR), .3, .1), C["10"] + 1.3, .05, .1); put(fx, splash(1.2), C["10"] + 1.9, .24, .5); put(fx, clunk(84), W(21.2), .60); put(fx, boom(1.5, 32), W(21.2), .5)
# 11 and 12: the yard
d = L("11"); drop("11"); put(fx, clunk(74), C["11"] + .05, .60); put(fx, hit(1.3), C["11"] + .05, .40); put(fx, idle(d), C["11"], .08, -.3)
for t, p in ((.55, -.5), (1.05, .5), (1.4, -.2)): put(fx, clang(260 + 130 * rng.random(), .8), C["11"] + t, .13, p)
put(fx, whoosh(1.7, 60, 1000, .6), C["12"] - .1, .5)
for i in range(16): put(fx, clunk(150 - 3 * i), C["12"] + .06 + i * .062, .10 + .006 * i, -.8 + .1 * i)
ticks(W(24.95) + .1); put(fx, hit(2.6), W(25.2), .95); put(fx, boom(2.0, 29), W(25.23), .7); put(fx, clang(330, .8), C["12"] + 1.8, .07, .6)
# 13: hanging pieces
d = L("13"); drop("13", 90, 1200, .3); put(fx, motor(d), C["13"], .20, -.4); put(fx, hyd(d), C["13"], .10)
for i in range(9): put(fx, clang(620 + 60 * (i % 3), .16), C["13"] + .06 + i * .095, .09, -.3)
put(fx, clunk(98), C["13"] + d - .2, .45, -.2)
# 14: strand in, then the jack
a = W(28.59); put(fx, slide(.95, 1.1), a, .36, -.2); put(fx, slide(.5, 1.2), a + .5, .22, .3)
for i in range(6): put(fx, clang(900 + 40 * i, .12), a + .1 + i * .15, .05, -.6 + .2 * i)
a = W(29.95); put(fx, hyd(.95), a - .1, .30, .4); put(fx, creak(.9, 120, 210), a - .05, .30, .2)
for i in range(5): put(fx, clunk(165), a + i * .16, .16, .4)
put(fx, hit(1.6), C["14"] + L("14") * .75, .60); put(fx, clunk(88), C["14"] + L("14") * .75, .60)
# 15: the Causeway never stops
d = L("15"); drop("15", 200, 2500, .35); put(fx, idle(d), C["15"], .30, -.4); put(fx, idle(d, 31), C["15"], .30, .4)
for t, f, g, p in ((.12, 420, .20, -.4), (.55, 370, .13, .6), (.75, 370, .13, .6), (1.65, 470, .15, .2), (2.2, 330, .16, -.6)): put(fx, carhorn(.28, f), C["15"] + t, g, p)
put(fx, bike(1.4), C["15"] + .5, .16, -.6); put(fx, bike(1.2, 105, 190), C["15"] + 1.4, .14, .5)
# 16: a support in the road? no
d = L("16"); put(fx, idle(d), C["16"], .24, -.3); put(fx, hit(1.8), C["16"] + .03, .75); put(fx, clang(230, .9), C["16"] + .04, .25); put(fx, carhorn(.4, 400), C["16"] + .3, .20, -.5); put(fx, carhorn(.3, 450), C["16"] + .42, .15, .5)
a = W(35.05)
for q in (0, .16): t = T(.13); put(fx, fade(filt(np.sign(np.sin(2 * np.pi * 148 * t)) + np.sign(np.sin(2 * np.pi * 157 * t)), 90, 1800), .004, .03), a + q, .17)
# 17: from one pier
d = L("17"); put(fx, idle(d), C["17"], .17, .3); put(fx, hyd(d * .9), C["17"], .16)
for i in (1, 2): B = C["17"] + d * i / 2 - .05; put(fx, clunk(100), B, .60); put(fx, hit(1.2), B, .42)
# 18: left, right, left and right; the joins in the picture land five times
d = L("18"); put(fx, idle(d), C["18"], .16); put(fx, motor(d), C["18"], .10, .2)
for i in range(1, 6):
    B = C["18"] + min(d * i / 5, d) - .05 * d / 5
    for p in (-.75, .75): put(fx, clunk(118 if p < 0 else 96), B + (.04 if p > 0 else 0), .28, p)
    put(fx, hit(1.1), B, .30 + .05 * i); put(fx, hyd(.4), B - .45, .10)
put(fx, clang(294, .9), W(38.72), .08, -.8); put(fx, clang(392, .9), W(39.71), .08, .8); put(fx, creak(1.0, 70, 120), W(40.68), .18)
put(fx, carhorn(.25, 390), C["18"] + 1.5, .07, .5)
# 19: closing in
d = L("19"); drop("19", 60, 800, .5); put(fx, hum(d, 98, 147), C["19"], .13, -.6); put(fx, hum(d, 196, 148), C["19"], .11, .6); put(fx, slide(d * .8, .5), C["19"] + .1, .12)
put(fx, clunk(76), C["19"] + d * .95, .5)
# 20: only wind in the gap
put(fx, gust(1.5), C["20"] - .1, .42); put(fx, creak(.8, 80, 130), C["20"] + .35, .10, .5); put(fx, tick(1500), C["20"] + .15, .12); put(fx, tick(1800), C["20"] + .22, .12); put(fx, boom(1.0, 40), C["20"] + .16, .4)
# 21: the last pour and its weight
d = L("21"); put(fx, clunk(90), C["21"], .5); put(fx, pumpm(d), C["21"], .26, -.4); put(fx, pourm(d, 100, 1700), C["21"] + .05, .30); put(fx, bubbles(d - .3, 150, 90, 520), C["21"] + .1, .16, .2)
for i in range(30): put(fx, step(), C["21"] + rng.random() * d, .22 * rng.random(), rng.uniform(-.8, .8))
ticks(W(48.24)); put(fx, hit(2.8), W(48.34), 1.0); put(fx, boom(2.1, 29), W(48.37), .75)
# 22: the train
d = L("22"); put(fx, train(d + .7, .78, 320)[:int((d + .02) * SR)], C["22"] - .02, .60); put(fx, whoosh(1.2, 150, 2400, .8), C["22"] + .1, .35); put(fx, horn(.9, 220), C["22"] + .12, .07, -.3)
# 23: one knock, then nothing
put(fx, clunk(80), C["23"], 1.0)
# 24: boots from both sides
for i in range(260): p = -1 if i % 2 else 1; t = rng.random() * 1.3; put(fx, step(), C["24"] + .02 + t, .34 * rng.random(), p * (1 - t / 1.4) * rng.uniform(.4, 1))
put(fx, hit(3), W(53.05), .70); put(fx, gust(2.2), C["24"] + .5, .16); put(fx, horn(1.6, 104), C["24"] + .7, .04, .6)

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
S *= curve([(0, 1), (C["23"] + .20, 1), (C["23"] + .33, 0), (C["24"] - .02, 0), (C["24"], 1), (DUR, 1)])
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
print("speech band, voice minus fx (dB):", " ".join(f"{k}:{20 * np.log10(np.sqrt((bp(vo)[int(C[k] * SR):int(C[k] * SR) + SR] ** 2).mean()) / np.sqrt((bp((S * duck)[0])[int(C[k] * SR):int(C[k] * SR) + SR] ** 2).mean() + 1e-12)):.0f}" for k in C if k != "23"))
save(f"{R}/renders/vo.wav", np.stack([vo, vo]))

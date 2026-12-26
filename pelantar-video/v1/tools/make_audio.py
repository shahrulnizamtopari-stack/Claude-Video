#!/usr/bin/env python3
"""Sound for the Tapis R film: no music, every action has its own sound. All effects are synthesised here (no samples); only the voice is a recording.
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
CUT = {n: 0.0 if t < 0 else round(W(t) * 30) / 30 for n, t in ((a, float(b.replace("-LEAD", "-1"))) for a, b in re.findall(r'\["(\w+)", ([-\w.]+)\]', re.search(r"CUTS = \[(.*?)\]\.map", js)[1]))}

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
amb += wnd * bed([(*span("1"), .7), (*span("2"), 1.1), (*span("5"), .3), (*span("6"), .7), (*span("7"), .8), (*span("8"), .6), (*span("11"), 2.2), (*span("13"), .4), (*span("14"), .5), (*span("16"), .8), (*span("17"), .5), (*span("18"), .5), (*span("20"), .4), (*span("21"), .7), (*span("23"), .9)]) * .045
amb += air * bed([(*span("5"), .8), (*span("6"), .7), (*span("13"), .8), (*span("14"), .7), (*span("15"), .7)]) * .040
amb += hiss * bed([(*span("2"), .4), (*span("6"), .3), (*span("11"), 1.2), (*span("16"), .3), (*span("23"), .4)]) * .009
amb += low * bed([(*span("3"), .7), (*span("4"), 1.1), (*span("9"), .8), (*span("10"), .7), (*span("12"), 1.0), (*span("19"), .6)]) * .10
for k, g in (("1", .17), ("2", .11), ("7", .17), ("8", .15), ("10", .10), ("15", .08), ("16", .17), ("17", .17), ("18", .13), ("19", .10), ("20", .13), ("21", .15), ("23", .05)): waves(*span(k), g)
# 1: the whole thing standing in the sea
put(fx, hit(2.4), 0, .45); put(fx, groan(2.4, 44), .1, .22); put(fx, creak(1.3, 60, 100), .9, .16, .3); put(fx, under(2.6), 0, .20)
# 2: one small engine getting further away
d = L("2"); put(fx, diesel(d, 41) * np.linspace(1, .25, int(d * SR)), C["2"], .34, .1); put(fx, whoosh(1.5, 90, 900, .5), C["2"], .25)
# 3: over the side and down
put(fx, splash(1.2), C["3"] + .12, .42); d = L("3"); put(fx, under(d - .2), C["3"] + .2, .55); put(fx, bubbles(1.7, 70, 160, 760), C["3"] + .25, .30); put(fx, whoosh(1.7, 40, 420, .8), C["3"] + .2, .6)
for i in range(10): put(fx, tick(900 - 45 * i), C["3"] + .75 + i * .07, .10, .4)
put(fx, boom(1.4, 38), C["3"] + 1.45, .55)
# 4: the bottom, looking up
d = L("4"); put(fx, under(d), C["4"], .75); put(fx, muf(diesel(d, 41), 260), C["4"], .28, -.2); put(fx, bubbles(d - .2, 34, 200, 900), C["4"], .24, .3); put(fx, groan(1.3, 33), C["4"] + .1, .16)
# 5: the yard at work
d = L("5"); put(fx, idle(d), C["5"], .10, -.3)
for t, p in ((.15, -.5), (.62, .4), (1.18, -.2), (1.62, .6), (2.35, -.4), (2.75, .3)): put(fx, clang(260 + 130 * rng.random(), .8), C["5"] + t, .16, p); put(fx, clunk(150), C["5"] + t, .13, p)
for t, q, p in ((.35, .4, .6), (1.35, .55, -.6), (2.2, .4, .5)): put(fx, weld(q), C["5"] + t, .05, p)
put(fx, whoosh(.8, 80, 900, .6), C["5"] - .25, .35); put(fx, clunk(70), W(12.11), .55); put(fx, hit(1.4), W(12.11), .35)
# 6: how heavy
put(fx, hit(2.4), W(13.04), .95); put(fx, rumble(1.3), W(13.04), .5); put(fx, creak(1.1, 48, 80), W(13.04) + .3, .30)
for i in range(9): put(fx, tick(1300 + 80 * i), W(13.04) + i * .055, .09)
# 7: under tow
d = L("7"); put(fx, diesel(d, 33), C["7"], .34, .3); put(fx, creak(1.1, 90, 150), C["7"] + .15, .26, .2); put(fx, splash(1.1), C["7"] + .05, .20, -.3); put(fx, horn(1.2, 104), C["7"] + .1, .07, .3)
# 8: the engine stops, still flat
put(fx, diesel(.7, 33) * np.linspace(1, 0, int(.7 * SR)) ** 1.5, C["8"], .30); put(fx, groan(1.7, 41), C["8"] + .15, .26); put(fx, creak(1.2, 55, 95), W(18.34) - .1, .34); put(fx, clunk(66), W(18.34), .40)
# 9: water into the leg
d = L("9"); put(fx, clunk(95), C["9"] + .03, .55); put(fx, clang(190, .9), C["9"] + .04, .16); put(fx, pourm(d, 160, 2400) * np.linspace(.6, 1, int(d * SR)), C["9"] + .05, .30); put(fx, bubbles(d - .3, 200, 110, 620), C["9"] + .05, .24, .2); put(fx, under(d), C["9"], .35)
put(fx, groan(1.6, 52), C["9"] + 1.3, .18)
# 10: it tips, swings up and stands
d = L("10"); put(fx, groan(1.7, 38), C["10"], .42); put(fx, creak(1.5, 42, 70), C["10"] + .05, .30, -.2); put(fx, splash(1.5), C["10"] + .1, .30, .3); put(fx, bubbles(1.5, 160, 90, 520), C["10"] + .1, .22); put(fx, whoosh(1.5, 40, 700, .8), C["10"], .75)
B = C["10"] + d * .90; put(fx, hit(2.2), B, .95); put(fx, boom(2.0, 30), B + .02, .8); put(fx, clunk(60), B, .6)
# 11: the monsoon
d = L("11"); put(fx, rain(d), C["11"], .10, -.3); put(fx, rain(d), C["11"], .10, .3); waves(*span("11"), .42, 45, 900, 1.9); put(fx, gust(1.7), C["11"] - .05, .55, -.5); put(fx, gust(1.7), C["11"] + 1.5, .55, .5); put(fx, thunder(), C["11"] + .06, .75, .2)
for t, g, p in ((.55, .7, -.3), (1.75, .8, .2), (2.65, .9, 0)): put(fx, splash(1.5), C["11"] + t, g, p); put(fx, boom(1.3, 36), C["11"] + t, g * .7); put(fx, clunk(58), C["11"] + t + .03, g * .35, p)
put(fx, creak(1.3, 40, 70), W(27.97) + .1, .42); put(fx, groan(1.4, 36), W(28.6), .34)
# 12: piles; the hammer in the picture strikes 2.2 times a second
d = L("12"); put(fx, under(d), C["12"], .5)
for i in range(int(d * 2.2) + 1):
    t = i / 2.2
    if t < d - .05: put(fx, pile(), C["12"] + t, .58, .25); put(fx, muf(hit(1.2), 400), C["12"] + t, .45); put(fx, stones(.35, 16), C["12"] + t + .02, .14)
    if t + .22 < d - .05: put(fx, pile(), C["12"] + t + .22, .22, -.5)
# 13: the top half and its number
put(fx, idle(L("13")), C["13"], .09, .3); put(fx, clang(330, .8), C["13"] + .3, .09, -.5); put(fx, motor(1.0), C["13"] + .1, .07, .5); put(fx, whoosh(.6, 90, 1200, .85), W(34.28) - .55, .35)
for i in range(9): put(fx, tick(1300 + 80 * i), W(34.28) + i * .055, .09)
put(fx, hit(2.8), W(34.28), 1.05); put(fx, boom(2.2, 29), W(34.28) + .03, .8); put(fx, creak(1.2, 44, 74), W(34.28) + .35, .30)
# 14: one, two, three sets of legs land
for i in range(3): B = C["14"] + L("14") * (.215 + i * .16); put(fx, whoosh(.3, 200, 2600, .9), B - .28, .22); put(fx, hit(1.5), B, .60 + .15 * i); put(fx, clunk(105 - 14 * i), B, .5, -.3); put(fx, clang(300 - 40 * i, .7), B, .12, -.3)
# 15: the crane strains
d = L("15"); put(fx, motor(d), C["15"], .30, -.3); put(fx, creak(1.2, 95, 170), C["15"] + .05, .40, .1); put(fx, groan(1.2, 44), C["15"] + .1, .30); y = T(.8); put(fx, fade(np.sin(2 * np.pi * np.cumsum(np.interp(y, [0, .8], [240, 410])) / SR), .2, .1), C["15"] + .25, .06, .2); put(fx, clunk(88), C["15"] + d * .8, .65)
# 16: the big ship
d = L("16"); put(fx, horn(1.9, 82), C["16"] + .04, .15, .2); put(fx, diesel(d, 26), C["16"], .42); put(fx, splash(1.6), C["16"] + .1, .28, .4)
# 17: stern in between the legs
d = L("17"); put(fx, diesel(d, 30), C["17"], .28, -.4); put(fx, whoosh(d, 60, 700, .6), C["17"], .40); put(fx, splash(1.2), C["17"] + .15, .22, .4); put(fx, creak(.9, 80, 130), C["17"] + .35, .18, .4)
for t in (.45, .85): put(fx, clunk(120), C["17"] + t, .16, .5)
# 18: almost quiet, water slapping steel
for t, p in ((.2, -.4), (.75, .4), (1.25, -.2)): put(fx, splash(.5), C["18"] + t, .12, p)
put(fx, creak(1.1, 70, 115), C["18"] + .5, .14, .2); put(fx, drip(900), C["18"] + .55, .06, .3)
# 19: tanks fill, everything comes down
d = L("19"); put(fx, pourm(d, 90, 1200), C["19"], .24); put(fx, bubbles(d - .2, 120, 80, 420), C["19"], .22, -.2); put(fx, groan(1.4, 40), C["19"] + .05, .34); put(fx, motor(d), C["19"], .12)
# 20: steel sits in steel
d = L("20"); B = C["20"] + d * .70; put(fx, slide(1.1, .5), B - 1.05, .24); put(fx, creak(1.1, 60, 100), B - 1.0, .32); put(fx, hit(2.4), B, 1.1); put(fx, clunk(72), B, .9); put(fx, clang(165, 1.3), B + .01, .28); put(fx, boom(2.0, 30), B + .02, .7)
# 21: everything together
put(fx, hit(2.2), C["21"], .45); put(fx, diesel(L("21"), 40), C["21"], .14, -.3); put(fx, horn(1.7, 110), C["21"] + .15, .11, -.2); put(fx, groan(1.6, 45), C["21"] + .1, .12)
for f, t in ((392, 0), (588, .02), (784, .05)): put(fx, clang(f, 1.3), C["21"] + t, .06)
# 22: one knock, then nothing
put(fx, clunk(80), C["22"], 1.0)
# 23: boots on the deck
for i in range(300): t = rng.random() * 1.0; put(fx, step(), C["23"] + .02 + t, .34 * rng.random(), rng.uniform(-.95, .95))
F = W(54.94) - .02
for i in range(100): put(fx, step(), F + rng.random() * .05, .6 * rng.random(), rng.uniform(-.95, .95))
put(fx, hit(3), F, .85); put(fx, gust(2.0), F + .3, .14)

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
S *= curve([(0, 1), (C["22"] + .26, 1), (C["22"] + .42, 0), (C["23"] - .02, 0), (C["23"], 1), (DUR, 1)])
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
print("speech band, voice minus fx (dB):", " ".join(f"{k}:{20 * np.log10(np.sqrt((bp(vo)[int(C[k] * SR):int(C[k] * SR) + SR] ** 2).mean()) / np.sqrt((bp((S * duck)[0])[int(C[k] * SR):int(C[k] * SR) + SR] ** 2).mean() + 1e-12)):.0f}" for k in C if k != "22"))
save(f"{R}/renders/vo.wav", np.stack([vo, vo]))

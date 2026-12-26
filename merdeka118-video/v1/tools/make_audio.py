#!/usr/bin/env python3
"""Sound for the Merdeka 118 film: no music, every action has its own sound. All effects are synthesised here (no samples); only the voice is a recording.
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
air = st(90, 700); hiss = st(1400, 6500); low = st(28, 120); wnd = st(170, 620) * (1 + .5 * np.sin(2 * np.pi * .43 * T(DUR)[:N]))
amb += air * bed([(C["2a"], C["4"], .8), (C["5b"], C["6a"], .6), (C["7a"], C["7b"], .3), (C["9a"], C["9b"], .6), (C["14"], C["15"], .6), (C["16"], DUR, .7)]) * .040
amb += wnd * bed([(0, C["2a"], .8), (C["6a"], C["6b"], .7), (C["7b"], C["8"], .9), (C["8"], C["9a"], 2.0), (C["9a"], C["9b"], .5), (C["10a"], C["11"], 1.3), (C["11"], C["14"], .75), (C["14"], C["15"], .5)]) * .045
amb += hiss * bed([(0, C["2a"], .5), (C["7b"], C["8"], .5), (C["8"], C["9a"], 1.0), (C["10a"], C["11"], .9)]) * .009
amb += low * bed([(C["4"], C["5b"], 1), (C["8"], C["9a"], .7), (C["9b"], C["10a"], 1), (C["10a"], C["11"], .9), (C["16"], DUR, .5)]) * .10
for a, b, g in ((C["2a"], C["2b"], .14), (C["2b"], C["3a"], .15), (C["3a"], C["3b"], .15), (C["3b"], C["4"], .10), (C["5b"], C["6a"], .10), (C["7b"], C["8"], .05)): put(fx, idle(b - a), a, g, -.2); put(fx, idle(b - a), a, g, .2)
# 1: steel sliding up through the crown
put(fx, slide(2.6, .5), 0, .22, .1); put(fx, creak(1.3), .1, .30, -.1); put(fx, creak(1.1, 70, 120), 1.35, .26, .2); put(fx, motor(2.7), 0, .10); put(fx, clunk(150), 2.55, .40); put(fx, gust(2.4), .3, .10)
# 2: cranes over the plot, then the bank gives way
put(fx, whoosh(.6), C["2a"] - .3, .35); put(fx, motor(1.7), C["2a"] + .05, .10, .5); put(fx, creak(1.0, 80, 130), C["2a"] + .5, .14, -.4); put(fx, clunk(200), C["2a"] + 1.1, .15, .4)
put(fx, clunk(110), C["2b"] + .25, .35, .1); put(fx, stones(.8, 40), C["2b"] + .3, .22); put(fx, creak(.6, 55, 90), C["2b"] + .55, .22)
B = W(6.87); put(fx, rumble(1.5), B - .05, 1.0); put(fx, hit(2.0), B + .02, .75); put(fx, stones(1.2, 220), B, .65); put(fx, pourm(1.1, 90, 900), B + .1, .45); put(fx, boom(1.4, 44), B + .55, .7)
# 3: the wall, then the ground pushing on it
put(fx, hit(2.0), C["3a"], .95); put(fx, clunk(75), C["3a"] + .04, .6); put(fx, clunk(120), C["3a"] + .9, .18, -.4); put(fx, stones(.6, 30), C["3a"] + 1.0, .16, .3)
put(fx, whoosh(1.1, 70, 900, .75), C["3b"], .55); put(fx, rumble(1.3), C["3b"] + .05, .6); put(fx, creak(1.0, 50, 85), C["3b"] + .3, .35)
L = W(12.72); put(fx, clunk(85), L, .85); put(fx, hit(1.2), L, .55); put(fx, clunk(105), L + .09, .4, .4); put(fx, clunk(95), L + .15, .4, -.4)
# 4: the weight lands
put(fx, hit(2.8), C["4"], 1.15); put(fx, boom(2.2, 30), C["4"] + .05, .9); put(fx, rumble(1.9), C["4"], .8); put(fx, creak(1.6, 45, 75), C["4"] + .35, .38); put(fx, stones(.9, 40), C["4"] + .3, .2)
# 5: piles, faster and faster, then the pour
d5 = (C["5b"] - C["5a"]) * .86; n5 = 15
for i in range(n5): put(fx, pile(), C["5a"] + .04 + d5 * (i / n5) ** .8, .50 - .012 * i, (-.5, .1, .5)[i % 3])
put(fx, hit(1.4), C["5a"] + d5, .5); d = C["6a"] - C["5b"]; put(fx, pumpm(d), C["5b"], .32, -.3); put(fx, pumpm(d - .1), C["5b"] + .1, .22, .4); put(fx, pourm(d), C["5b"], .55); put(fx, bubbles(d - .3, 90, 60, 240), C["5b"], .30, .2)
# 6: up the pipe, then stuck in it
d = C["6b"] - C["6a"]; put(fx, pumpm(d), C["6a"], .26); put(fx, whoosh(d, 120, 2600, .8), C["6a"], .50); put(fx, pourm(d, 200, 1400), C["6a"], .22)
for i in range(20): put(fx, tick(700 + 60 * i), C["6a"] + .15 + 1.75 * i / 20, .13, .15)
put(fx, clunk(170), C["6a"] + 1.95, .45)
d = C["7a"] - C["6b"]; put(fx, pourm(d * .75, 110, 800) * np.linspace(1, 0, int(d * .75 * SR)) ** 1.2, C["6b"], .75); put(fx, creak(1.1, 50, 85), C["6b"] + .25, .40); put(fx, clunk(70), C["6b"] + .02, .4)
for t, g in ((.75, .3), (.98, .45), (1.12, .3), (1.30, .55), (1.38, .35), (1.52, .5)): put(fx, crack(), C["6b"] + t, g, rng.uniform(-.4, .4))
# 7: the test cone lifts, the mix spreads; then the deck
put(fx, clang(520, .7), C["7a"] + .14, .16, .1); put(fx, slide(.55, .8), C["7a"] + .15, .24); put(fx, pourm(1.4, 160, 1900) * np.linspace(1, .1, int(1.4 * SR)), C["7a"] + .2, .50); put(fx, bubbles(1.3, 45, 90, 320), C["7a"] + .25, .40)
d = C["8"] - C["7b"]; put(fx, hit(1.1), C["7b"], .28); put(fx, pourm(d, 140, 2200), C["7b"], .46, -.1); put(fx, pumpm(d), C["7b"], .22, .4); put(fx, gust(d), C["7b"], .16, .3)
# 8: the storm leans on it
put(fx, gust(1.5), C["8"] - .05, .62, -.5); put(fx, gust(1.4), C["8"] + .85, .62, .5); put(fx, creak(1.3, 45, 80), C["8"] + .25, .42); put(fx, creak(1.0, 60, 100), C["8"] + 1.2, .36, .2); put(fx, boom(1.8, 34), C["8"] + .05, .5)
# 9: eight columns rise, steel arms lock on
put(fx, whoosh(1.4, 90, 1500, .8), C["9a"], .5); put(fx, motor(1.4), C["9a"], .14)
for i in range(8): put(fx, clunk(100 + 9 * i), C["9a"] + .16 + i * .15, .38, (-.6, .6)[i % 2])
B = W(36.8); put(fx, whoosh(.5, 200, 3000, .85), B - .45, .3)
for i, t in enumerate((0, .16, .32, .48, .64)): put(fx, clang(230 + 24 * i, .8), B + t, .20, (-.5, .4, 0, .6, -.3)[i]); put(fx, clunk(130), B + t, .42, (-.5, .4, 0, .6, -.3)[i])
put(fx, hit(1.4), B + .78, .55)
d = C["10a"] - C["9b"]; put(fx, train(d + 1.4, .5, 240), C["9b"] - .7, .42); put(fx, creak(1.0, 110, 170), C["9b"] + .4, .12, .4); put(fx, creak(.8, 100, 160), C["9b"] + 1.4, .12, -.4); put(fx, fade(filt(np.sin(2 * np.pi * np.cumsum(np.interp(T(.8), [0, .8], [2600, 2250])) / SR), 800), .2, .3), C["9b"] + d - .85, .035)
# 10: lightning, then the siren and boots
put(fx, gust(1.4), C["10a"], .40, -.3); put(fx, rumble(1.0), C["10a"], .5); B = W(42.2); put(fx, thunder(), B - .01, 1.15); put(fx, thunder(1.6), B + .18, .55, .4)
d = C["11"] - C["10b"]; put(fx, siren(d), C["10b"] + .02, .17, -.25)
for i in range(120): put(fx, step(), C["10b"] + rng.random() * (d - .1), .55 * rng.random(), rng.uniform(-.7, .7))
for t in (.35, .8, 1.3): put(fx, clang(300 + 60 * t, .4), C["10b"] + t, .07, .5)
# 11: the outline of the spire, and its two numbers
put(fx, whoosh(1.2, 300, 5000, .7), C["11"], .28); y = sum(np.sin(2 * np.pi * f * T(2.6)) * a for f, a in ((392, 1), (588, .6), (785, .35))) * np.minimum(1, T(2.6) / .5) * np.exp(-T(2.6) * .7); put(fx, y, C["11"] + .1, .045)
for t, g in ((W(47.36), .8), (W(48.86), 1.15)):
    for i in range(9): put(fx, tick(1500 + 90 * i), t + i * .055, .10)
    put(fx, hit(1.8), t, g * .7)
put(fx, boom(2.0, 32), W(48.86) + .02, .7)
# 12: the crane strains and stops short
put(fx, motor(.95), C["12"], .24, -.2); put(fx, creak(.8, 95, 160), C["12"] + .1, .34, .1); put(fx, clunk(120), C["12"] + .86, .5)
# 13: jacks take the load, the spire comes up
put(fx, clunk(80), C["13a"] + .02, .75); put(fx, hyd(C["13b"] - C["13a"]), C["13a"], .42); put(fx, creak(.8, 60, 100), C["13a"] + .15, .28)
d = C["14"] - C["13b"]; put(fx, hyd(d), C["13b"], .20); put(fx, whoosh(d, 130, 3200, .85), C["13b"], .55); put(fx, slide(d, .6), C["13b"], .26); put(fx, creak(1.4, 80, 140), C["13b"] + .2, .30); put(fx, rumble(d), C["13b"], .5)
# 14: everything together
put(fx, hit(2.6), C["14"], .85); put(fx, clunk(140), C["14"], .5); put(fx, whoosh(1.5, 120, 2600, .5), C["14"] + .1, .3)
for f, t in ((392, 0), (588, .02), (784, .05)): put(fx, clang(f, 1.3), C["14"] + t, .08)
put(fx, gust(2.0), C["14"] + .4, .14)
# 15: one knock, then nothing
put(fx, clunk(80), C["15"], 1.0)
# 16: hundreds of boots walk up and stop together
for i in range(300): t = rng.random() * 1.0; put(fx, step(), C["16"] + .02 + t, .34 * rng.random(), rng.uniform(-.95, .95))
F = C["16"] + 1.12
for i in range(100): put(fx, step(), F + rng.random() * .05, .6 * rng.random(), rng.uniform(-.95, .95))
put(fx, hit(3), F, .85)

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
S *= curve([(0, 1), (C["15"] + .26, 1), (C["15"] + .42, 0), (C["16"] - .02, 0), (C["16"], 1), (DUR, 1)])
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
print("speech band, voice minus fx (dB):", " ".join(f"{k}:{20 * np.log10(np.sqrt((bp(vo)[int(C[k] * SR):int(C[k] * SR) + SR] ** 2).mean()) / np.sqrt((bp((S * duck)[0])[int(C[k] * SR):int(C[k] * SR) + SR] ** 2).mean() + 1e-12)):.0f}" for k in C if k != "15"))
save(f"{R}/renders/vo.wav", np.stack([vo, vo]))

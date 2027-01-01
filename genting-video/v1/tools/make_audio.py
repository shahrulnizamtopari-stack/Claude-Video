#!/usr/bin/env python3
"""Sound for the Genting SkyWay film: no music, every action has its own sound. All effects are synthesised here (no samples); only the voice is a recording.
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
def bird(f=2900, n=4): # a few short sweeps
    y = np.zeros(int(1.2 * SR))
    for i in range(n): t = T(.09); put1(y, np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, .045, .09], [f, f * 1.28, f * 1.02])) / SR) * np.sin(np.pi * t / .09) ** 2, i * .13 + rng.random() * .03)
    return y
def flap(d=.35): t = T(d); return filt(noise(d), 700, 6000) * np.exp(-t * 9) * (.5 + .5 * np.sin(2 * np.pi * 34 * t) ** 2)
K1 = lambda *ks: [(*span(k), g) for k, g in ks]
amb += wnd * bed(K1(("2", .9), ("3", 1.0), ("4", .9), ("5", .5), ("6", .8), ("8", .6), ("9", .4), ("11", 1.1), ("13", .8), ("14", 1.0), ("16", 1.5), ("28", 1.9), ("29", 1.5), ("30", 1.1), ("32", .7))) * .045
amb += air * bed(K1(("1", .6), ("5", .6), ("12", .6), ("15", .8), ("17", .9), ("19", .9), ("20", .6), ("21", .9), ("22", .9), ("23", .9), ("24", .9), ("25", .8), ("26", .7), ("27", .6), ("32", .5))) * .035
amb += low * bed(K1(("1", .6), ("10", .8), ("15", 1.3), ("17", .7), ("19", .7), ("20", .6), ("21", .6), ("23", .8), ("24", .8), ("25", .9), ("26", .9))) * .10
# forest: insects, only outside
_t = T(DUR)[:N]; ins = np.stack([filt(noise(DUR), 4200 + 500 * p, 5600 + 500 * p)[:N] * (.5 + .5 * np.sin(2 * np.pi * (17 + 3 * p) * _t) ** 2) for p in (0, 1)])
amb += ins * bed(K1(("2", 1.0), ("3", .5), ("4", .5), ("5", 1.1), ("7", .4), ("8", .6), ("9", .3), ("30", .4), ("32", .8))) * .016
def bang(f=200): k = T(.12); y = np.zeros(int(.6 * SR)); put1(y, filt(noise(.12) * np.exp(-k * 45), 250, 5000), 0); put1(y, clang(f, .5) * .45, 0); return y
def crowd(d, bright=1.0): # tens of thousands of voices far away: vowel-coloured noise with slow swells, no words
    t = T(d); y = np.zeros(len(t))
    for f, q, a in ((420, 90, 1), (640, 120, .9), (980, 160, .6 * bright), (1500, 260, .35 * bright), (2500, 500, .16 * bright)): y += filt(noise(d), f - q, f + q) * a * (1 + .35 * np.interp(t, np.linspace(0, d, int(d * 5) + 3), rng.standard_normal(int(d * 5) + 3)))
    return y * 1.5
def crowdst(a, d, g, bright=1.0, lo=None, r=.15):
    for p in (-.8, 0, .8): y = crowd(d, bright); put(fx, fade(filt(y, None, lo) if lo else y, .12, r), a, g, p)
def cheer(a, d, g): # swell
    for p in (-.7, .7): y = crowd(d, 1.5); e = np.sin(np.pi * np.linspace(0, 1, len(y)) ** .7) ** 1.3; put(fx, y * e, a, g, p)
def twang(f=62, d=1.6, bend=.12): # a heavy cable going tight
    t = T(d); k = f * (1 + bend * (1 - np.exp(-t * 14)) - bend); y = sum(np.sin(2 * np.pi * np.cumsum(k * h * (1 + .0009 * h * h)) / SR) * np.exp(-t * (2.0 + .7 * h)) / h ** .75 for h in range(1, 15)); n = noise(.05) * np.exp(-T(.05) * 80); y[:len(n)] += filt(n, 400, 6000) * .5; return y * np.minimum(1, t / .002) * .6
def snap(): # a cable breaking: crack, whip, ringing steel
    y = np.zeros(int(2.2 * SR)); put1(y, crack() * 1.6, 0); put1(y, filt(noise(.05) * np.exp(-T(.05) * 60), 1200, 11000) * 1.4, .004); put1(y, whoosh(.55, 500, 6500, .22) * .9, .03); put1(y, twang(48, 1.9, -.3) * 1.1, .01); put1(y, crack() * .5, .42); return y
def cloth(d, r=7): t = T(d); g = np.maximum(0, np.sin(2 * np.pi * r * t + 1.4 * np.sin(2 * np.pi * 1.3 * t))) ** 3; return fade(filt(noise(d), 180, 2600) * (.25 + g) + .5 * filt(noise(d), 60, 260) * g, .1, .15)
def coil(d): # cable slapping down over seats
    y = np.zeros(int((d + .4) * SR))
    for i in range(int(d * 15)): q = rng.random() ** .8 * d; put1(y, filt(noise(.09) * np.exp(-T(.09) * 42), 90, 1500) * rng.uniform(.4, 1), q); put1(y, clang(rng.uniform(160, 260), .22) * .10, q)
    return y
# ---- sounds of this film ----
def rope(d, v0=1.0, v1=1.0): # a stranded steel rope running past: hiss, strand hum, both follow the speed
    t = T(d); v = np.interp(t, [0, d], [v0, v1]); p = 2 * np.pi * np.cumsum(104 * v) / SR
    return fade(filt(noise(d), 1400, 6000) * .30 * v + filt(noise(d), 250, 900) * .5 * v + .30 * (np.sin(p) + .6 * np.sin(2.02 * p) + .35 * np.sin(3.01 * p)) * (1 + .3 * np.sin(2 * np.pi * 7 * t)), .03, .05)
def tyres(d, f0, f1): # rubber tyres driving the grip: soft tread hum
    t = T(d); f = np.interp(t, [0, d], [f0, f1]); p = 2 * np.pi * np.cumsum(f) / SR; return fade(filt(sum(np.sin(p * h + h) / h for h in range(1, 7)), 60, 1500) * .5 + filt(noise(d), 200, 1400) * (.35 + .3 * np.sin(p / 2) ** 2), .06, .08)
def heli(d, g0=1.0, g1=1.0): # two-blade slap and turbine
    t = T(d); r = 10.8; ph = (t * r) % 1; slap = np.exp(-ph * 9) * filt(noise(d), 45, 520) * 3.0 + np.exp(-ph * 14) * np.sin(2 * np.pi * 62 * t) * 1.2; tur = .05 * (np.sin(2 * np.pi * 1480 * t) + .6 * np.sin(2 * np.pi * 2230 * t)) + filt(noise(d), 1500, 5200) * .07; return fade((slap + tur) * np.interp(t, [0, d], [g0, g1]), .05, .08) * .7
def spring(d=.55): t = T(d); return sum(np.sin(2 * np.pi * f * t * (1 + .01 * np.sin(2 * np.pi * 23 * t))) * np.exp(-t * q) * a for f, q, a in ((210, 9, 1), (455, 11, .7), (820, 15, .45), (1390, 22, .25))) * np.minimum(1, t / .002)
def grip(): # the hand closing: two heavy metal stops and the spring behind them
    y = np.zeros(int(1.3 * SR)); put1(y, clunk(150) * 1.1, 0); put1(y, clang(620, .5) * .35, .004); put1(y, clunk(190) * .7, .055); put1(y, spring() * .35, .03); put1(y, boom(.8, 58) * .8, 0); return y
def sheaves(a, d, n, g, p=0): # the grip rolling over the tower wheels
    for i in range(n): put(fx, filt(noise(.07) * np.exp(-T(.07) * 48), 110, 1500) * 1.3, a + i * d / n, g, p); put(fx, clang(260, .25), a + i * d / n, g * .10, p)
def whistle(): t = T(.5); f = 2250 + 60 * np.sin(2 * np.pi * 38 * t); return fade(np.sin(2 * np.pi * np.cumsum(f) / SR) * (.7 + .3 * np.sin(2 * np.pi * 38 * t)), .02, .05)
def chime(): y = np.zeros(int(1.2 * SR)); [put1(y, sum(np.sin(2 * np.pi * f * h * T(.8)) * np.exp(-T(.8) * (5 + 3 * h)) / h for h in (1, 2, 3)), q) for f, q in ((659, 0), (523, .22))]; return y
# 1: the hand opens off a running rope, then the whole gondola
put(fx, rope(L("1"), 1, .9), 0, .42, -.1); put(fx, hit(1.6), .02, .34); put(fx, grip(), .42, .62); put(fx, clang(420, 1.0), .46, .10, .2); put(fx, tyres(1.5, 92, 74), .7, .22, .2); put(fx, whoosh(.9, 90, 1500, .6), 1.15, .26)
# 2: the mountain
put(fx, hit(2.6), C["2"] + .02, .60); put(fx, gust(2.2), C["2"], .26); put(fx, bird(2700, 4), C["2"] + .8, .035, -.6); put(fx, bird(3300, 3), C["2"] + 1.7, .025, .7)
# 3: a line climbs the mountain
d = L("3"); put(fx, whoosh(d * .95, 110, 2600, .85), C["3"], .40); t = T(d * .88); put(fx, fade(np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, d * .88], [180, 560])) / SR) + .4 * np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, d * .88], [271, 842])) / SR), .1, .12), C["3"], .07); put(fx, hit(1.4), C["3"] + d * .84, .36)
# 4: 22 towers
d = L("4")
for i in range(22): q = C["4"] + .02 + (i + .6) / 22 * d * .88; put(fx, boom(.5, 44 + 1.6 * i), q, .30, -.5 + i * .05); put(fx, filt(noise(.12) * np.exp(-T(.12) * 30), 110, 1400), q, .22, -.5 + i * .05); put(fx, tick(900 + 42 * i), q, .05)
put(fx, hit(1.5), C["4"] + d * .9, .40)
# 5: a small clearing; birds
put(fx, whoosh(.9, 120, 1600, .3), C["5"] - .1, .28); [put(fx, bird(f, n), C["5"] + q, .04, p) for f, n, q, p in ((2500, 5, .15, -.7), (3100, 3, .75, .6), (2800, 4, 1.25, -.2))]; put(fx, heli(.9, .05, .5), C["6"] - .85, .22, -.6)
# 6, 7: helicopter
put(fx, heli(L("6") + .05), C["6"], .62); put(fx, heli(L("7") + .2, 1.1, .9), C["7"], .80); put(fx, gust(L("7") + .3), C["7"], .34); put(fx, whistle(), C["7"] + .25, .05, .2); put(fx, creak(.8, 130, 190), C["7"] + .1, .10); put(fx, heli(.9, .5, .02), C["8"] + .05, .24, .6)
# 8: the slope lets go
d = L("8"); put(fx, rumble(d), C["8"] + .15, .55); put(fx, stones(d - .2, 90), C["8"] + .25, .26, -.2); put(fx, groan(d, 44), C["8"] + .2, .62); put(fx, creak(d - .2, 60, 110), C["8"] + .25, .42)
for q in (.45, .8, 1.1, 1.4): put(fx, crack(), C["8"] + q, .22, rng.uniform(-.5, .5))
# 9, 10: shafts into the hill, then rock
d = L("9"); put(fx, drill(d * .95), C["9"], .46); put(fx, rumble(d), C["9"], .22)
for i in range(4): put(fx, pile(), C["9"] + .12 + i * d * .22, .30, -.3 + .2 * i)
d = L("10"); put(fx, drill(.5), C["10"], .40); put(fx, hit(2.2), W(17.95), .78); put(fx, clang(150, 1.5), W(17.95), .16); put(fx, stones(.7, 46), W(17.95), .22)
# 11: pilot line pulls the rope over the wheels
d = L("11"); put(fx, rope(d, .25, .45), C["11"], .34); sheaves(C["11"] + .1, d, 9, .20, .1); put(fx, creak(d, 100, 150), C["11"], .14, -.3); put(fx, twang(70, 1.4), C["11"] + .05, .26)
# 12: strands worked together
d = L("12")
for i in range(7): put(fx, slide(.16, 1.2), C["12"] + .05 + i * d / 7.6, .18, -.4 + .13 * i); put(fx, clang(900 + 60 * i, .25), C["12"] + .10 + i * d / 7.6, .05, -.4 + .13 * i); put(fx, tick(1500), C["12"] + .1 + i * d / 7.6, .07)
put(fx, creak(d * .8, 150, 260), C["12"] + .1, .14); put(fx, clunk(140), C["12"] + d * .88, .44)
# 13: one loop
d = L("13"); put(fx, hit(2.0), W(22.85), .50); put(fx, hum(d + .2, 62, 82), C["13"], .42); put(fx, rope(d, .4, 1), C["13"], .28)
for i in range(8): put(fx, tick(1200 + 70 * i), C["13"] + .04 + i * .09, .06, np.sin(i / 8 * 6.28))
# 14: over the tower; up, then along
d = L("14"); put(fx, rope(d), C["14"], .26); sheaves(C["14"] + 1.0, .75, 8, .34, .1); put(fx, whoosh(1.9, 90, 1300, .6), C["14"] + .3, .30); put(fx, boom(1.0, 50), W(24.65), .30); put(fx, whoosh(.5, 200, 2200, .5), W(25.4), .22)
# 15: the big wheel never stops
d = L("15"); put(fx, motor(d), C["15"], .46); put(fx, rope(d), C["15"], .30); put(fx, hum(d, 49, 49), C["15"], .44)
for i in range(6): put(fx, clunk(70), C["15"] + .1 + i * .3, .13, np.sin(i))
# 16: six metres a second
d = L("16"); put(fx, whoosh(d + .2, 120, 3200, .7), C["16"] - .05, .50); put(fx, rope(d, .3, 1.15), C["16"], .36)
for i in range(6): put(fx, tick(1000 + 130 * i), C["16"] + (i + 1) / 6, .10)
put(fx, hit(1.2), C["16"] + 1.0, .36)
# 17: waiting
d = L("17"); put(fx, rope(d), C["17"], .16, -.4); put(fx, chime(), C["17"] + .08, .07, .4)
for p in (-.6, .6): put(fx, muf(crowd(d, .7), 1500), C["17"], .09, p)
# 18: the hand put together
d = L("18"); put(fx, slide(1.0, 1.1), C["18"] + .45, .26); put(fx, spring(.7), C["18"] + .9, .20, .2); put(fx, clunk(150), C["18"] + 1.25, .36); put(fx, grip(), W(33.50), .74)
# 19, 20: in comes the gondola; the hand lets go; the rope runs on alone
d = L("19"); put(fx, whoosh(1.5, 90, 1500, .7), C["19"], .36, .3); put(fx, rope(d, 1, 1), C["19"], .22); put(fx, tyres(d - .9, 130, 88), C["19"] + .9, .28, -.1); put(fx, grip(), W(35.36), .70, -.1)
d = L("20"); put(fx, rope(d + .05, 1.1, 1.1), C["20"], .62); put(fx, clunk(210), C["20"] + .05, .24)
# 21, 22: slow, in, door
d = L("21"); put(fx, tyres(d, 84, 40), C["21"], .34); put(fx, creak(.7, 120, 90), C["21"] + .2, .07); [put(fx, step(), C["21"] + .1 + .3 * i, .20, -.3) for i in range(4)]
d = L("22"); put(fx, tyres(d, 38, 38), C["22"], .16); [put(fx, step(), C["22"] + .04 + .13 * i, .42, .2) for i in range(5)]; put(fx, slide(.55, 1.0), W(39.25), .30, .2); put(fx, clunk(165), W(39.72), .58, .2); put(fx, muf(boom(.4, 90)), W(39.72), .30)
# 23: two speeds heard at once
d = L("23"); put(fx, rope(d, 1.15, 1.15), C["23"], .48, .5); put(fx, tyres(d, 40, 40), C["23"], .28, -.5)
# 24: grabbing at full speed
d = L("24"); put(fx, rope(d * .55, 1.1, 1.1), C["24"], .34, .3); k = C["24"] + d * .52; put(fx, grip(), k, .95); put(fx, hit(1.8), k + .01, .85); put(fx, creak(.8, 120, 210), k + .03, .50); put(fx, whoosh(.6, 120, 2600, .25), k, .55)
for i in range(7): put(fx, clang(1500 + 260 * rng.random(), .3), k + .05 + i * .07, .07, rng.uniform(-.6, .6)) # windows rattle
# 25, 26: tyres wind it up until both notes meet
d = L("25"); put(fx, tyres(d + .05, 42, 150), C["25"], .60); put(fx, whoosh(d, 80, 1700, .92), C["25"], .36); put(fx, rope(d, 1, 1), C["25"], .16, .5)
d = L("26"); put(fx, rope(d), C["26"], .36); put(fx, tyres(d, 150, 156), C["26"], .30); put(fx, hum(d, 104, 104), C["26"], .42)
# 27: click
d = L("27"); put(fx, rope(d * .8), C["27"], .34); put(fx, spring(.6), C["27"] + .7, .12); k = C["27"] + d * .79; put(fx, grip(), k, 1.0); put(fx, hit(1.4), k, .46)
# 28: out over the ravine
d = L("28"); put(fx, hit(2.8), C["28"] + .02, .46); put(fx, gust(d + .4), C["28"], .50); put(fx, whoosh(.9, 60, 900, .3), C["28"] - .1, .34); put(fx, creak(1.2, 90, 120), C["28"] + .5, .08, .2); put(fx, bird(2400, 2), C["28"] + 1.3, .02, .7)
# 29: the power goes; the spring does not care
d = L("29"); t = T(.75); put(fx, fade(motor(.75) * np.interp(t, [0, .75], [1, 0]), .01, .1), C["29"], .30); put(fx, fade(filt(sum(np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, .75], [170, 34])) / SR * h) / h for h in range(1, 7)), 30, 1200), .01, .12), C["29"], .32); put(fx, clunk(95), W(51.95), .55); put(fx, gust(d), C["29"] + .3, .26); put(fx, grip() * .6, W(52.72), .50)
# 30: the whole line
d = L("30"); put(fx, hit(2.8), C["30"] + .02, .62); put(fx, rope(d, .7, .7), C["30"], .16); sheaves(C["30"] + .9, .8, 8, .10, .1); put(fx, gust(d), C["30"], .26); put(fx, bird(3000, 4), C["30"] + .7, .03, -.6)
# 31: one knock, then nothing
put(fx, clunk(80), C["31"], 1.0)
# 32: the people who did it
for i in range(90): p = -1 if i % 2 else 1; t = rng.random() * .9; put(fx, step(), C["32"] + .02 + t, .30 * rng.random(), p * rng.uniform(.2, 1) * (1 - t / 1.2))
put(fx, hit(3), W(57.25), .60); put(fx, gust(1.9), C["32"] + .2, .16); put(fx, bird(2800, 4), C["32"] + 1.3, .03, .5)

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
S *= curve([(0, 1), (C["31"] + .14, 1), (C["31"] + .24, 0), (C["32"] - .02, 0), (C["32"], 1), (DUR, 1)])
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
print("speech band, voice minus fx (dB):", " ".join(f"{k}:{20 * np.log10(np.sqrt((bp(vo)[int(C[k] * SR):int(C[k] * SR) + SR] ** 2).mean()) / np.sqrt((bp((S * duck)[0])[int(C[k] * SR):int(C[k] * SR) + SR] ** 2).mean() + 1e-12)):.0f}" for k in C if k != "31"))
save(f"{R}/renders/vo.wav", np.stack([vo, vo]))

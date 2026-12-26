#!/usr/bin/env python3
"""Sound for the MRT film: no music, every action has its own sound. All effects are synthesised here (no samples); only the voice is a recording.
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
air = st(90, 700); hiss = st(1400, 6500); low = st(28, 120); cave = st(140, 420)
amb += air * bed([(0, C["2a"], .7), (C["2b"], C["3"], .8), (C["3"], C["4a"], .6), (C["7b"], C["9"], .7), (C["12"], C["13b"], .6)]) * .040
amb += hiss * bed([(0, C["3"], .5), (C["7b"], C["9"], .4), (C["12"], C["13a"], .5)]) * .009
amb += low * bed([(C["4a"], C["7b"], 1), (C["9"], C["12"], .6), (C["13b"], C["15"], .8), (C["16"], DUR, .7)]) * .10
amb += cave * bed([(C["4a"], C["6a"], 1), (C["6b"], C["7b"], .6)]) * .030
S0 = lambda a, b: idle(b - a)
for a, b, g in ((C["2a"], C["2b"], .20), (C["2b"], C["3"], .10), (C["7a"], C["7b"], .05), (C["8b"], C["8c"], .12), (C["8c"], C["9"], .07), (C["9"], C["10"], .07), (C["13a"], C["13b"], .20), (C["14"], C["15"], .05)): put(fx, idle(b - a), a, g, -.2); put(fx, idle(b - a), a, g, .2)
# 1: the train comes past, the track runs out
put(fx, train(2.4, .55, 330), -.15, .50, -.35); put(fx, whoosh(.5), C["2a"] - .3, .3)
# 2: horns, motorbikes, the whole street
put(fx, hit(1.2), C["2a"], .35)
for t, f, p, g in ((.10, 415, -.5, .20), (.55, 350, .5, .17), (.95, 440, .1, .14), (1.30, 392, -.7, .12)): put(fx, carhorn(.32 if t < .5 else .2, f), C["2a"] + t, g, p)
put(fx, bike(1.4), C["2a"] + .25, .16, .2); put(fx, bike(1.3, 80, 140), C["2b"] + .4, .08, -.5)
put(fx, whoosh(1.6, 180, 1800, .5), C["2b"] - .15, .28)
for t, f, p in ((.6, 370, .6), (1.5, 415, -.6), (1.9, 330, .2)): put(fx, carhorn(.22, f), C["2b"] + t, .055, p)
# 3: the city cut open, then the line runs
put(fx, whoosh(1.1, 90, 1500, .75), C["3"] - .05, .55); put(fx, rumble(1.2), C["3"], .7); put(fx, stones(1.0, 80), C["3"] + .1, .4); put(fx, hit(2.2), C["3"] + .88, .75)
for i in range(22): put(fx, tick(900 + 45 * i), C["3"] + 1.0 + i * .062, .15, -.8 + i * .073)
put(fx, clunk(170), C["3"] + 1.62, .35, -.2); put(fx, clunk(190), C["3"] + 1.98, .35, .6)
# 4: down through the rock to the water
put(fx, whoosh(1.9, 80, 1100, .55), C["4a"], .5); put(fx, boom(2, 38), C["4a"] + 1.55, .55)
for t, f, p, g in ((.15, 1150, -.4, .30), (.62, 900, .5, .24), (1.02, 1420, -.1, .26), (1.45, 1050, .3, .22)): put(fx, drip(f), C["4b"] + t, g, p); put(fx, drip(f), C["4b"] + t + .21, g * .35, -p); put(fx, drip(f), C["4b"] + t + .42, g * .14, p)
put(fx, bubbles(1.7, 14, 160, 500), C["4b"], .10)
# 5: the machine breaks in and its slurry runs away
put(fx, tbm(C["6a"] - C["5"]), C["5"], .30, -.4); put(fx, hit(1.6), C["5"] + .02, .6, -.3); put(fx, stones(.8, 90), C["5"] + .02, .6, -.1); put(fx, pourm(2.45), C["5"] + .15, .62, .25); put(fx, bubbles(2.2, 60, 60, 220), C["5"] + .4, .35, .35)
# 6: the special machine starts to turn, then pushes through thick slurry
put(fx, clunk(70), C["6a"] + .02, .7); put(fx, tbm(C["7a"] - C["6a"]), C["6a"], .42); y = motor(1.5) * np.linspace(.2, 1, int(1.5 * SR)); put(fx, y, C["6a"] + .1, .16)
for t in np.arange(.35, 2.9, .42): put(fx, clang(170 + 30 * rng.random(), .5), C["6a"] + t, .06, rng.uniform(-.5, .5))
put(fx, bubbles(1.2, 55, 45, 170), C["6b"], .55, .2); put(fx, stones(1.0, 40), C["6b"] + .1, .18)
# 7: pressure climbs, the mud comes out, the road drops
d7 = C["7b"] - C["7a"]; put(fx, tbm(d7), C["7a"], .22, -.4); y = filt(noise(1.5), 60, 700); y *= np.linspace(0, 1, len(y)) ** 1.6; put(fx, y, C["7a"], .55); put(fx, creak(1.3, 60, 110), C["7a"] + .15, .4); put(fx, bubbles(1.4, 60, 60, 260), C["7a"] + .1, .4); put(fx, pourm(d7 - 1.35, 200, 2600), C["7a"] + 1.35, .5, .1); put(fx, hit(1.0), C["7a"] + 1.35, .45)
B = C["7b"] + .03; put(fx, hit(2.6), B, 1.2); put(fx, rumble(1.1), B, .9); put(fx, stones(.9, 150), B, .65)
for i in range(9): put(fx, filt(noise(.06), 500, 6500) * np.exp(-T(.06) * 52), B + i * .035 + rng.random() * .02, .6, rng.uniform(-.7, .7))
put(fx, boom(1.4, 46), B + .36, .8); put(fx, bubbles(.5, 25, 60, 200), B + .4, .4)
# 8: cement pumped in, then the measuring
put(fx, pumpm(C["8b"] - C["8a"]), C["8a"], .30, -.2); put(fx, pourm(C["8b"] - C["8a"] - .02, 180, 2400), C["8a"], .50, .1)
for t in (.42, .62, 1.12): put(fx, beep(), C["8b"] + t, .10, .15)
for t in (.10, .30, .72): put(fx, beep(2350 if t < .5 else 3100, .1 if t < .5 else .22), C["8c"] + t, .10, -.4)
put(fx, clunk(260), C["8b"] + .05, .18, -.2)
# 9: one tunnel fits, the second one does not
put(fx, whoosh(1.4, 100, 1500, .55), C["9"], .4)
T1, T2 = W(35.86), W(36.42); 
for t, p in ((T1, .45), (T2, -.45)): put(fx, drill(.42), t - .1, .30, p); put(fx, hit(1.4), t + .16, .8, p); put(fx, stones(.4, 40), t + .1, .4, p)
for t, p in ((W(36.95), .4), (W(37.1), -.4)): put(fx, filt(np.sign(np.sin(2 * np.pi * 155 * T(.16))), 80, 1500) * np.exp(-T(.16) * 9), t, .22, p)
# 10: upper train, lower train
put(fx, clunk(80), C["10"] + .02, .5); 
for t, p in ((W(38.05), .3), (W(39.15), .1)): y = train(1.5, .62, 260); put(fx, y, t - .15, .42, p); put(fx, hit(1.2), t + .85, .5, p)
put(fx, door(), W(39.55), .12, .3); put(fx, door(), W(40.55), .10, 0)
# 11: one knock per level
for i in range(7): t = C["11"] + .32 + [0, .42, .70, .93, 1.15, 1.40, 1.78][i]; put(fx, clunk(190 - i * 17), t, .34, (-.3, .3)[i % 2]); 
put(fx, whoosh(2.4, 80, 1000, .5), C["11"] + .05, .34); put(fx, boom(2, 33), C["11"] + 2.2, .7)
# 12: out into the light
put(fx, train(2.5, .82, 300), C["12"] - .15, .60, 0); put(fx, filt(noise(1.0), 60, 300) * np.linspace(1, 0, SR), C["12"], .5)
# 13: horns above; below, the train goes straight through
for t, f, p, g in ((.06, 392, .4, .20), (.42, 440, -.5, .18), (.62, 440, -.5, .15), (1.02, 350, .2, .2), (1.3, 415, -.2, .13)): put(fx, carhorn(.28 if t < .1 or t > .9 else .14, f), C["13a"] + t, g, p)
put(fx, whoosh(.65, 90, 1700, .5), C["13b"] - .1, .65); put(fx, hit(1.2), C["13b"] + .42, .5); put(fx, train(1.7, .66, 350), C["13b"] + .15, .85, 0)
# 14: everything together
put(fx, whoosh(1.5, 120, 2600, .6), C["14"], .4); put(fx, train(2.4, .35, 300), C["14"], .30, .3); put(fx, hit(2.6), C["14"] + 1.3, .7); put(fx, clang(392, 1.0), C["14"] + 1.3, .10); put(fx, clang(588, 1.0), C["14"] + 1.32, .07)
for t, f, p in ((.5, 415, -.6), (1.2, 370, .6)): put(fx, carhorn(.2, f), C["14"] + t, .05, p)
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
S = fx * .42 + amb; S *= curve([(0, 1), (C['5'], 1), (C['5'] + .3, .62), (C['7b'] - .15, .55), (C['7b'], 1), (C['8a'], 1), (C['8a'] + .2, .7), (C['8b'], .7), (C['8b'] + .1, 1), (DUR, 1)]); S *= curve([(0, 1), (DUR - .7, 1), (DUR, 0)])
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

#!/usr/bin/env python3
"""Music, sound effects and final mix for the Kenyir dam film. Everything is synthesised here (no samples, no copyright);
only the voice is a recording. Output: renders/mix.wav (48 kHz stereo). All times are film seconds."""
import os, re, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(f"{R}/renders", exist_ok=True)
js = open(f"{R}/assets/timing.js").read(); DUR = float(re.search(r"DUR = ([\d.]+)", js)[1]); LEAD = float(re.search(r"LEAD = ([\d.]+)", js)[1])
PAUSES = [tuple(map(float, x)) for x in re.findall(r"\[([\d.]+), ([\d.]+)\]", re.search(r"PAUSES = \[(.*?)\];", js)[1])]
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

# ---------- music: B minor to D major, 88 BPM ----------
BEAT = 60 / 88; BAR = 4 * BEAT; pad, bell, bass, drum, arp = bus(), bus(), bus(), bus(), bus()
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
# chapters: energy of each layer
A = lambda t: next(v for e, v in [(11.3, "hook"), (18.0, "calm"), (26.0, "build"), (34.4, "climb"), (41.6, "storm"), (48.2, "trap"), (52.9, "raft"), (56.4, "safe"), (67.2, "open"), (72.4, "then"), (999, "end")] if t < e)
LV = dict(hook=(.85, .6, .5, .55, .45), calm=(.75, .85, 0, 0, 0), build=(.8, .6, .7, .5, .35), climb=(.9, .7, 1, 1.05, .8), storm=(1.05, .25, 1.1, 1.1, .55), trap=(.95, .75, .15, .1, 0), raft=(.9, .6, .8, .6, .6), safe=(1, 1, .6, .4, .6), open=(1.05, 1, 1, 1.05, .9), then=(.9, 1, .3, .15, .4), end=(1.05, 1.1, .6, .5, .5))
CH = [(47, [59, 62, 66]), (43, [59, 62, 67]), (50, [57, 62, 66]), (45, [57, 61, 64])]; MEL = [[78, None, 74, 76], [79, None, 78, 74], [81, None, 78, 76], [76, 73, None, 69]]
START = 56.54 - 21 * BAR # a bar line falls exactly on "Tahun 1985"
START -= np.ceil(START / BAR) * BAR if START > 0 else 0
b = 0
while START + b * BAR < DUR:
    t0 = START + b * BAR; c = (b - round((56.54 - START) / BAR) + 2) % 4; root, tri = CH[c]; a = LV[A(max(0, t0 + .05))]
    for i, m in enumerate(tri + [tri[0] + 12]): put(pad, padnote(m, BAR + 1.1), t0, .036 * a[0], (-.6, .2, .6, -.2)[i])
    put(pad, padnote(root - 12, BAR + .8), t0, .055 * a[0])
    for i in range(4):
        t = t0 + i * BEAT; a = LV[A(max(0, t))]
        if MEL[c][i] and a[1]: put(bell, gong(MEL[c][i] - (12 if b % 2 else 0)), t, .085 * a[1], (-.4, 0, .4, .1)[i])
        if a[3] and i in (0, 2): put(drum, taiko(50 if i == 0 else 60), t, .34 * a[3] * (1 if i == 0 else .6))
        if a[3] > .7: put(drum, taiko(82, .5, .9), t + BEAT * .75, .1 * a[3], .35)
        for h in range(2):
            if a[2]:
                tt = T(BEAT / 2 * .95); y = sum(np.sin(2 * np.pi * hz(root - 12 + (12 if (i * 2 + h) % 8 == 7 else 0)) * k * tt) / k for k in range(1, 6)) * np.exp(-tt * 6); put(bass, fade(y, .004, .03), t + h * BEAT / 2, .13 * a[2])
            if a[3] >= .5: put(drum, filt(noise(.05), 6500) * np.exp(-T(.05) * 80), t + h * BEAT / 2, .045 * a[3], .3 if h else -.3)
        for s in range(4):
            if a[4]: put(arp, pluck(tri[(0, 1, 2, 1, 2, 0, 1, 2)[(i * 4 + s) % 8]] + (24 if s % 4 == 2 else 12)), t + s * BEAT / 4, .052 * a[4], np.sin(i * 4 + s) * .7)
    b += 1
music = pad + bell + bass + drum + arp
music *= curve([(0, .0), (.25, .75), (1.5, .75), (1.8, .5), (2.9, .5), (3.05, .95), (7.2, .95), (7.4, .28), (11.2, .3), (11.4, .85), (34.4, 1), (41.4, 1.05), (42.4, .7), (48, .8), (56.4, .9), (56.6, 1.1), (67, 1.1), (67.9, .85), (72.4, 1.05), (76.5, .95), (DUR, 0)])

# ---------- effects ----------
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
def bird(f0=2300, k=3): # small forest whistles
    y = np.zeros(int(.9 * SR))
    for i in range(k): d = .13; t = T(d); f = f0 * (1 + .18 * np.sin(np.pi * t / d + i)) * (1 - .06 * i); n = fade(np.sin(2 * np.pi * np.cumsum(f) / SR), .02, .06); o = int(i * .2 * SR); y[o:o + len(n)] += n
    return y
def trumpet(d=1.35, f=420): # elephant: a rising, rasping brass cry
    t = T(d); u = t / d; fr = f * (1 + .75 * np.sin(np.pi * np.clip(u * 1.15, 0, 1)) ** .8) * (1 + .03 * np.sin(2 * np.pi * 27 * t)); ph = 2 * np.pi * np.cumsum(fr) / SR; y = sum(np.sin(ph * k + .8 * np.sin(2 * np.pi * 61 * t)) / k ** .75 for k in range(1, 10)); y = y * (1 + .35 * filt(noise(d), None, 90) * 6) + filt(noise(d), 800, 3800) * .5; return fade(filt(y, 380, 4200), .07, .35)
def rumble_el(d=2.2): t = T(d); return fade(sum(np.sin(2 * np.pi * f * t * (1 + .01 * np.sin(5 * t))) * a for f, a in ((28, 1), (56, .7), (84, .4), (112, .2))) * (1 + .5 * np.sin(2 * np.pi * 14 * t)), .4, .8)
def thunder(d=4.5): n = filt(noise(d), 28, 260); t = T(d); e = np.exp(-t * .9) * (1 + .8 * np.abs(filt(noise(d), None, 5)) * 60); y = n * np.clip(e, 0, 3); c = filt(noise(.3) * np.exp(-T(.3) * 14), 200, 5000); y[:len(c)] += c * .6; return fade(y, .003, 1.5)
def outboard(d, f=92): t = T(d); w = 1 + .02 * np.sin(2 * np.pi * .7 * t); ph = np.cumsum(f * w) / SR; y = sum(np.sin(2 * np.pi * ph * k + k * k) / k ** .8 for k in range(1, 12)); return fade(filt(y * (1 + .3 * np.sin(2 * np.pi * ph / 2)) + filt(noise(d), 400, 2600) * .9, 70, 2600), .8, 1.2)
def diesel(d, f=31): t = T(d); ph = np.cumsum(f * (1 + .1 * np.sin(2 * np.pi * .23 * t))) / SR; y = np.sign(np.sin(2 * np.pi * ph)) * .5 + sum(np.sin(2 * np.pi * ph * k) / k for k in range(1, 10)); return fade(filt(y + filt(noise(d), 60, 900) * 1.2, 45, 1100), 1, 1.2)
def rocks(d=1.6): # a load of stone tipped out
    y = np.zeros(int(d * SR))
    for i in range(42): p = filt(noise(.06) * np.exp(-T(.06) * 60), 150, 1200 + 1500 * rng.random()); o = int((rng.random() ** 1.4) * (d - .1) * SR); y[o:o + len(p)] += p * rng.uniform(.3, 1)
    return y
def bubbles(d=1.5):
    y = np.zeros(int(d * SR))
    for i in range(38): L = rng.uniform(.03, .09); t = T(L); f = rng.uniform(260, 900); p = np.sin(2 * np.pi * (f * t + f * 4 * t * t)) * np.exp(-t * 40); o = int((rng.random() ** 1.6) * (d - .1) * SR); y[o:o + len(p)] += p * rng.uniform(.3, 1)
    return y
def count(t, d, n=16):
    for i in range(n): put(fx, tick(1900 + 40 * i), t + d * (1 - (1 - i / n) ** .4), .05, .1)
# beds: lake water, the forest of 1978, rain, wind
tt0 = T(DUR); lap = filt(noise(DUR), 160, 1000)[:N] * (1 + .5 * np.sin(2 * np.pi * .19 * tt0) * np.sin(2 * np.pi * .43 * tt0)); lap2 = filt(noise(DUR), 160, 1200)[:N] * (1 + .4 * np.sin(2 * np.pi * .23 * tt0 + 1))
lv = curve([(0, 1), (1.4, 1), (1.75, 0), (7.35, 0), (7.6, .6), (9, .1), (13, .5), (15, 1), (17, .5), (19, .1), (23, .8), (25.6, .3), (27, 0), (35, 0), (38, .7), (42, .5), (48, .9), (55, .8), (57, .3), (62, .1), (67.6, .1), (68.2, 1), (79, .8), (DUR, 0)]) * .05; amb += np.stack([lap * lv, lap2 * lv])
uw = np.stack([filt(noise(DUR), 35, 210)[:N] for _ in (0, 1)]) * curve([(0, 0), (1.55, 0), (1.75, 1), (7.2, 1), (7.45, 0), (DUR, 0)]) * .3; amb += uw
cic = filt(noise(DUR), 3600, 6800)[:N] * (1 + .6 * np.sin(2 * np.pi * 31 * tt0)) * (.7 + .3 * np.sin(2 * np.pi * .21 * tt0)); cv = curve([(0, .25), (1.4, .25), (1.7, 0), (10.4, 0), (11.6, 1), (17.5, 1), (22, .5), (25, .1), (34, 0), (46, 0), (50, .45), (56, .4), (57, 0), (68, 0), (69, .4), (DUR, .3)]) * .0085; amb += np.stack([cic * cv, np.roll(cic, 900) * cv])
rain = np.stack([filt(noise(DUR), 900, 9000)[:N] + .8 * filt(noise(DUR), 200, 1200)[:N] for _ in (0, 1)]) * curve([(0, 0), (34.9, 0), (36.4, 1), (42, 1), (44.4, .35), (47.5, .1), (49, 0), (DUR, 0)]) * .06; amb += rain
wind = filt(noise(DUR), 150, 480)[:N] * curve([(0, 0), (8, 0), (9, .8), (11, .3), (30, .2), (33, .7), (37, 1.2), (41, 1), (44, .3), (56, .3), (58, .9), (63, 1), (66, .7), (67.5, 1.3), (68.2, 0), (DUR, .1)]) * .055; amb += wind
for t, p, f in ((11.6, -.5, 2300), (12.9, .6, 1900), (14.4, .2, 2700), (16.2, -.7, 2100), (17.0, .5, 2500), (54.6, .5, 2300), (69.2, -.6, 2200), (72.0, .5, 2600), (74.6, -.3, 2100), (76.6, .6, 2400)): put(amb, bird(f, 2 + int(f) % 3), t, .03, p)
put(fx, filt(noise(.9) * np.exp(-T(.9) * 6), 250, 5000), 1.55, .3); put(fx, bubbles(1.8), 1.7, .4); put(fx, bubbles(1.4), 4.6, .16); put(fx, whoosh(.9, 120, 900, .3), 1.5, .5)
put(fx, whoosh(.6), 2.5, .45); put(fx, hit(2.2), 2.98, .8)                      # big title
for i in range(26): put(fx, filt(noise(.035), 900 + rng.random() * 3000, 9000) * np.exp(-T(.035) * 40), 6.9 + i * .025 + rng.random() * .012, .3 * (1 - i / 40), rng.uniform(-.9, .9)) # slices
rw = T(3.9); sp = np.interp(rw, [0, .9, 2.9, 3.9], [.3, 1, 1, .2]); put(fx, fade(np.sin(2 * np.pi * np.cumsum(300 + 1100 * sp + 260 * np.sin(2 * np.pi * np.cumsum(5 + 16 * sp) / SR)) / SR) * .3 + filt(noise(3.9), 700, 5200) * sp * .5, .25, .3), 7.3, .1)
put(fx, boom(3.6, 40)[::-1], 7.6, .5); put(fx, filt(noise(1.6), 200, 4000) * np.linspace(1, 0, int(1.6 * SR)) ** 2, 7.35, .2); put(fx, hit(2.4), 11.3, .55)
put(fx, whoosh(3.0, 300, 2600, .8), 18.3, .22); put(fx, tick(1800), 21.3, .2)
put(amb, diesel(3.6), 22.6, .035, .5); put(amb, filt(noise(3.6), 120, 900) * np.hanning(int(3.6 * SR)), 22.4, .11)
put(amb, diesel(9.2), 25.9, .075, -.2); put(amb, diesel(8.6, 37), 26.3, .055, .5)
for t, p in ((26.5, .3), (28.3, -.4), (29.6, .5), (31.0, 0)): put(fx, rocks(), t, .42, p)
for t, g in ((26.3, .45), (29.7, .5)): put(fx, hit(1.4), t, g)
put(fx, whoosh(1.0, 200, 2600), 31.0, .4); put(fx, hit(2.6), 31.85, .75)
for t, g, p in ((35.0, .35, -.6), (37.15, .8, .2), (39.0, .9, -.3), (41.1, .6, .5)): put(fx, thunder(), t + (.12 if g > .5 else 0), g, p)
put(fx, boom(2.6, 38)[::-1], 38.3, .4); put(fx, hit(2.6), 40.87, .6)
put(fx, trumpet(1.3, 410), 42.95, .035, -.4); put(fx, trumpet(1.5, 450), 45.6, .05, .3); put(fx, trumpet(1.0, 620), 46.9, .022, -.5); put(fx, rumble_el(), 43.6, .08); put(fx, rumble_el(), 47.6, .06)
put(amb, outboard(6.6), 47.7, .035, .2); put(amb, outboard(6.0, 104), 47.2, .025, -.6)
put(fx, tick(1500), 52.3, .15); put(fx, hit(1.8), 53.26, .4); put(fx, trumpet(1.6, 440), 54.75, .055, .1); put(fx, whoosh(1.3, 150, 2200, .8), 55.4, .35); put(fx, hit(3), 56.54, .95)
put(fx, whoosh(1.6, 150, 2000, .7), 60.6, .25); put(fx, hit(2), 62.15, .45); put(fx, whoosh(1.5, 400, 4000, .8), 64.5, .16); put(fx, whoosh(1.5, 150, 3600, .8), 66.8, .55); put(fx, filt(noise(.7) * np.exp(-T(.7) * 7), 250, 3500), 68.05, .16)
for i, t in enumerate(np.arange(68.4, 71.5, 2.417)): put(fx, filt(noise(.5) * np.hanning(int(.5 * SR)), 300, 2200), t, .12, .3)
put(amb, outboard(6.4, 118), 70.0, .03, .3); put(fx, hit(3), 75.7, .3)
W = lambda o: LEAD + o + sum(d for t, d in PAUSES if o > t)
for v, d, n in ((16.6, 1, 16), (27.85, 1, 16), (29.95, 1, 16), (49.52, .8, 13), (51.9, 1, 14), (57.42, 1, 18), (59.52, 1, 16)): count(W(v), d, n)
count(49.2, 1, 16)

# ---------- space: one soft hall ----------
ir = np.stack([filt(noise(2.4), 200, 5200) * np.exp(-T(2.4) * 2.6) for _ in range(2)]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
wet = lambda x: np.stack([fftconvolve(x[c], ir[c])[:N] for c in (0, 1)])
music = music + .3 * wet(pad + bell * 1.6 + arp + drum * .4) * (np.abs(curve([(0, 1), (75, 1), (DUR, 0)]))); fx = fx + .16 * wet(fx)
# ---------- voice: only silence is added, never stretched ----------
with wave.open(f"{R}/assets/voiceover.wav") as f: v = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(float) / 32768; vr = f.getframerate(); assert f.getnchannels() == 1
v = resample_poly(v, SR, vr); v = filt(v, 75); v = v + .22 * filt(v, 3000); parts, last = [np.zeros(int(LEAD * SR))], 0
for t, d in PAUSES: i = int(t * SR); parts += [fade(v[last:i], .004, .004), np.zeros(int(d * SR))]; last = i
vo = np.concatenate(parts + [v[last:]]); vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
env = np.sqrt(fftconvolve(vo ** 2, np.ones(int(.03 * SR)) / (.03 * SR), "same").clip(0)); g = np.where(env > .12, (.12 / env.clip(1e-6)) ** .35, 1); vo *= fftconvolve(g, np.ones(480) / 480, "same") # gentle compression
sp = np.sqrt((vo ** 2)[env > .02].mean()); vo *= .135 / sp
k = np.ones(int(.28 * SR)) / int(.28 * SR); talk = fftconvolve((env > .012).astype(float), k, "same").clip(0, 1); duck = 1 - .52 * talk; duckfx = 1 - .3 * talk
music *= .085 / np.sqrt((music ** 2).mean()); mix = music * duck + (fx * .5 + amb) * duckfx + vo
mix = np.stack([filt(m, 28) for m in mix]); np.save("/dev/null", 0) if False else None
raw = f"{R}/renders/raw.wav"
def save(p, y):
    with wave.open(p, "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(y, -1, 1).T * 32767).astype("<i2").tobytes())
def lufs(p): return [float(re.findall(k, subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1]) for k in (r"I:\s+(-?[\d.]+) LUFS", r"Peak:\s+(-?[\d.]+) dBFS")]
peak = np.abs(mix).max(); save(raw, mix / peak * .9); L = lufs(raw)[0]; gain = 10 ** ((-14 - L) / 20) * .9 / peak
for _ in range(3): # set level, then a soft limiter; repeat until the loudness lands on -14
    y = mix * gain; pk = np.maximum(np.abs(y[0]), np.abs(y[1])); from scipy.ndimage import maximum_filter1d as mx, uniform_filter1d as uf; G = np.minimum(1, .8 / mx(pk, 481).clip(1e-6)); y = y * uf(G, 481); save(f"{R}/renders/mix.wav", y); L, P = lufs(f"{R}/renders/mix.wav"); print("LUFS", L, "peak", P); gain *= 10 ** ((-14 - L) / 20)
for n, y in (("music", music * duck), ("fx", (fx * .5 + amb) * duckfx), ("voice", np.stack([vo, vo]))): r = [20 * np.log10(np.sqrt((y[:, int(t * SR):int((t + 5) * SR)] ** 2).mean()) + 1e-9) for t in range(0, int(DUR) - 4, 5)]; print(n.ljust(6), " ".join(f"{x:4.0f}" for x in r))

#!/usr/bin/env python3
"""make_audio.py voice.wav music.mp3 -> renders/mix.wav (48 kHz stereo, -14 LUFS). Effects are synthesised here; the music is cut so its hits land on picture cuts."""
import os, re, subprocess, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
from scipy.ndimage import maximum_filter1d as mx, uniform_filter1d as uf
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(f"{R}/renders", exist_ok=True)
js = open(f"{R}/assets/timing.js").read(); DUR = float(re.search(r"DUR = ([\d.]+)", js)[1]); C = {a: float(b) for a, b in re.findall(r'\["(\w+)", ([\d.]+)\]', js)}
SR = 48000; N = int(SR * DUR); rng = np.random.default_rng(5)
def put(b, y, t, g=1.0, pan=0.0):
    i = int(t * SR); s = max(0, -i); i = max(0, i); j = min(N, i + len(y) - s)
    if j <= i: return
    a = (pan + 1) * np.pi / 4; q = y[s:s + j - i] * g; b[0, i:j] += q * np.cos(a) * 1.414; b[1, i:j] += q * np.sin(a) * 1.414
T = lambda d: np.arange(int(d * SR)) / SR
def filt(y, lo=None, hi=None, o=2): return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos") if lo and hi else butter(o, lo or hi, "high" if lo else "low", fs=SR, output="sos"), y)
noise = lambda d: rng.standard_normal(int(d * SR))
def fade(y, a, r):
    y = y.copy(); a = min(len(y), int(a * SR)); r = min(len(y), int(r * SR))
    if a: y[..., :a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    if r: y[..., -r:] *= np.cos(np.linspace(0, np.pi / 2, r)) ** 2
    return y
nz = lambda y: y / (np.abs(y).max() + 1e-9)
def whoosh(d=.5, lo=250, hi=3500, pk=.55): y = noise(d); t = np.linspace(0, 1, len(y)); e = np.where(t < pk, (t / pk) ** 2.2, ((1 - t) / (1 - pk)) ** 1.8); return nz((filt(y, lo, hi * .35) * (1 - t * .5) + filt(y, hi * .3, hi) * t) * e)
def thud(d=1.0, f=52): t = T(d); y = np.sin(2 * np.pi * (f * t + 2.6 * (1 - np.exp(-t * 20)))) * np.exp(-t * 5); n = noise(.05) * np.linspace(1, 0, int(.05 * SR)); y[:len(n)] += filt(n, None, 1800) * 1.2; return nz(y)
def slap(k=0): t = T(.12); return nz(filt(noise(.12), 900 + 200 * k, 5200) * np.exp(-t * 55) + .8 * filt(noise(.12), 90, 500) * np.exp(-t * 40)) # rubber slipper on tar
def paw(): t = T(.07); return nz(filt(noise(.07), 250, 2600) * np.exp(-t * 80))
def buzz(f): return 2 * ((np.cumsum(f) / SR) % 1) - 1
def form(y, F): return sum(filt(y, a, b, 1) * g for a, b, g in F)
def bark(p=1.0, d=.19): t = T(d); f = p * (250 + 260 * np.exp(-((t - .035) / .045) ** 2)); y = buzz(f) * .8 + noise(d) * .5; y = form(y, ((350 * p, 900 * p, 1), (1100 * p, 1900 * p, .8), (2400, 3800, .3))); return nz(np.tanh(y * 3) * np.minimum(1, t / .006) * np.exp(-np.maximum(0, t - .06) * 26))
def growl(d): t = T(d); w = np.cumsum(rng.standard_normal(len(t))); w = filt(w - w.mean(), None, 4); w = w / (np.abs(w).max() + 1e-9); f = 74 + 9 * w; y = buzz(f) * (.6 + .4 * np.sin(2 * np.pi * np.cumsum(f / 2.0) / SR)) + .35 * noise(d) * (buzz(f) > 0); return nz(fade(form(y, ((120, 420, 1), (500, 950, .6), (1500, 2600, .18))) * (.75 + .25 * np.sin(t * 9)), .15, .25))
def pant(d, rate=3.1, lo=900, hi=3000): t = T(d); ph = (t * rate) % 1; e = np.where(ph < .45, np.sin(ph / .45 * np.pi) ** 1.5, .7 * np.sin((ph - .5).clip(0) / .5 * np.pi) ** 1.5); q = ph < .47; return nz(fade((filt(noise(d), lo, hi) * q + filt(noise(d), lo * .7, hi * .72) * ~q) * e, .05, .15))
def sniff(d, rate=3.3): t = T(d); ph = (t * rate) % 1; return nz(fade(filt(noise(d), 1800, 6500) * np.exp(-((ph - .3) / .13) ** 2), .03, .1))
def glide(f0, f1, d, h=.3, vib=0): t = T(d); f = np.interp(t, [0, d], [f0, f1]) * (1 + vib * np.sin(2 * np.pi * 7 * t)); p = 2 * np.pi * np.cumsum(f) / SR; return fade(np.sin(p) + h * np.sin(2 * p) + h * .5 * np.sin(3 * p), .02, d * .4)
def popp(): t = T(.16); return nz(np.sin(2 * np.pi * np.cumsum(260 + 900 * np.minimum(1, t / .05)) / SR) * np.exp(-t * 26))
def pluck(m, d=.5): t = T(d); f = 440 * 2 ** ((m - 69) / 12); return sum(np.sin(2 * np.pi * f * k * t) / k ** 1.25 * np.exp(-t * (9 + 3.4 * k)) for k in range(1, 7)) * np.minimum(1, t / .002)
def bell(f=880, d=1.4): t = T(d); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * q) for r, a, q in ((1, 1, 3.2), (2.76, .4, 6), (5.4, .2, 10))) * np.minimum(1, t / .002)
def leaves(d=1.0): t = T(d); return nz(filt(noise(d), 2200, 9000) * (np.abs(filt(noise(d), None, 24)) ** 1.2) * np.exp(-t * 2.6))
def water(d): t = T(d); y = filt(noise(d), 500, 6500) * (.8 + .2 * nz(filt(noise(d), None, 9))) + .6 * filt(noise(d), 180, 700); return nz(fade(y, .08, .12))
def heart(): y = np.zeros(int(.5 * SR)); a = thud(.3, 46); b = thud(.25, 52) * .7; y[:len(a)] += a; o = int(.2 * SR); y[o:o + len(b)] += b; return filt(y, None, 260)
def birds(f0): y = np.zeros(int(.7 * SR));  [y.__setitem__(slice(int(i * .16 * SR), int(i * .16 * SR) + int(.1 * SR)), glide(f0 * (1.1 - .05 * i), f0 * (.92 - .04 * i), .1, .05)) for i in range(3)]; return y
fx, amb, comic = np.zeros((2, N)), np.zeros((2, N)), np.zeros((2, N))
end = lambda n: ([v for v in sorted(C.values()) if v > C[n] + .01] + [DUR])[0]
def rel(n, u): return C[n] + u
# ---- this film: extra instruments ----
def click(f=1900): t = T(.09); return nz(filt(noise(.09), 900, 6500) * np.exp(-t * 160) + .7 * np.sin(2 * np.pi * f * t) * np.exp(-t * 120) + .5 * np.sin(2 * np.pi * 240 * t) * np.exp(-t * 70))
def tone(fs, d): t = T(d); return fade(sum(np.sin(2 * np.pi * f * t) for f in fs) / len(fs), .004, .01)
def squeak(f=1500, d=.13): return glide(f, f * 1.5, d, .3, .03)
def pad(ms, d): t = T(d); y = sum(np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * (1 + e) * t + m) for m in ms for e in (-.003, 0, .0034)); return fade(nz(y * (.85 + .15 * np.sin(2 * np.pi * 5 * t))), .25, .5)
def grunt(p=1.0, d=.17): t = T(d); f = p * (118 - 40 * t / d + 9 * np.sin(2 * np.pi * 31 * t)); y = np.sign(buzz(f)) * np.abs(buzz(f)) ** .6 + .7 * noise(d) * (buzz(f) > -.2); y = form(y, ((170 * p, 520 * p, 1), (800 * p, 1500 * p, .5), (2300, 3600, .12))); return nz(np.tanh(y * 2.5) * np.sin(np.pi * np.minimum(1, t / d)) ** .6)
def rustle(d=.4): return nz(filt(noise(d), 1500, 7500) * (np.abs(filt(noise(d), None, 30)) ** 1.1) * np.hanning(int(d * SR)))
def blip(f, d=.05): t = T(d); return np.sin(2 * np.pi * np.cumsum(f * (1 + .9 * t / d)) / SR) * np.sin(np.pi * t / d) ** .7 # one air bubble
def bubl(d, n, lo=300, hi=1100): # many bubbles
    y = np.zeros(int(d * SR))
    for u in rng.uniform(0, max(.01, d - .12), n): b = blip(rng.uniform(lo, hi), rng.uniform(.025, .08)) * rng.uniform(.3, 1); i = int(u * SR); y[i:i + len(b)] += b
    return nz(y)
def splash(d=1.2, big=1.0): # slap of water, body, then falling drops
    t = T(d); y = filt(noise(d), 300, 7500) * np.exp(-t * 5.5 / big) + .9 * filt(noise(d), 60, 420) * np.exp(-t * 7 / big) + .5 * filt(noise(d), 2200, 9500) * np.clip((t - .08) / .15, 0, 1) * np.exp(-t * 3.2 / big) * (.5 + .5 * np.abs(nz(filt(noise(d), None, 45)))); y[:int(.012 * SR)] *= np.linspace(0, 1, int(.012 * SR)); b = bubl(d, int(26 * big), 250, 900) * .3 * np.clip(t / .15, 0, 1) * np.exp(-t * 2); return nz(y + b * np.abs(y).max())
def drop(f=1300): t = T(.09); return nz(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.1 * t / .09)) / SR) * np.exp(-t * 48))
def glass(d=1.1, n=70): # tempered window: crack, then a rain of small cubes
    t = T(d); y = 1.3 * filt(noise(d), 1500, 12000) * np.exp(-t * 26)
    for u, f, a in zip(rng.exponential(.22, n).clip(0, d - .1), rng.uniform(3200, 9800, n), rng.uniform(.08, .4, n)): i = int(u * SR); q = T(.09); b = np.sin(2 * np.pi * f * q) * np.exp(-q * rng.uniform(50, 110)) * a; y[i:i + len(b)] += b[:len(y) - i]
    return nz(y)
def crack(): # laminated: dull knock and a dry crackle
    t = T(.5); y = thud(.5, 95) * .9 + .5 * filt(noise(.5), 1800, 8000) * np.exp(-t * 34)
    for u in rng.uniform(.01, .3, 16): i = int(u * SR); q = T(.018); y[i:i + len(q)] += filt(noise(.018), 2500, 9000) * np.exp(-q * 300) * .45
    return nz(y)
def knock(f=170): t = T(.16); return nz(np.sin(2 * np.pi * f * t) * np.exp(-t * 34) + .5 * filt(noise(.16), 500, 2600) * np.exp(-t * 70))
def motor(d, f0=105, f1=140): t = T(d); f = np.linspace(f0, f1, len(t)); y = buzz(f) * .6 + .5 * buzz(f * 2.01) + .25 * noise(d); return nz(fade(filt(y, 180, 2400), .03, .05))
def gasp(d=.75, p=1.0): t = T(d); y = form(noise(d) + .25 * buzz(p * (240 + 160 * t / d)), ((500 * p, 1100 * p, 1), (1500 * p, 2600 * p, .8), (3000, 5200, .4))); return nz(y * np.clip(t / (d * .75), 0, 1) ** 1.4 * np.clip((d - t) / (d * .15), 0, 1))
def crunch(): t = T(.16); return nz(filt(noise(.16), 1400, 7800) * (np.abs(filt(noise(.16), None, 90)) ** .8) * np.exp(-t * 14))
def groan(d, f=70): t = T(d); y = buzz(f * (1 + .25 * np.sin(2 * np.pi * .9 * t))) ; return nz(fade(form(y, ((160, 420, 1), (600, 1100, .5))), .1, .2)) # car body under load
def tick(k=0): return click(2200 if k % 2 else 1700)
def under(a, b, g=.5): # low, closed-in sound below the surface
    d = b - a; y = nz(filt(noise(d), 40, 260)) * .9 + .35 * nz(filt(noise(d), 200, 520)) * (.6 + .4 * np.sin(2 * np.pi * .7 * T(d))); put(fx, fade(y, .02, .04), a, g * .32); put(fx, fade(filt(bubl(d, int(11 * d), 220, 640), None, 1500), .01, .03), a, g * .42)
def reverb(y, d=1.0, wet=.45): r = noise(d) * np.exp(-T(d) * 5.5); q = fftconvolve(np.pad(y, (0, int(d * SR))), filt(r, 300, 6000)); q = q[:len(y) + int(d * SR)]; return nz(np.pad(y, (0, int(d * SR))) + wet * nz(q))
E = end
# ---- air: river, birds; closed-in inside the car; tiles in the washroom ----
sub = ("k04b", "k16", "k19w", "k19", "k19d", "k19e", "k20a"); inn = ("k02", "k05a", "k07", "k10x", "k14", "k15", "k16a"); tile = ("k20",); dry = ("k12",)
air = fade(filt(noise(DUR), 200, 1100) * .016 + filt(noise(DUR), 3800, 7200) * .003, .05, .3); riv = filt(noise(DUR), 350, 1900) * (.55 + .45 * nz(filt(noise(DUR), None, 2.2))) * .022; g = np.full(N, 1.0)
for L, q in ((sub, .0), (inn, .35), (tile, .1), (dry, .0)):
    for n in L: g[int(C[n] * SR):int(E(n) * SR)] = q
put(amb, (air + riv) * uf(g, 1400), 0, .9)
for n, u, f in (("k00", .1, 2900), ("k04", .4, 2600), ("k06", 1.0, 3000), ("k08", .3, 2700), ("k10a", .8, 3100), ("k17", .5, 2900), ("k22", .7, 2600), ("k23", .8, 2800), ("k25", .5, 3000), ("k25", 2.1, 2500)): put(amb, birds(f), rel(n, u), .028, rng.uniform(-.7, .7))
for n in sub: under(C[n], E(n), .62 if n != "k20a" else .45)
for n in ("k03", "k04", "k04c", "k05", "k06a", "k08", "k10a", "k10", "k13a", "k21", "k24b", "k25"): # small waves against the car
    u = .15
    while C[n] + u < E(n) - .1: d = rng.uniform(.3, .5); put(fx, nz(filt(noise(d), 300, 2600) * np.hanning(int(d * SR)) ** 1.5), rel(n, u), .055, rng.uniform(-.5, .5)); put(fx, blip(rng.uniform(380, 700)), rel(n, u + .15), .035, rng.uniform(-.5, .5)); u += rng.uniform(.45, .7)
# ---- one by one ----
e0 = T(C["k01"] + .25); rev = nz(form(buzz(np.interp(e0, [0, .35, 1.2], [110, 210, 245])), ((110, 480, 1), (700, 1700, .45)))); put(fx, fade(rev, .01, .12), 0, .24, .1); put(fx, knock(120), .02, .5); [put(fx, knock(f), u, .28, p) for f, u, p in ((260, .06, -.3), (330, .13, .3), (210, .19, 0))]; put(fx, whoosh(1.0, 180, 3200, .85), .12, .4)
b = rel("k01", .21); put(fx, splash(2.0, 1.7), b, .95); put(fx, thud(1.5, 40), b, .95); put(fx, whoosh(.9, 300, 6000, .2), b, .3, .3); put(fx, bubl(.9, 30, 200, 700), b + .35, .16)
for k, n in enumerate((.52, .78, 1.02)): put(fx, tone((852, 1477), .11), rel("k02", n), .15)
put(fx, whoosh(.25, 400, 3000), rel("k02", -.1), .15); [put(comic, pluck(m), rel("k02", u), .12) for m, u in ((62, .1), (65, .3))]; put(fx, bubl(.4, 6), rel("k02", .3), .14, .4)
for i in range(6): put(comic, pluck(60 if i % 2 else 64, .3), rel("k02b", .2 + i * .15), .15); put(fx, whoosh(.12, 200, 1200), rel("k02b", .16 + i * .15), .1, .4 if i % 2 else -.4)
put(fx, bubl(.9, 12, 300, 900), rel("k02b", .1), .12)
put(comic, glide(620, 240, .45, .25, .02), rel("k03a", .62), .10); put(fx, knock(240), rel("k03a", 1.0), .3); put(comic, pluck(50, .8), rel("k03a", 1.05), .2)
put(fx, splash(.6, .6), rel("k03", .1), .42, -.3); put(fx, bell(1568, .9), rel("k03", .1), .07); [put(fx, tick(i), rel("k03", .25 + i * .15), .26 + .01 * i, -.2) for i in range(12)]; put(fx, groan(1.2, 62), rel("k03", .8), .06)
put(fx, popp(), rel("k04", .35), .3); put(fx, popp(), rel("k04", .7), .26, .3); put(fx, groan(1.2, 54), rel("k04", .4), .11); put(fx, bubl(1.4, 14, 200, 600), rel("k04", .1), .12)
put(fx, whoosh(.4, 90, 900, .4), rel("k04b", -.1), .4); put(fx, groan(1.1, 46), rel("k04b", .05), .16); put(fx, bubl(1.1, 34, 200, 700), rel("k04b", 0), .2)
put(fx, whoosh(.3, 400, 3600), rel("k04c", -.12), .2); put(comic, bell(1175, .9), rel("k04d", .34), .09); put(comic, pluck(74), rel("k04d", .3), .12)
for u in (.28, .62, .98): put(fx, knock(90), rel("k05a", u - .03), .5); put(fx, click(420), rel("k05a", u + .03), .2)
for i in range(6): put(fx, nz(filt(noise(.1), 400, 2400)) * np.exp(-T(.1) * 40), rel("k05", .08 + i * .19), .2, .3 if i % 2 else -.3)
put(fx, squeak(500, .5), rel("k05", .3), .06); put(fx, glide(380, 300, .8, .4, .06), rel("k05", .2), .05)
put(fx, whoosh(.5, 90, 1300, .5), rel("k06a", .05), .42); [put(fx, popp(), rel("k06a", .12 + i * .07), .16, -.3 + .3 * i) for i in range(3)]; put(fx, groan(.8, 50), rel("k06a", .4), .16)
for u in (.35, .8, 1.3, 1.75): put(fx, knock(135), rel("k06", u), .26, .3)
for u, p in ((.18, -.4), (.5, .4), (.82, -.4), (1.12, .4), (1.45, -.4), (1.78, .4)): put(fx, crunch(), rel("k06", u), .24, p)
put(fx, rustle(.5), rel("k07", .1), .14); put(fx, click(1300), rel("k07", 1.02), .75); put(fx, click(700), rel("k07", 1.07), .4); put(fx, whoosh(.5, 700, 5200, .3), rel("k07", 1.08), .22)
put(fx, motor(.84), rel("k08", .10), .22); put(fx, knock(300), rel("k08", .94), .16); put(comic, bell(1318, .8), rel("k08", .9), .07)
put(fx, whoosh(.4, 300, 3200), rel("k09", -.1), .24); put(fx, splash(.8, .8), rel("k09", .36), .5, -.2); put(fx, splash(.6, .6), rel("k09", .5), .34, -.5)
put(fx, popp(), rel("k10a", .05), .26, -.4); put(fx, popp(), rel("k10a", .22), .26, -.1); [put(comic, pluck(m), rel("k10a", u), .15) for m, u in ((69, .08), (74, .26), (66, .7), (62, .9))]
put(fx, rustle(.5), rel("k10", .35), .14, -.2); put(fx, glide(300, 560, .8, .3, .02), rel("k10", .4), .06); [put(comic, pluck(m), rel("k10", u), .13) for m, u in ((62, .35), (66, .6), (69, .85), (74, 1.1))]; put(fx, squeak(600, .1), rel("k10", 1.2), .07)
for u in (.22, .46, .66, .84, 1.0): put(fx, click(800), rel("k10x", u), .42); put(fx, motor(.05, 80, 60), rel("k10x", u + .02), .2)
[put(fx, nz(filt(noise(.12), 2500, 9000) * (rng.random(int(.12 * SR)) > .97)), rel("k10x", u + .01), .3) for u in (.46, .66, .84, 1.0)]; put(comic, glide(300, 120, .3, .4), rel("k10x", .95), .09)
for u in (.42, .98): put(fx, whoosh(.18, 400, 3600, .7), rel("k11", u - .16), .24); put(fx, crack(), rel("k11", u), .8)
put(fx, whoosh(.4, 300, 4200, .5), rel("k12", -.1), .3); [put(fx, bell(f, .8), rel("k12", u), .09, p) for f, u, p in ((1760, .18, -.3), (1318, .3, 0), (1568, .42, .3))]; put(fx, tone((520, 524), .3), rel("k12", .6), .06)
for u in (.28, .74, 1.12): put(fx, knock(120), rel("k11b", u), .5); put(fx, crack(), rel("k11b", u), .3)
put(comic, glide(420, 180, .4, .3, .03), rel("k11b", 1.34), .1)
put(fx, whoosh(.4, 300, 2600), rel("k13a", .1), .16); put(fx, popp(), rel("k13a", .42), .28, .3); put(comic, bell(1760, .7), rel("k13a", .45), .07, .3)
b = rel("k13", .13); put(fx, click(2300), b, .7, .3); put(fx, glass(1.5, 120), b, .85); put(fx, thud(.8, 60), b, .55); [put(fx, drop(rng.uniform(900, 1700)), b + u, .08, rng.uniform(-.5, .5)) for u in (.7, .82, .95, 1.1)]
[put(comic, bell(f, 1.3), rel("k14", .05), .07) for f in (784, 988, 1175)]; put(fx, whoosh(.2, 300, 3800, .8), rel("k14", .84), .34); put(fx, knock(210), rel("k14", 1.02), .8); put(comic, glide(500, 900, .3, .3, .05), rel("k14", 1.06), .08); put(fx, knock(420), rel("k14", 1.42), .85); [put(comic, bell(f, .6), rel("k14", 1.5 + i * .11), .06) for i, f in enumerate((2093, 2349, 2093, 2349, 2093))]
for i in range(9): put(fx, click(900 + 70 * i), rel("k15", .3 + i * .085), .13)
put(fx, glide(200, 420, .8, .3), rel("k15", .27), .045); b = rel("k15", 1.1); put(fx, click(2500), b, .9); put(fx, crack(), b, .5); put(fx, glass(.6, 40), b + .02, .35)
put(fx, whoosh(.3, 400, 3000), rel("k16a", .1), .14); put(fx, knock(260), rel("k16a", .64), .5); put(fx, click(1100), rel("k16a", .66), .3); put(comic, bell(1568, .9), rel("k16a", .7), .09)
put(fx, whoosh(.4, 90, 900, .4), rel("k16", -.1), .36); [put(comic, pluck(m, .4), rel("k16", u), .19) for m, u in ((50, .1), (54, .32), (57, .54), (50, .8), (49, .98))]; put(fx, bubl(1.1, 26, 250, 800), rel("k16", 0), .2)
for u in (.72, .98, 1.24): put(fx, knock(330), rel("k17", u), .5, -.1)
put(comic, pluck(57), rel("k17", 1.65), .16); put(comic, pluck(56), rel("k17", 1.85), .16); put(fx, whoosh(.25, 300, 3000), rel("k17b", -.1), .18); put(fx, tone((880,), .07), rel("k17b", .28), .09); put(fx, tone((880,), .07), rel("k17b", .52), .09)
# somebody really went through this: no comedy, the music stops
put(fx, pad((38, 45, 50), 4.0), rel("k18a", 0), .055); [put(fx, knock(125), rel("k18a", u), .42) for u in (.31,)]; b = rel("k18a", .95); put(fx, glass(1.3, 90), b, .55); put(fx, thud(1.2, 46), b, .45); put(fx, splash(.9, .7), rel("k18a", 1.7), .22, -.2)
for i in range(3): put(fx, nz(filt(noise(.35), 250, 1500) * np.hanning(int(.35 * SR))), rel("k18", .1 + i * .58), .14, .4); put(fx, splash(.5, .5), rel("k18", .3 + i * .55), .13, -.3)
put(fx, pad((50, 57, 62, 66), 2.2), rel("k18", .1), .045)
put(fx, whoosh(.5, 90, 1000, .4), rel("k19w", -.12), .42); put(fx, groan(1.6, 48), rel("k19w", .2), .16); put(fx, water(1.6), rel("k19w", .1), .07); put(fx, water(1.2), rel("k19", .05), .08); put(fx, heart(), rel("k19", .3), .5); put(fx, heart(), rel("k19", .95), .55)
put(fx, whoosh(.3, 120, 1200), rel("k19d", -.05), .24); [put(fx, heart(), rel("k19d", u), .5) for u in (.1, .7)]; [put(fx, tone((1480,), .05), rel("k19e", u), .14) for u in (0, .32, .62)]; put(fx, tone((1480,), .1), rel("k19e", .92), .2); put(fx, tone((1480,), .1), rel("k19e", 1.06), .2); [put(fx, heart(), rel("k19e", u), .5) for u in (.2, .8, 1.35)]
[put(fx, tick(i), rel("k20a", .08 + i * .16), .16 + .012 * i) for i in range(11)]; put(comic, glide(180, 330, 1.6, .5, .03), rel("k20a", .15), .07); put(fx, heart(), rel("k20a", .5), .5); put(fx, heart(), rel("k20a", 1.0), .6); put(fx, heart(), rel("k20a", 1.4), .7)
put(fx, reverb(splash(.9, .9)), rel("k20", 0), .62); put(fx, reverb(gasp(.7)), rel("k20", .12), .34); [put(fx, reverb(gasp(.34, 1.1), .6), rel("k20", u), .14) for u in (.88, 1.24)]; [put(fx, reverb(drop(rng.uniform(1000, 1800)), .7), rel("k20", u), .12, rng.uniform(-.5, .5)) for u in (.5, .7, .82, 1.02, 1.18, 1.36)]; put(comic, bell(1175, .8), rel("k20", .1), .09)
put(fx, splash(.6, .5), rel("k21", .1), .22, .4); put(fx, rustle(.5), rel("k21", .55), .2, .2); [put(comic, pluck(m), rel("k21", u), .15) for m, u in ((62, .12), (58, .3), (62, .78), (58, .96))]; [put(fx, blip(500 + 80 * i), rel("k21", .3 + i * .33), .08, -.4) for i in range(4)]
put(fx, whoosh(.45, 250, 4200, .3), rel("k21b", 0), .36, .3); put(fx, splash(.9, .9), rel("k21b", .1), .55, .3); put(comic, glide(300, 900, .3, .3, .03), rel("k21b", .02), .1)
put(fx, splash(.6, .5), rel("k22a", .02), .26); [put(fx, reverb(gasp(.4, .9), .3, .1), rel("k22a", u), .15) for u in (.25, .85)]; [put(fx, nz(filt(noise(.12), 150, 1100)) * np.exp(-T(.12) * 30), rel("k22a", u), .3) for u in (.25, .75, 1.2)]
for u in (.1, .36, .62): put(fx, tone((852, 1477), .13), rel("k22", u), .16)
[put(fx, tone((400, 425, 450), .32), rel("k22", u), .09) for u in (1.2,)]; put(fx, bubl(1.4, 14, 200, 600), rel("k22", .2), .1, .5)
for n in ("k22a", "k22"): [put(fx, drop(rng.uniform(1000, 1900)), rel(n, u), .07, rng.uniform(-.4, .4)) for u in np.arange(.1, E(n) - C[n], .17)]
for n, d, q in (("k23", 1.15, .32), ("k23b", 1.0, .24), ("k25a", 1.5, .42)): put(fx, water(d), C[n], q)
put(fx, squeak(700, .25), rel("k23", .95), .1); put(fx, thud(.6, 60), rel("k23", 1.08), .4); [put(fx, tone((740,), .07), rel("k23", u), .09, .4) for u in (.35, .6)]
[put(comic, pluck(m), rel("k23b", u), .16) for m, u in ((62, .05), (66, .18), (69, .31), (74, .44))]; put(fx, whoosh(.5, 300, 3000), rel("k23b", .02), .2)
put(fx, water(1.2), rel("k24", 0), .12); put(comic, glide(260, 620, .8, .3), rel("k24", .05), .07); put(fx, popp(), rel("k24", .68), .34); put(fx, groan(.6, 60), rel("k24", .7), .14)
put(fx, groan(1.1, 56), rel("k24b", .1), .16); put(fx, squeak(420, .4), rel("k24b", .3), .07); put(fx, splash(.8, .5), rel("k24b", .15), .2)
eng = lambda d: nz(form(buzz(95 + 14 * np.sin(2 * np.pi * 1.6 * T(d))), ((90, 420, 1), (600, 1500, .4)))); put(fx, fade(eng(1.5), .05, .04), C["k25a"], .2); put(fx, splash(1.0, .8), rel("k25a", .05), .32, .4); put(fx, splash(1.0, .8), rel("k25a", .7), .28, .4)
put(fx, bubl(1.5, 26, 180, 600), rel("k25", 0), .16, .2); put(fx, glide(140, 46, .5, .6), rel("k25", 0), .16); put(comic, popp(), rel("k25", 1.55), .3); put(comic, bell(1568, .9), rel("k25", 1.6), .09); put(fx, groan(1.2, 50), rel("k25", 1.7), .12); put(fx, bubl(1.2, 40, 200, 700), rel("k25", 1.8), .22, .2); put(fx, grunt(1.0, .2), rel("k25", 2.1), .3, -.4); put(fx, grunt(.9, .2), rel("k25", 2.4), .22, -.4)
for n in ("k05a", "k07", "k10a", "k14", "k17", "k21", "k23", "k24b"): put(fx, whoosh(.22, 500, 5000, .7), C[n] - .14, .12)
# ---- music ----
def load(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout; return np.frombuffer(r, np.float32).reshape(-1, 2).T.astype(float)
M = load(sys.argv[2]); music = np.zeros((2, N))
def seg(a, b, src, g=1, fo=.12, lp=None):
    y = M[:, int(src * SR):int((src + b - a + fo) * SR)].copy(); y = np.stack([filt(c, None, lp) for c in y]) if lp else y; y = fade(y, .01, fo); i = int(a * SR); j = min(N, i + y.shape[1]); music[:, i:j] += y[:, :j - i] * g
def tune(n, notes, st, g=.2):
    for i, m in enumerate(notes):
        if m: put(comic, pluck(m), rel(n, .05 + i * st), g * (1 if i % 2 == 0 else .7), -.15 if i % 2 else .15)
seg(0, rel("k01", .21), .6, 1, .03); seg(C["k03a"], C["k06"], 8.6); seg(C["k07"], C["k10x"], 16.6, 1, .05); seg(C["k10x"], C["k14"], 24.6, 1, .1); seg(C["k15"], C["k16"], 40.6, .8, .2); seg(C["k17"], C["k18a"], 43.65, 1, .3); seg(C["k19w"], C["k20a"], 32.6, 1, .15, 900); seg(C["k21"], C["k23"], 32.6 + 4); seg(C["k23"], C["k25a"], 8.6 + 6, .9, .1); seg(C["k25a"], DUR - .3, 48.6, 1, .3)
tune("k06", [50, 57, 53, 57, 50, 57, 53, 57, 48, 55, 52, 55, 50], .165, .15); tune("k14", [50, 0, 57, 0, 53, 0], .16, .13); tune("k25", [62, 66, 69, 66, 62, 66, 69, 66, 60, 64, 67, 64], .24, .09)
# ---- voice ----
with wave.open(sys.argv[1]) as f: v = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(float) / 32768; vr = f.getframerate(); assert f.getnchannels() == 1
v = filt(resample_poly(v, SR, vr), 75); v = v + .22 * filt(v, 3000); vo = np.pad(fade(v, .003, .03), (0, max(0, N - len(v))))[:N]
env = np.sqrt(fftconvolve(vo ** 2, np.ones(int(.03 * SR)) / (.03 * SR), "same").clip(0)); vo *= uf(np.where(env > .12, (.12 / env.clip(1e-6)) ** .35, 1), 480); vo *= .135 / np.sqrt((vo ** 2)[env > .02].mean())
talk = uf((env > .012).astype(float), int(.28 * SR)); music *= .1 / np.sqrt((music[:, np.abs(music[0]) > 1e-4] ** 2).mean()); duck, dfx = 1 - .5 * talk, 1 - .45 * talk
m2, f2 = music * duck + comic * dfx, (fx * .74 + amb) * dfx; mix = np.stack([filt(q, 28) for q in m2 + f2 + vo]); mix = fade(mix, 0, .25)
def save(p, y):
    with wave.open(p, "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(y, -1, 1).T * 32767).astype("<i2").tobytes())
def lufs(p): return [float(re.findall(k, subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1]) for k in (r"I:\s+(-?[\d.]+) LUFS", r"Peak:\s+(-?[\d.]+) dBFS")]
out = f"{R}/renders/mix.wav"; gain = 1.0
for _ in range(4): y = mix * gain; pk = np.maximum(np.abs(y[0]), np.abs(y[1])); y = y * uf(np.minimum(1, .8 / mx(pk, 481).clip(1e-6)), 481); save(out, y); L, P = lufs(out); print("LUFS", L, "peak", P); gain *= 10 ** ((-14 - L) / 20)
for n, y in (("music", m2), ("fx", f2), ("voice", np.stack([vo, vo]))): print(n.ljust(6), " ".join(f"{20 * np.log10(np.sqrt((y[:, int(t * SR):int((t + 4) * SR)] ** 2).mean()) + 1e-9):4.0f}" for t in range(0, int(DUR) - 3, 4)))
bd = lambda y: filt(y, 300, 4000); vb, ob = bd(vo), bd((m2 + f2).mean(0)); low = []
for t in np.arange(0, DUR - .6, .5):
    a, b = int(t * SR), int((t + .5) * SR)
    if talk[a:b].mean() > .7: low.append((round(float(20 * np.log10(np.sqrt((vb[a:b] ** 2).mean()) / np.sqrt((ob[a:b] ** 2).mean() + 1e-12))), 1), float(t)))
print("voice least clear (dB above the rest, s):", sorted(low)[:12])
SB = [(float(a), float(e) if e else None) for a, e in re.findall(r'\[([\d.]+), "[^"]+"(?:, ([\d.]+))?\]', js)]; SB = [(a, e or SB[i + 1][0]) for i, (a, e) in enumerate(SB)]; print("spoken without subtitle at", [round(float(t), 2) for t in np.arange(0, DUR - .3, .1) if env[int(t * SR)] > .03 and not any(a - .1 <= t <= b + .12 for a, b in SB)])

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
def squeal(d=.5, p=1.0): t = T(d); f = p * (620 + 380 * np.sin(np.pi * t / d) + 40 * np.sin(2 * np.pi * 24 * t)); y = buzz(f) * .8 + .4 * noise(d); return nz(fade(np.tanh(form(y, ((700, 1500, 1), (1900, 3300, .8), (3600, 5200, .3))) * 2.4), .03, .14))
def hoof(k=0): t = T(.11); return nz(filt(noise(.11), 180, 1500) * np.exp(-t * 60) + .9 * np.sin(2 * np.pi * (78 + 8 * k) * t) * np.exp(-t * 34) + .3 * filt(noise(.11), 1800, 4200) * np.exp(-t * 130))
def chirp(): return glide(1500, 2300, .09, .15) # piglet squeak
def gallop(a, b, cyc, g0, g1, pan=.2):
    t, k = a, 0
    while t < b:
        for d in (0, .09, .46, .57): u = t + d * cyc; u < b and put(fx, hoof(k % 3), u, np.interp(u, [a, b], [g0, g1]) * rng.uniform(.8, 1.1), pan)
        t += cyc; k += 1
def steps(a, b, dt, g, pan=0, f=slap):
    k = 0
    while a + k * dt < b: put(fx, f(k % 3), a + k * dt, g * rng.uniform(.8, 1.1), pan * (1 if k % 2 else -1)); k += 1
def rustle(d=.4): return nz(filt(noise(d), 1500, 7500) * (np.abs(filt(noise(d), None, 30)) ** 1.1) * np.hanning(int(d * SR)))
# ---- air ----
shop = ("k06", "k07s", "k07", "k07c"); xr = ("k15", "k15b"); air = fade(filt(noise(DUR), 200, 1100) * .02 + filt(noise(DUR), 3800, 7200) * .0035, .1, .3); g = np.full(N, 1.0)
for n in shop: g[int(C[n] * SR):int(end(n) * SR)] = .3
for n in xr: g[int(C[n] * SR):int(end(n) * SR)] = 0
put(amb, air * uf(g, 1400), 0, .8)
hall = filt(noise(C["k08"] - C["k06"]), 250, 900) * .012; put(amb, fade(hall, .05, .05), C["k06"], 1); [put(amb, bell(f, 1.1), rel("k06", .15 + i * .28), .02, .4) for i, f in enumerate((659, 523))] # shopping mall
for n, u, f in (("k02", .2, 2900), ("k08", .4, 2500), ("k10", .3, 3000), ("k19", .3, 2700), ("k19", 1.0, 3100), ("k23", .5, 2900), ("k25a", .4, 2600), ("k25", .9, 3000)): put(amb, birds(f), rel(n, u), .028, rng.uniform(-.7, .7))
# ---- one by one ----
put(fx, squeal(.42, .85), 0, .2, .3); steps(.05, C["k01"], .3, .2, .2); gallop(0, C["k01"], .46, .2, .36); put(fx, grunt(1.0), .75, .3, .3); put(fx, grunt(.9), 1.35, .32, .3)
gallop(C["k01"], rel("k01", .6), .4667, .3, .6, .3); put(fx, whoosh(.5, 200, 3800, .9), rel("k01", .12), .3); put(fx, thud(1.1, 48), rel("k01", .6), .8); put(fx, popp(), rel("k01", .6), .3); put(fx, glide(320, 1500, .5, .3, .02), rel("k01", .62), .13, -.4); put(fx, leaves(.7), rel("k01", .62), .22); put(fx, grunt(.9, .2), rel("k01", .52), .35)
put(fx, whoosh(.25, 500, 4500, .5), rel("k02", -.08), .22); [put(comic, pluck(m), rel("k02", u), .15) for m, u in ((74, .18), (79, .42))]; put(comic, bell(1175, .8), rel("k02", .5), .08); gallop(rel("k02", .3), rel("k02", 1.4), .49, .15, .4, .2); put(fx, thud(.9, 60), rel("k02", .8), .7); put(fx, nz(filt(noise(.2), 500, 3200)) * np.exp(-T(.2) * 26), rel("k02", .8), .4); put(fx, whoosh(.5, 300, 4000, .3), rel("k02", .82), .3, -.4)
steps(rel("k03", .02), C["k04"], .3, .22, .2); gallop(C["k03"], C["k04"], .48, .15, .34, -.4); put(fx, pant(.8, 3.4), rel("k03", 0), .1); put(fx, rustle(.8), rel("k03", 0), .16)
for i in range(4): put(fx, nz(filt(noise(.12), 600, 3800) * np.hanning(int(.12 * SR))), rel("k04", .02 + i * .2), .22, .2 if i % 2 else -.2)
put(fx, popp(), rel("k04", .26), .22); put(fx, slap(1), rel("k04", .72), .2); put(fx, grunt(1.05), rel("k04", .4), .34, -.3); put(fx, grunt(.95), rel("k04", .64), .34, -.3); put(fx, click(500), rel("k04", .52), .2)
steps(C["k05"], C["k05b"] + .2, .3, .18, .1); gallop(C["k05"], C["k05b"], .36, .16, .55, -.2); put(fx, whoosh(.8, 150, 2800, .85), rel("k05", .2), .4); put(fx, grunt(1.0), rel("k05", .55), .34, -.2)
put(fx, whoosh(.55, 180, 4200, .45), rel("k05b", -.05), .5, -.3); gallop(C["k05b"], rel("k05b", .6), .36, .5, .08, -.5); put(fx, pant(.7, 2.6, 500, 2400), rel("k05b", .4), .2); put(fx, nz(filt(noise(.12), 300, 1500)) * np.exp(-T(.12) * 30), rel("k05b", .62), .16)
steps(rel("k06", .05), C["k07s"], .14, .13, .1, lambda k: click(1000 + 150 * k)); put(fx, grunt(1.1, .14), rel("k06", .5), .2, -.2); put(fx, squeak(700, .18), rel("k06", .85), .08, .3)
put(fx, whoosh(.24, 500, 4500), rel("k07s", -.1), .14); put(fx, sniff(1.0), rel("k07s", .1), .26); [put(comic, pluck(m), rel("k07s", u), .13) for m, u in ((62, .1), (65, .45), (62, .8))]
put(fx, sniff(1.1, 3.4), rel("k07", .02), .34, -.1); put(fx, squeak(1200, .08), rel("k07", .7), .07)
steps(rel("k07c", .05), C["k08"], .15, .14, -.1, lambda k: click(1000 + 150 * k)); put(fx, grunt(.85, .24), rel("k07c", .1), .3); [put(comic, pluck(m), rel("k07c", u), .15) for m, u in ((67, .25), (65, .42), (62, .6))]
for i in range(5): put(fx, nz(filt(noise(.09), 500, 3200)) * np.exp(-T(.09) * 40), rel("k08", .15 + i * .21), .2, -.2)
put(fx, grunt(1.1), rel("k08", .3), .28); put(fx, grunt(1.2, .13), rel("k08", .75), .26)
put(fx, whoosh(.25, 250, 2400), rel("k08b", .0), .18); put(fx, nz(filt(noise(.6), 700, 4200) * (.6 + .4 * np.sin(2 * np.pi * 26 * T(.6))) * np.hanning(int(.6 * SR))), rel("k08b", .3), .34, -.1); put(fx, glide(700, 260, .55, .3), rel("k08b", .32), .09); put(fx, squeal(.3, 1.0), rel("k08b", .45), .1)
put(fx, whoosh(.45, 150, 2000), rel("k09", .15), .22); put(fx, thud(.7, 60), rel("k09", .52), .55); [put(fx, grunt(p, .18), rel("k09", u), .34) for p, u in ((1.0, .6), (.9, 1.0), (1.05, 1.45), (.92, 1.9))]; put(fx, glide(500, 1000, .2, .3), rel("k09", .62), .08, .3); put(fx, leaves(.6), rel("k09", .65), .16, .3)
for i in range(4): put(fx, nz(filt(noise(.12), 600, 3800) * np.hanning(int(.12 * SR))), rel("k10a", .02 + i * .26), .2, .2 if i % 2 else -.2)
put(fx, grunt(1.0, .2), rel("k10a", .3), .28, .3); put(fx, nz(filt(noise(.4), 2200, 7000) * np.hanning(int(.4 * SR))), rel("k10", .03), .12); put(fx, popp(), rel("k10", .42), .3, .2); put(comic, bell(1175, .9), rel("k10", .44), .07, .2)
put(fx, squeak(420, .16), rel("k11", .1), .12); put(fx, rustle(.4), rel("k11", .1), .1)
# the fall: no comedy, the music stops
put(fx, nz(filt(noise(.3), 500, 3600)) * np.exp(-T(.3) * 12), rel("k12", .62), .34); put(fx, thud(1.8, 38), rel("k12", .64), .6); put(fx, pad((38, 45, 50), 3.4), rel("k12", .3), .05); put(fx, heart(), rel("k12", .95), .5); put(fx, heart(), rel("k12", 1.5), .55)
put(fx, slap(1), rel("k12b", .355), .3); put(fx, slap(2), rel("k12b", .56), .13); [put(fx, hoof(i % 3), rel("k12b", .5 + i * .2), .2, -.3) for i in range(5)]; put(fx, sniff(.7, 2.6), rel("k12b", .75), .16); put(fx, heart(), rel("k12b", .1), .5)
put(fx, whoosh(.25, 500, 4500, .5), rel("k13a", -.08), .2); [put(fx, nz(filt(noise(.2), 250, 1700) * np.hanning(int(.2 * SR))), rel("k13a", .05 + i * .455), .26, .4) for i in range(3)]; put(fx, grunt(.9, .22), rel("k13a", .6), .3, .4)
put(fx, thud(.9, 50), rel("k13b", .08), .75); put(fx, whoosh(.3, 300, 3200), rel("k13b", .66), .16); put(fx, thud(1.0, 44), rel("k13b", 1.48), .85); put(fx, whoosh(.2, 500, 4800, .5), rel("k13b", 1.38), .3)
put(fx, whoosh(.3, 400, 4200, .5), rel("k13c", -.05), .34); put(fx, nz(filt(noise(.06), 300, 2400)), rel("k13c", .12), .25); put(fx, grunt(1.0), rel("k13c", .5), .26, .4)
put(fx, whoosh(.3, 300, 3600, .5), rel("k13", -.05), .34); put(fx, nz(filt(noise(.08), 500, 3000)) * np.exp(-T(.08) * 50), rel("k13", .08), .34); put(fx, grunt(1.25, .13), rel("k13", .4), .26, .4)
for u in (.3, .75): put(fx, whoosh(.22, 400, 3600, .5), rel("k14", u - .08), .26); put(fx, click(900), rel("k14", u + .06), .18)
put(fx, click(2300), rel("k14", 1.5), .55); put(fx, nz(filt(noise(.3), 3000, 11000)) * np.exp(-T(.3) * 18), rel("k14", 1.52), .22); put(fx, glide(2600, 5200, .5, .1), rel("k14", 1.6), .03); put(fx, grunt(1.5, .1), rel("k14", 1.72), .3, .4); [put(comic, pluck(m), rel("k14", u), .16) for m, u in ((62, 1.85), (69, 2.0), (66, 2.18))]
for i in range(3): put(fx, whoosh(.26, 250, 2200), rel("k15a", .05 + i * .36), .16, .4 if i % 2 else -.4)
put(fx, glide(520, 340, .9, .3, .07), rel("k15a", .1), .07); put(fx, grunt(.95, .2), rel("k15a", .7), .32, .3)
put(fx, whoosh(.5, 120, 1800), rel("k15", -.2), .35); put(fx, thud(1.2, 44), rel("k15", 0), .45); put(fx, glide(160, 420, .6, .4), rel("k15", .1), .05); put(fx, bell(2349, 1.0), rel("k15", .7), .1); put(fx, tone((1046,), .06), rel("k15", .6), .06)
for i in range(7): b = (i / 1.9); put(fx, heart(), rel("k15", b) if b < 1.47 else C["k15b"] + b - 1.47, .55)
put(fx, whoosh(.45, 120, 2200), rel("k15b", -.2), .3)
put(fx, glide(700, 240, .34, .3), rel("k16a", .02), .1); put(fx, thud(.9, 62), rel("k16a", .36), .8); put(fx, slap(0), rel("k16a", .37), .2); put(fx, grunt(.9, .22), rel("k16a", .75), .32, .4)
put(fx, popp(), rel("k16", .1), .32); put(fx, nz(filt(noise(.25), 120, 900)) * np.exp(-T(.25) * 16), rel("k16", .11), .4); put(fx, bell(220, .5), rel("k16", .43), .2); put(fx, bell(233, .5), rel("k16", .43), .2); put(fx, thud(.7, 70), rel("k16", .43), .6); put(fx, sniff(.5), rel("k16", .72), .2, .3)
put(fx, rustle(.4), rel("k17a", .1), .16); put(fx, whoosh(.35, 250, 2600), rel("k17a", .3), .18); steps(rel("k17a", .1), C["k17"], .28, .16, .4, hoof)
for i in range(10):
    u = (.3 + i * .5) * .36
    if u < 1.6: put(fx, whoosh(.14, 500, 4200, .7), rel("k17", u - .1), .24, .25 if i % 2 else -.25); put(fx, slap(i % 3), rel("k17", u), .3, .25 if i % 2 else -.25); i % 3 == 1 and put(fx, grunt(1.3, .11), rel("k17", u + .04), .24)
put(fx, popp(), rel("k18", .02), .28); [put(comic, bell(f, .7), rel("k18", u), .16, .1) for f, u in ((2093, .12), (2093, .24), (2093, .95), (2093, 1.07))]; [put(fx, click(2600), rel("k18", .3 + i * .075), .06) for i in range(14)]
[put(fx, click(2200 if i % 2 else 1700), rel("k19w", .06 + i * .2), .3, -.2) for i in range(9)]; put(fx, grunt(.8, .3), rel("k19w", .45), .3, .3); steps(rel("k19w", .9), C["k19"], .24, .14, .3, hoof)
steps(rel("k19", .05), C["k20"], .26, .1, .3, hoof); put(fx, rustle(1.0), rel("k19", .45), .22, .2); put(fx, pant(1.0, 1.4, 400, 2000), rel("k19", .35), .16)
put(fx, whoosh(.2, 400, 3600, .5), rel("k20", -.02), .24); put(fx, glide(260, 620, .3, .4, .02), rel("k20", .05), .1); [put(fx, slap(i % 3), rel("k20", .1 + i * .21), .2) for i in range(7)]; [put(fx, squeak(520, .12), rel("k20", u), .09) for u in (.45, .9, 1.3)]
put(fx, whoosh(.3, 250, 2200), rel("k21", .45), .14); put(fx, thud(.5, 74), rel("k21", .68), .5); put(fx, rustle(.25), rel("k21", .68), .14)
for u in (.24, .62, .92): put(fx, tone((852, 1477), .13), rel("k22", u), .15)
put(fx, tone((400, 425, 450), .3), rel("k22", 1.3), .1)
[put(fx, chirp(), rel("k23", u), .1, p) for u, p in ((.1, -.4), (.28, .4), (.6, 0), (.72, .05), (1.05, .4))]; steps(rel("k23", .02), C["k23b"], .1, .07, .3, lambda k: paw()); [put(comic, pluck(m), rel("k23", u), .16) for m, u in ((74, .05), (78, .3), (81, .55), (78, .8), (74, 1.05))]
put(fx, sniff(.9, 4), rel("k23b", .05), .24); put(fx, chirp(), rel("k23b", .6), .12); put(fx, chirp(), rel("k23b", .72), .12); put(comic, bell(1568, .9), rel("k23b", .6), .06)
put(fx, whoosh(.24, 500, 4500), rel("k24", -.1), .13); put(fx, click(1500), rel("k24", .8), .55); put(fx, click(900), rel("k24", .88), .4)
put(fx, growl(1.0), rel("k24b", .1), .22, .2); put(fx, thud(1.4, 42), rel("k24b", .62), .9); put(fx, nz(pad((74, 75, 80), .7)), rel("k24b", .62), .1); put(fx, squeal(.45, .7), rel("k24b", .72), .22, .2)
put(fx, leaves(.5), rel("k25a", .05), .1); [put(fx, tone((1200,), .035), rel("k25a", u), .08) for u in (.55, .8)]; put(fx, whoosh(.35, 600, 5200, .4), rel("k25a", .85), .16, .3); [put(comic, pluck(m), rel("k25a", u), .13) for m, u in ((62, .1), (66, .4), (69, .7), (74, 1.0))]
steps(rel("k25", .1), rel("k25", 1.45), .26, .16, .3, hoof); put(fx, whoosh(.2, 500, 4500), rel("k25", -.08), .14)
put(fx, sniff(1.2, 3.6), rel("k25c", .02), .32, .2); put(comic, tone((880,), .08), rel("k25c", .62), .1); put(fx, heart(), rel("k25c", .75), .5); put(fx, heart(), rel("k25c", 1.02), .55); put(fx, whoosh(.45, 300, 4600, .3), rel("k25c", 1.24), .5, -.4); put(fx, popp(), rel("k25c", 1.28), .3); steps(rel("k25c", 1.3), rel("k25c", 1.75), .1, .24, -.6); put(fx, grunt(1.45, .12), rel("k25c", 1.5), .36, .3)
for n in ("k03", "k08", "k10a", "k17a", "k21", "k25a"): put(fx, whoosh(.22, 500, 5000, .7), C[n] - .14, .13)
# ---- music ----
def load(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout; return np.frombuffer(r, np.float32).reshape(-1, 2).T.astype(float)
M = load(sys.argv[2]); music = np.zeros((2, N))
def seg(a, b, src, g=1, fo=.12, lp=None):
    y = M[:, int(src * SR):int((src + b - a + fo) * SR)].copy(); y = np.stack([filt(c, None, lp) for c in y]) if lp else y; y = fade(y, .01, fo); i = int(a * SR); j = min(N, i + y.shape[1]); music[:, i:j] += y[:, :j - i] * g
def tune(n, notes, st, g=.2):
    for i, m in enumerate(notes):
        if m: put(comic, pluck(m), rel(n, .05 + i * st), g * (1 if i % 2 == 0 else .7), -.15 if i % 2 else .15)
seg(0, rel("k01", .6), .6, 1, .03); seg(C["k03"], C["k06"], 8.6); seg(C["k08"], C["k12"] + .6, 16.6, 1, .05); seg(C["k13a"], C["k15"], 24.6); seg(C["k15"], C["k16a"], 40.6, .7, .2, 500); seg(C["k16a"], C["k19w"], 43.65); seg(C["k20"], C["k23"], 32.6); seg(C["k24b"], C["k25a"], 48.6, 1, .3); seg(C["k25"], C["k25c"] + 1.25, 8.6, .9, .04)
tune("k06", [50, 57, 53, 57, 50, 57, 53, 57, 48, 55, 52, 55, 48, 55, 52, 55, 50, 57, 53, 57, 50], .245, .16); tune("k19w", [50, 0, 57, 0, 53, 0, 57, 0], .23, .13); tune("k23", [62, 66, 69, 66, 62, 66, 69, 66, 60, 64, 67, 64, 62, 66, 69], .245, .1)
# ---- voice ----
with wave.open(sys.argv[1]) as f: v = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(float) / 32768; vr = f.getframerate(); assert f.getnchannels() == 1
v = filt(resample_poly(v, SR, vr), 75); v = v + .22 * filt(v, 3000); vo = np.pad(fade(v, .003, .03), (0, max(0, N - len(v))))[:N]
env = np.sqrt(fftconvolve(vo ** 2, np.ones(int(.03 * SR)) / (.03 * SR), "same").clip(0)); vo *= uf(np.where(env > .12, (.12 / env.clip(1e-6)) ** .35, 1), 480); vo *= .135 / np.sqrt((vo ** 2)[env > .02].mean())
talk = uf((env > .012).astype(float), int(.28 * SR)); music *= .1 / np.sqrt((music[:, np.abs(music[0]) > 1e-4] ** 2).mean()); duck, dfx = 1 - .5 * talk, 1 - .45 * talk
m2, f2 = music * duck + comic * dfx, (fx * .62 + amb) * dfx; mix = np.stack([filt(q, 28) for q in m2 + f2 + vo]); mix = fade(mix, 0, .25)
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

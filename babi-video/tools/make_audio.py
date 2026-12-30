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
def hum(d, k=1.0): t = T(d); y = sum(np.sin(2 * np.pi * 50 * n * t + n) / n ** .55 for n in (2, 3, 4, 6, 8, 11, 14, 20)); g = (rng.random(int(d * 30) + 2) > .32).astype(float) * rng.uniform(.4, 1, int(d * 30) + 2); g = uf(np.repeat(g, SR // 30)[:len(t)], 90); c = filt(noise(d), 1800, 9000) * g; return nz(fade(np.tanh(y * .8) * .5 * (.6 + .4 * g) + c * .32 * k, .01, .05))
def spark(d=.3): t = T(d); y = filt(noise(d), 1500, 11000) * (rng.random(len(t)) > .5) * np.exp(-t * 11); return nz(y + .5 * thud(d, 90)[:len(t)] * np.exp(-t * 14))
def click(f=1900): t = T(.09); return nz(filt(noise(.09), 900, 6500) * np.exp(-t * 160) + .7 * np.sin(2 * np.pi * f * t) * np.exp(-t * 120) + .5 * np.sin(2 * np.pi * 240 * t) * np.exp(-t * 70))
def kick(): t = T(.24); return np.sin(2 * np.pi * (48 * t + 5.5 * (1 - np.exp(-t * 32)))) * np.exp(-t * 13)
def hat(d=.06): return nz(filt(noise(d), 7000)) * np.exp(-T(d) * 60)
def clap(): t = T(.16); return nz(filt(noise(.16), 900, 4500) * (np.exp(-t * 34) + .6 * np.exp(-np.abs(t - .018) * 260)))
def bass(m, d=.2): t = T(d); f = 440 * 2 ** ((m - 69) / 12); return nz(filt(buzz(np.full(len(t), f)), None, 900)) * np.exp(-t * 7) * np.minimum(1, t / .004)
def stab(ms, d=.16): t = T(d); return nz(sum(filt(buzz(np.full(len(t), 440 * 2 ** ((m - 69) / 12))), 300, 3800) for m in ms)) * np.exp(-t * 13)
def pad(ms, d): t = T(d); y = sum(np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * (1 + e) * t + m) for m in ms for e in (-.003, 0, .0034)); return fade(nz(y * (.85 + .15 * np.sin(2 * np.pi * 5 * t))), .25, .5)
def beat120(a, b, bus, g=1.0, disco=True): # own four-on-the-floor loop at 120, aligned to the picture's compressions (t * 2)
    k = np.ceil(a * 4 - 1e-6)
    while k / 4 < b - .02:
        t = k / 4; q = int(k) % 8
        if q % 2 == 0: put(bus, kick(), t, .5 * g)
        if q % 4 == 2: put(bus, clap(), t, .22 * g)
        if q % 2 == 1: put(bus, hat(), t, .13 * g)
        if disco: put(bus, bass([38, 50, 38, 50, 41, 53, 43, 55][q]), t, .26 * g); (q in (3, 6)) and put(bus, stab((62, 65, 69)), t, .14 * g)
        k += 1
def scratch(): t = T(.38); f = np.interp(t, [0, .1, .2, .38], [900, 2600, 500, 90]); return nz(fade(filt(noise(.38), 400, 5000) * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(f) / SR * .5)) + .6 * np.sin(2 * np.pi * np.cumsum(f) / SR), .004, .08))
def siren(d): t = T(d); f = 760 + 230 * np.sin(2 * np.pi * 1.35 * t - 1.2); p = 2 * np.pi * np.cumsum(f) / SR; return filt(np.sin(p) + .35 * np.sin(2 * p) + .2 * np.sin(3 * p), 350, 3600)
def tone(fs, d): t = T(d); return fade(sum(np.sin(2 * np.pi * f * t) for f in fs) / len(fs), .004, .01)
def squeak(f=1500, d=.13): return glide(f, f * 1.5, d, .3, .03)
# ---- room and outdoor air ----
out = ("k14", "k14b", "k14c", "k19", "k22a", "k22"); xr = ("k03", "k04", "k17", "k21"); air = fade(filt(noise(DUR), 200, 1100) * .02 + filt(noise(DUR), 3800, 7200) * .0035, .1, .3); g = np.full(N, .35)
for n in out: g[int(C[n] * SR):int(end(n) * SR)] = 1
for n in xr: g[int(C[n] * SR):int(end(n) * SR)] = 0
g = uf(g, 1400); put(amb, air * g, 0, .8)
for n, u, f in (("k14", .1, 2900), ("k14b", .5, 2500), ("k22a", .4, 3000), ("k22", .3, 2700), ("k22", 2.0, 3100)): put(amb, birds(f), rel(n, u), .028, rng.uniform(-.7, .7))
# ---- electricity: one hum per shot while the wire is live ----
for n, a, b, k in (("k01", 0, None, .2), ("k01b", 0, None, .2), ("k02", 0, 1.25, .1), ("k02", 1.32, None, .17), ("k02b", 0, None, .22), ("k03", 0, None, .2), ("k03b", 0, None, .2), ("k04", 0, None, .22), ("k05", 0, None, .2), ("k07", 0, 1.0, .1), ("k08", 0, 1.5, .1), ("k09b", 0, None, .07), ("k11", 0, .6, .2), ("k11", .6, None, .1), ("k13", 0, None, .2), ("k13b", 0, None, .2), ("k14", .54, None, .19), ("k14b", 0, None, .1), ("k14c", 0, None, .18), ("k23", 0, None, .05), ("k23b", 0, None, .1)):
    e = end(n) - C[n] if b is None else b; put(fx, hum(e - a), rel(n, a), k, .1)
for n, u, k in (("k01", 0, .4), ("k03b", .5, .55), ("k05", 0, .4), ("k11", .5, .4), ("k13", .45, .35), ("k13b", .1, .35), ("k14", .54, .7), ("k20", 1.2, .22), ("k14c", .5, .3)): put(fx, spark(), rel(n, u), k)
# ---- one by one ----
for i in range(3): put(fx, slap(i), rel("k01", .2 + i * .27), .22, .5 - i * .1)
put(fx, whoosh(.45, 250, 3800), rel("k01", .55), .26); put(fx, whoosh(.24, 500, 4500, .3), rel("k01b", .2), .3); put(fx, thud(.9, 46), rel("k01b", .06), .5)
put(fx, scratch(), rel("k02", 1.24), .42); put(fx, click(), rel("k02", 1.28), .3)
for i in range(2): put(fx, glide(240, 330, .3, .5, .04), rel("k02b", .1 + i * .74), .06, -.2)
put(fx, whoosh(.5, 120, 1800), rel("k03", -.2), .35); put(fx, thud(1.2, 44), rel("k03", 0), .4); put(fx, glide(160, 420, .75, .4), rel("k03", .52), .05); put(fx, thud(.5, 80), rel("k03", 1.2), .45)
put(fx, whoosh(.3, 300, 3000), rel("k03b", .12), .2); put(fx, whoosh(.9, 200, 3500, .8), rel("k04", .05), .3); put(fx, thud(.9, 48), rel("k04", .95), .5)
put(fx, thud(2.4, 34), rel("k06", 0), .85); put(fx, pad((38, 45, 50), 3.4), rel("k06", 0), .05); put(fx, nz(filt(noise(.05), 700, 3000)), rel("k06", 1.55), .03)
put(fx, whoosh(.5, 250, 2200), rel("k07", .3), .13); put(fx, click(), rel("k07", 1.0), .8); put(fx, whoosh(.5, 200, 2500), rel("k08", .4), .14); put(fx, click(900), rel("k08", 1.5), .8); put(fx, thud(.6, 70), rel("k08", 1.5), .6); put(fx, glide(300, 60, .7, .3), rel("k08", 1.52), .07)
for i in range(8): put(fx, nz(filt(noise(.15), 700, 4200) * np.hanning(int(.15 * SR))), rel("k09", .02 + i * .192), .13, .15 if i % 2 else -.15)
for i in range(4): put(fx, glide(900 + 200 * i, 1700, .05, .1), rel("k09", .2 + i * .34), .07, .4)
put(fx, popp(), rel("k09b", .22), .25); put(fx, whoosh(.26, 400, 3000), rel("k09b", 1.32), .12, .4); put(fx, whoosh(.3, 400, 3000), rel("k09b", 1.86), .12, -.4)
put(comic, pad((62, 69, 74, 78, 81), 3.6), rel("k10", 0), .13); [put(comic, bell(f, 1.6), rel("k10", .1 + i * .13), .045, -.4 + i * .16) for i, f in enumerate((1175, 1480, 1760, 2349, 2960))]; put(fx, whoosh(1.7, 200, 2400, .7), rel("k10", 0), .12)
put(fx, whoosh(.3, 300, 3800, .5), rel("k10b", -.05), .35); put(fx, thud(.7, 60), rel("k10b", .06), .5); put(comic, bell(1175, 1.4), rel("k10b", .06), .12); put(fx, bark(1.02), rel("k10b", .85), .22, .4)
put(fx, whoosh(.34, 300, 3600, .6), rel("k11", .1), .3); put(fx, nz(filt(noise(.07), 300, 2400)) * np.exp(-T(.07) * 50), rel("k11", .36), .4); put(fx, whoosh(.4, 200, 3000), rel("k11", .5), .32); put(fx, glide(900, 1300, .22, .3), rel("k11", .62), .06, -.4)
put(fx, whoosh(.34, 250, 2800, .6), rel("k12", -.02), .36); put(fx, glide(1100, 480, .3, .3), rel("k12", .24), .1, -.3); put(fx, popp(), rel("k12", .5), .25, -.3); put(fx, glide(420, 760, .2, .3), rel("k12", .95), .06, .4)
put(fx, bell(392, 1.2), rel("k13", 1.2), .09); put(fx, bell(370, 1.2), rel("k13", 1.2), .08); put(fx, nz(filt(noise(.35), 300, 2800)) * np.exp(-T(.35) * 12), rel("k13b", 0), .22)
put(fx, whoosh(.55, 200, 4200, .85), rel("k14", .05), .5, .2); put(fx, thud(1.4, 40), rel("k14", .54), .9)
put(fx, whoosh(.32, 300, 3600, .6), rel("k14b", .72), .36, -.4); put(fx, nz(filt(noise(.1), 250, 1500)) * np.exp(-T(.1) * 30), rel("k14b", 1.2), .22, -.7)
for i in range(3): put(fx, slap(i), rel("k14c", .15 + i * .475), .13, -.2)
for i in range(4): put(fx, nz(filt(noise(.08), 200, 1500) * np.hanning(int(.08 * SR))), rel("k15", .05 + i * .125), .14)
for u in (.9, 1.75, 2.55): put(fx, heart(), rel("k15", u), .4 * (1.15 - u / 5))
put(fx, thud(1.0, 44), rel("k15b", .1), .7); put(fx, whoosh(.3, 400, 3800), rel("k15b", .02), .25)
for u in (.5, .75, 1.0): put(fx, tone((852, 1477), .13), rel("k16a", u), .13)
put(fx, tone((400, 425, 450), .3), rel("k16a", 1.34), .1)
beats = [k / 2 for k in range(140)]
for b in beats: # compressions: hits just after the push starts
    if C["k16"] <= b < C["k18b"] - .1 or C["k19a"] <= b < C["k19"] - .1: x = C["k17"] <= b < C["k16b"]; put(fx, thud(.35, 62), b + .12, .34 if not x else .2); x and put(fx, heart(), b + .1, .75)
put(fx, whoosh(.5, 120, 1800), rel("k17", -.2), .3); put(fx, glide(320, 520, .3, .4), rel("k16b", .1), .07)
put(fx, squeak(900, .2), rel("k18", .1), .13, -.4); put(fx, whoosh(.4, 300, 3000), rel("k18", .02), .2, -.4); [put(comic, pluck(m), rel("k18", u), .16) for m, u in ((74, .55), (77, .8), (81, 1.05))]
put(fx, whoosh(.3, 400, 3000), rel("k18b", -.08), .2); put(fx, nz(filt(noise(.12), 300, 1600)) * np.exp(-T(.12) * 30), rel("k18b", .02), .25); put(fx, nz(filt(noise(.4), 2200, 7000) * np.hanning(int(.4 * SR))), rel("k18b", .72), .13); put(fx, squeak(1100, .16), rel("k18b", 1.12), .13, .3); put(fx, popp(), rel("k18b", 1.2), .25, .3)
put(fx, pant(1.0, 2.0, 500, 2200), rel("k19a", .02), .2); sr = siren(C["k19"] + 1.6 - C["k19a"] + .4); t = np.linspace(0, 1, len(sr)); put(fx, fade(sr * np.interp(t, [0, .42, .62, 1], [.12, .7, 1, .5]), .1, .35), C["k19a"], .058, .1)
put(fx, whoosh(1.1, 90, 1500, .8), rel("k19", 0), .2); put(fx, nz(filt(noise(.5), 900, 4200) * np.hanning(int(.5 * SR))), rel("k19", .62), .12)
put(fx, glide(260, 760, .3, .3), rel("k20", .08), .1); put(fx, popp(), rel("k20", .3), .45); put(fx, thud(.6, 60), rel("k20", .5), .45); [put(fx, squeak(500, .12), rel("k20", u), .09) for u in (.95, 1.6)]
wl = nz(filt(noise(1.4), 250, 1500)) * (.7 + .3 * np.sin(2 * np.pi * 11 * T(1.4))); put(fx, fade(wl, .08, .1), C["k22a"], .16); [put(fx, squeak(1900, .09), rel("k22a", .1 + i * .42), .05, .2) for i in range(3)]; put(fx, thud(.5, 80), rel("k22a", 1.25), .3)
for u in (.05, .42, .62, .74, 1.0, 1.12, 1.22, 1.45, 1.55): put(fx, heart(), rel("k21", u - .08), .5); put(fx, tone((1046,), .07), rel("k21", u), .055)
put(fx, whoosh(.5, 120, 1800), rel("k21", -.2), .3); put(fx, whoosh(.35, 300, 2600), rel("k22", 1.78), .18); put(comic, tone((880,), .09), rel("k22", 2.2), .1); put(comic, tone((587,), .16), rel("k22", 2.33), .1); put(fx, popp(), rel("k22", .45), .2)
for i in range(4): put(fx, slap(i), rel("k23", .05 + i * .22), .13, -.2)
for i in range(7): put(fx, glide(900 + 170 * (i % 3), 1750, .05, .1), rel("k23", .3 + i * .27), .08, .2)
put(fx, whoosh(1.0, 200, 4200, .95), rel("k23b", 0), .4); rise = glide(140, 620, 1.0, .5); put(fx, fade(rise, .3, .02), rel("k23b", 0), .05); put(fx, thud(1.3, 42), rel("k23c", .02), .9); put(fx, whoosh(.4, 400, 5000, .25), rel("k23c", -.05), .4); put(fx, bark(1.08), rel("k23c", .3), .24, .05); put(fx, bark(1.0), rel("k23c", .72), .3, .05)
for n in ("k02b", "k07", "k09", "k15", "k16", "k22"): put(fx, whoosh(.22, 500, 5000, .7), C[n] - .14, .13)
# ---- music ----
def load(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout; return np.frombuffer(r, np.float32).reshape(-1, 2).T.astype(float)
M = load(sys.argv[2]); music = np.zeros((2, N))
def seg(a, b, src, g=1, fo=.12, lp=None):
    y = M[:, int(src * SR):int((src + b - a + fo) * SR)].copy(); y = np.stack([filt(c, None, lp) for c in y]) if lp else y; y = fade(y, .01, fo); i = int(a * SR); j = min(N, i + y.shape[1]); music[:, i:j] += y[:, :j - i] * g
seg(0, C["k02"], .6, 1, .03); seg(C["k02b"], C["k05"], 8.6); seg(C["k07"], C["k10"], 16.6); seg(C["k11"], C["k14"], 24.6); seg(C["k14"], C["k15"], 32.6); seg(C["k15"], C["k15b"], 40.6, .7, .2, 500); seg(C["k15b"], C["k18"], 43.65); seg(C["k19a"], C["k20"], 32.6); seg(C["k22a"], C["k22"], 8.6); seg(C["k23"], DUR - .5, 48.6, 1, .5)
beat120(C["k02"], C["k02"] + 1.24, comic, 1.0); put(fx, click(), rel("k05", .62), .3); beat120(C["k05"] + .6, C["k06"] - .03, comic, .9); beat120(C["k18"], C["k19a"], comic, .55, False)
def tune(n, notes, st, g=.2):
    for i, m in enumerate(notes):
        if m: put(comic, pluck(m), rel(n, .05 + i * st), g * (1 if i % 2 == 0 else .7), -.15 if i % 2 else .15)
tune("k18", [50, 57, 62, 57, 53, 57, 62, 57, 48, 55, 60, 55, 50, 57, 62, 57], .25, .15); tune("k20", [50, 57, 53, 57, 50, 57, 45], .245); tune("k22", [50, 0, 57, 0, 53, 0, 57, 0, 49, 0, 0, 0, 45], .245, .17)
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

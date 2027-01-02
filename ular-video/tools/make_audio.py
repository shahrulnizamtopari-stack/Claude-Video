#!/usr/bin/env python3
"""make_audio.py voice.wav music.mp3 -> renders/mix.wav (48 kHz stereo, -14 LUFS). Effects are synthesised here; the music is cut so its hits land on picture cuts."""
import os, re, subprocess, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
from scipy.ndimage import maximum_filter1d as mx, uniform_filter1d as uf
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(f"{R}/renders", exist_ok=True)
js = open(f"{R}/assets/timing.js").read(); DUR = float(re.search(r"DUR = ([\d.]+)", js)[1]); C = {a: float(b) for a, b in re.findall(r'\["(\w+)", ([\d.]+)\]', js)}
SR = 48000; N = int(SR * DUR); rng = np.random.default_rng(9)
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
def knock(f=170): t = T(.16); return nz(np.sin(2 * np.pi * f * t) * np.exp(-t * 34) + .5 * filt(noise(.16), 500, 2600) * np.exp(-t * 70))
def gasp(d=.75, p=1.0): t = T(d); y = form(noise(d) + .25 * buzz(p * (240 + 160 * t / d)), ((500 * p, 1100 * p, 1), (1500 * p, 2600 * p, .8), (3000, 5200, .4))); return nz(y * np.clip(t / (d * .75), 0, 1) ** 1.4 * np.clip((d - t) / (d * .15), 0, 1))
def crunch(): t = T(.16); return nz(filt(noise(.16), 1400, 7800) * (np.abs(filt(noise(.16), None, 90)) ** .8) * np.exp(-t * 14))
def tick(k=0): return click(2200 if k % 2 else 1700)
def reverb(y, d=1.0, wet=.45): r = noise(d) * np.exp(-T(d) * 5.5); q = fftconvolve(np.pad(y, (0, int(d * SR))), filt(r, 300, 6000)); q = q[:len(y) + int(d * SR)]; return nz(np.pad(y, (0, int(d * SR))) + wet * nz(q))
# ---- this film ----
E = end
def wings(d, f0=165, n=5, flut=1.0, near=.5): # one or many hornets: low saw with wing flutter, a little drift
    t = T(d); y = np.zeros(len(t))
    for i in range(n):
        f = f0 * (1 + rng.uniform(-.16, .16)) * (1 + .035 * np.sin(2 * np.pi * rng.uniform(.6, 2.2) * t + rng.uniform(0, 6)) + .012 * np.sin(2 * np.pi * rng.uniform(5, 11) * t)); y += buzz(f) * (.75 + .25 * np.sin(2 * np.pi * rng.uniform(1, 4) * flut * t + i)) * rng.uniform(.5, 1)
    y = form(y, ((120, 520, 1), (600, 1500, .55 * near + .2), (2200, 4200, .22 * near))); return nz(y)
def swarm(a, b, g, f0=170, n=14, near=.6, pan=0, a0=.06, r0=.08, rise=0): y = wings(b - a, f0, n, 1, near); t = np.linspace(0, 1, len(y)); put(fx, fade(y * (1 - rise + rise * t ** 1.3), a0, r0), a, g, pan)
def flyby(t, d=.6, g=.3, f0=190, p0=-.7, p1=.7): # one insect past the ear, with the pitch drop
    q = T(d); x = np.linspace(-1, 1, len(q)); f = f0 * (1 - .16 * np.tanh(x * 3.5)); y = form(buzz(f) + .6 * buzz(f * 1.01), ((140, 600, 1), (700, 1900, .7), (2400, 4600, .3))); y = nz(y) * np.exp(-(x / .42) ** 2)
    i = int(t * SR); pn = np.linspace(p0, p1, len(y)); an = (pn + 1) * np.pi / 4; i0 = max(0, i); k = min(N, i + len(y)) - i0
    if k > 0: fx[0, i0:i0 + k] += (y * np.cos(an) * 1.414 * g)[i0 - i:i0 - i + k]; fx[1, i0:i0 + k] += (y * np.sin(an) * 1.414 * g)[i0 - i:i0 - i + k]
def firebell(d): # clapper on a steel gong, 17 hits a second
    y = np.zeros(int((d + .6) * SR)); b = sum(a * np.sin(2 * np.pi * f * T(.5)) * np.exp(-T(.5) * q) for f, a, q in ((1240, 1, 9), (2180, .8, 11), (3390, .6, 14), (4870, .4, 20), (620, .5, 8)))
    for i in range(int(d * 17)): k = int(i / 17 * SR); y[k:k + len(b)] += b * (.85 + .15 * (i % 2))
    return nz(y)
def sew(d, r=6.2, off=.4): # needle thumps and a small motor
    y = np.zeros(int(d * SR)); k = nz(.8 * click(620) + .5 * np.pad(knock(210), (0, 0))[:len(click(620))]); n = int(d * r * 2)
    for i in range(n):
        j = int((i + off) / (r * 2) * SR)
        if j + len(k) < len(y): y[j:j + len(k)] += k * (1 if i % 2 == 0 else .55)
    return nz(nz(y) + .16 * form(buzz(np.full(len(y), 118.) * (1 + .1 * np.sin(2 * np.pi * r * T(d)[:len(y)]))), ((150, 900, 1),)))
def voice_la(notes, st): # singing, out of tune
    y = []
    for m, k in zip(notes, st): t = T(k); f = 440 * 2 ** ((m - 69) / 12) * (1 + .035 * np.sin(2 * np.pi * 5.6 * t) * np.clip(t / .12, 0, 1) - .05 * np.exp(-t * 14)); v = buzz(f) + .1 * noise(k); y.append(fade(form(v, ((560, 940, 1), (1050, 1500, .8), (2500, 3300, .35))), .03, .05))
    return nz(np.concatenate(y))
def cloth(d=.3): return nz(filt(noise(d), 900, 6000) * (np.abs(filt(noise(d), None, 18)) ** 1.1) * np.hanning(int(d * SR)))
# ---- air: kampung, river, night; closed-in rooms ----
quiet = ("k04a", "k04b", "k06", "k07a", "k07b", "k13", "k14", "k20"); room = ("k10b", "k10"); under_ = ("k11",); night = ("k18",)
air = fade(filt(noise(DUR), 200, 1100) * .016 + filt(noise(DUR), 3800, 7200) * .003, .05, .2); g = np.full(N, 1.0)
for Ls, q in ((quiet, .0), (room, .35), (under_, .15), (night, .5)):
    for n in Ls: g[int(C[n] * SR):int(E(n) * SR)] = q
put(amb, air * uf(g, 1400), 0, .9)
for n, u, f in (("k03", .15, 2900), ("k03b", .6, 2600), ("k08", .2, 3000), ("k08c", .4, 2700), ("k12a", .3, 3100), ("k12a", 1.3, 2800), ("k12", .3, 2600), ("k15a", .3, 2900), ("k15b", .5, 2700), ("k16a", .3, 2600), ("k16", .2, 3000), ("k19", .3, 2800)): put(amb, birds(f), rel(n, u), .026, rng.uniform(-.7, .7))
t_ = T(E("k18") - C["k18"]); put(amb, fade(np.sin(2 * np.pi * 4300 * t_) * (np.sin(2 * np.pi * 21 * t_) > 0) * (np.sin(2 * np.pi * 1.6 * t_) > -.2), .05, .1), C["k18"], .012, .4) # crickets
t_ = T(E("k17") - C["k17"]); put(amb, fade(filt(noise(len(t_) / SR + .01)[:len(t_)], 250, 1200), .2, .2), C["k17"], .018)
def steps(n, T0, off, g=.3, to=99):
    u = off
    while u < min(to, E(n) - C[n]): put(fx, slap(int(u * 10) % 3), rel(n, u), g, rng.uniform(-.25, .25)); u += T0
# ---- one by one ----
put(fx, leaves(.7), 0, .22, -.3); put(fx, knock(140), 0, .45, -.2); swarm(0, 1.1, .5, 168, 22, .7, -.1, .01, .05, .35); flyby(.25, .55, .34); flyby(.55, .5, .26, 205, .6, -.5); put(fx, whoosh(.5, 250, 3600, .8), .55, .3)
put(fx, thud(.9, 48), rel("k01", .05), .55); swarm(C["k01"], C["k03"], .36, 170, 20, .5, -.2); steps("k01", .27, .06, .34); flyby(rel("k01", .2), .5, .3, 200, .7, -.6); put(fx, pant(.7, 3.6), C["k01"], .07)
steps("k02", .29, .05, .28); [put(fx, paw(), rel("k02", u), .12, .4) for u in np.arange(.05, 1.5, .13)]; put(fx, bark(1.1, .15), rel("k02", .62), .17, .45); put(comic, bell(1318, .8), rel("k02", .15), .07)
put(fx, whoosh(.25, 300, 3000), rel("k03", -.1), .2); [put(comic, pluck(m), rel("k03", u), .14) for m, u in ((62, .05), (57, .30))]; flyby(rel("k03", .25), .75, .22, 210, -.7, .1); put(comic, popp(), rel("k03", .72), .26); put(fx, birds(3300), rel("k03", .5), .05, -.5)
for u in (.12, .36, .62, .88): put(fx, crunch(), rel("k03b", u), .2, .2)
swarm(C["k03b"], C["k03c"], .24, 175, 10, .4, -.5); put(comic, glide(280, 520, .7, .3), rel("k03b", .15), .055); put(fx, knock(300), rel("k03b", .74), .2, -.2)
for u in (.15, .5): put(fx, crunch(), rel("k03c", u), .18, -.3)
put(comic, glide(520, 210, .4, .4, .03), rel("k03c", 1.02), .1); put(fx, knock(150), rel("k03c", 1.34), .4, .4); swarm(rel("k03c", 1.3), C["k04"], .46, 172, 18, .8, .3, .1, .05, .6)
swarm(C["k04"], C["k04a"], .42, 172, 20, .8); [put(fx, whoosh(.16, 400, 3200), rel("k04", u), .24, p) for u, p in ((.06, -.4), (.24, .4), (.42, -.4), (.61, .4), (.80, -.4))]; flyby(rel("k04", .35), .5, .3)
y = wings(.42, 235, 2, 1, 1); put(fx, fade(y, .02, .05), C["k04a"], .2); put(fx, nz(filt(noise(.14), 300, 2600)) * np.exp(-T(.14) * 30), rel("k04a", .3), .5); put(comic, squeak(900, .12), rel("k04a", .3), .1); put(fx, squeak(420, .3), rel("k04a", .55), .07); put(comic, popp(), rel("k04a", .92), .42); put(comic, glide(420, 130, .6, .3, .03), rel("k04a", 1.05), .1)
put(fx, wings(.75, 160, 3, 1, 1), C["k04b"], .2)
for u in (.16, .47, .69): put(fx, nz(filt(noise(.12), 250, 3000)) * np.exp(-T(.12) * 34), rel("k04b", u), .55); put(fx, thud(.3, 90), rel("k04b", u), .2)
put(fx, sew(1.3, 4.6, .5), C["k05"], .5); put(comic, bell(1760, .6), rel("k05", 1.1), .05)
put(fx, wings(2.02, 158, 2, 1, .8), C["k06"], .12); put(fx, bubl(1.8, 16, 240, 620), rel("k06", .1), .1); put(fx, pad((45, 52, 58), 2.0), C["k06"], .045); put(fx, whoosh(1.3, 120, 1200, .6), rel("k06", .5), .14)
put(comic, glide(150, 110, .5, .5, .05), rel("k07a", .05), .09); [put(comic, pluck(m, .4), rel("k07a", u), .1) for m, u in ((74, .08), (78, .32))]
put(fx, firebell(1.72), C["k07b"], .21); [put(fx, popp(), rel("k07b", .08 + i * .03), .1, -.5 + i * .16) for i in range(7)]; [put(fx, paw(), rel("k07b", u), .14, rng.uniform(-.6, .6)) for u in np.arange(.3, 1.0, .05)]; swarm(rel("k07b", .85), C["k07c"], .55, 165, 24, .8, 0, .1, .02, .8)
swarm(C["k07c"], C["k08"], .66, 165, 30, .9, 0, .01, .06); flyby(rel("k07c", .1), .6, .36, 180, -.3, .9); flyby(rel("k07c", .4), .5, .34, 200, .3, -.9); put(fx, thud(.8, 44), C["k07c"], .4)
swarm(C["k08"], rel("k08", 1.42), .34, 180, 12, .6, 0, .1, .01, .6); b = rel("k08", 1.42); put(fx, nz(filt(noise(.3), 300, 9000)) * np.exp(-T(.3) * 42), b, 1.0); put(fx, thud(.4, 110), b, .45); swarm(b, C["k08b"], .2, 190, 8, .4); [put(comic, pluck(m), rel("k08", u), .1) for m, u in ((62, .1), (65, .35), (69, .6))]
swarm(C["k08b"], C["k08c"], .26, 178, 9, .7); [put(comic, popp(), rel("k08b", .40 + i * .2), .2, -.2 + .2 * i) for i in range(3)]; put(comic, glide(300, 420, .4, .3, .03), rel("k08b", .7), .07); flyby(rel("k08b", .05), .6, .22)
put(fx, slap(1), rel("k08c", .34), .4); put(comic, pluck(53, .9), rel("k08c", .02), .2); put(comic, pluck(47, 1.0), rel("k08c", .36), .22); swarm(C["k08c"], C["k09a"], .22, 175, 10, .5)
steps("k09a", .30, .05, .24); put(fx, cloth(.3), rel("k09a", .12), .22); put(fx, cloth(.34), rel("k09a", .68), .5); put(fx, whoosh(.3, 300, 3600), rel("k09a", .7), .3); put(comic, popp(), rel("k09a", 1.0), .34); swarm(C["k09a"], C["k09"], .22, 172, 12, .4, -.3)
steps("k09", .28, .05, .32); swarm(C["k09"], C["k09p"], .40, 172, 18, .7)
put(fx, filt(wings(E("k09p") - C["k09p"], 170, 14, 1, .2), None, 900), C["k09p"], .18); [put(fx, filt(slap(0), None, 1800), rel("k09p", u), .34) for u in np.arange(.1, 1.8, .27)]; put(fx, filt(pant(1.85, 3.2), None, 3800), C["k09p"], .08); put(fx, cloth(.25), rel("k09p", .26), .3); put(comic, glide(700, 1250, .25, .3), rel("k09p", .55), .08); put(fx, whoosh(.5, 250, 3400, .5), rel("k09p", 1.02), .5, -.4)
steps("k10a", .26, .04, .32); swarm(C["k10a"], C["k10b"], .46, 168, 24, .5, -.3); put(fx, whoosh(.7, 300, 2800), C["k10a"], .2)
[put(fx, slap(0), rel("k10b", u), .34) for u in (.04, .24, .5)]; swarm(C["k10b"], rel("k10b", .4), .42, 170, 18, .5, 0, .01, .02); b = rel("k10b", .40); put(fx, thud(.9, 62), b, 1.0); put(fx, knock(160), b, .8); put(fx, click(900), b + .05, .5); [put(fx, knock(420 + 60 * i), b + .1 + i * .05, .14, rng.uniform(-.5, .5)) for i in range(3)]
mo = T(.66); put(fx, fade(form(buzz(np.linspace(118, 150, len(mo))) * .6 + .25 * noise(.66)[:len(mo)], ((180, 2200, 1),)), .03, .05), rel("k10", .16), .16); put(fx, knock(260), rel("k10", .80), .4); y = wings(E("k10") - C["k10"], 170, 20, 1, .8); q = int(.8 * SR); y = np.concatenate([fade(y[:q], .01, .06), filt(y[q:], None, 620) * .8]); put(fx, fade(y, .01, .08), C["k10"], .36)
for i in range(12): u = .86 + i * .085 + .025; put(fx, knock(rng.uniform(300, 520)), rel("k10", u), rng.uniform(.28, .5), rng.uniform(-.6, .6)); put(fx, click(1500), rel("k10", u), .12)
put(comic, popp(), rel("k10", 1.02), .2)
swarm(C["k11a"], C["k11"], .28, 170, 14, .5, -.4); put(comic, glide(260, 760, .45, .3), rel("k11a", .05), .09); b = rel("k11a", .60); put(fx, splash(1.5, 1.3), b, .95); put(fx, thud(1.1, 44), b, .6); put(fx, bubl(.6, 20, 220, 700), b + .1, .2)
d = E("k11") - C["k11"]; put(fx, fade(nz(filt(noise(d), 40, 260)) * .9 + .35 * nz(filt(noise(d), 200, 520)), .02, .05), C["k11"], .16); put(fx, filt(bubl(d, 22, 220, 640), None, 1500), C["k11"], .22); y = wings(d, 160, 12, 1, .6); put(fx, fade(filt(y, None, 700), .05, .08), C["k11"], .24); [put(fx, tick(i), rel("k11", .08 + i * .16), .24) for i in range(10)]; [put(comic, pluck(m, .5), rel("k11", u), .13) for m, u in ((50, .1), (57, .4), (50, .7), (56, 1.0), (49, 1.35))]; put(fx, splash(.4, .4), rel("k11", 1.28), .2)
for i in range(5): put(fx, nz(filt(noise(.32), 700, 5200) * np.hanning(int(.32 * SR)) ** 1.3), rel("k12a", .04 + i * .385), .16, .2 if i % 2 else -.2)
put(fx, filt(bubl(1.9, 60, 900, 2600), 800), rel("k12a", 0), .09); [put(fx, drop(rng.uniform(1000, 1900)), rel("k12a", u), .08, rng.uniform(-.4, .4)) for u in np.arange(.15, 1.9, .24)]; put(comic, bell(1568, .9), rel("k12a", .1), .07)
put(fx, crunch(), rel("k12", .18), .42); put(fx, nz(click(2600)), rel("k12", .2), .2); put(comic, bell(1976, 1.0), rel("k12", .26), .08); put(fx, gasp(.5, .8)[::-1] * .8, rel("k12", .32), .1)
# no comedy from here
d = E("k13b") - C["k13"]; put(fx, pad((38, 45, 50), d + .2), C["k13"], .06); [put(fx, heart(), rel("k13", u), .5) for u in (.1, .7, 1.25)]
for i, (p, gg) in enumerate(((1.25, .22), (1.45, .2), (1.7, .16))): put(fx, nz(gasp(.42, p)), rel("k13", .08 + i * .54), gg)
for u in (.30, .62, .94): put(fx, tone((852, 1477), .13), rel("k13b", u), .16)
put(fx, tone((400, 425, 450), .5), rel("k13b", 1.46), .07); [put(fx, gasp(.3, 1.5), rel("k13b", u), .07, .4) for u in (.2, .75, 1.35)]
put(fx, pad((38, 46, 50), E("k14") - C["k14a"] + .1), C["k14a"], .05); [put(fx, knock(230), rel("k14a", i * .055 + .05), .17, rng.uniform(-.3, .3)) for i in range(13)]
for i in range(3): put(fx, glide(620 if i % 2 else 860, 860 if i % 2 else 620, .75, .25) * .5, rel("k14b", i * .75), .07, .5)
put(fx, nz(filt(noise(2.3), 120, 900)) * (.7 + .3 * np.sin(2 * np.pi * 7 * T(2.3))), rel("k14b", 0), .09); [put(fx, slap(0), rel("k14b", u), .14, -.5) for u in np.arange(.2, 2.3, .5)]
[put(fx, heart(), rel("k14", u), .5) for u in (.1, .75, 1.35, 1.9)]; put(fx, whoosh(1.2, 90, 700, .7), rel("k14", .3), .2)
# lighter again
steps("k15a", .42, .08, .22, .6); put(comic, glide(300, 210, .35, .3, .03), rel("k15a", .58), .09); swarm(C["k15a"], C["k15"], .07, 185, 4, .3, .4); put(fx, rustle(.3), rel("k15a", .5), .1)
la = voice_la((66, 71, 69.6, 74.5, 67), (.28, .34, .3, .46, .3)); put(comic, reverb(la, .6, .35), rel("k15", .02), .16); k = T(.16); kick = nz(np.sin(2 * np.pi * (60 * k + 2.2 * (1 - np.exp(-k * 30)))) * np.exp(-k * 18))
for i in range(3): put(comic, kick, rel("k15", i * .37 * 1.5), .22); put(comic, nz(filt(noise(.1), 1500, 8000)) * np.exp(-T(.1) * 50), rel("k15", .28 + i * .37 * 1.5), .07)
put(fx, glide(1900, 2300, .35, .1, .02), rel("k15", 1.3), .05); put(fx, rustle(.25), rel("k15", .9), .16, .4)
put(comic, reverb(filt(voice_la((65, 70.5, 66.6), (.4, .4, .45)), 300, 2200), .5, .3), rel("k15b", 0), .03, -.3); [put(fx, tone((2200,), .04), rel("k15b", u), .035, .3) for u in np.arange(.1, 1.2, .1667)]; put(comic, bell(1568, .9), rel("k15b", .72), .035)
put(comic, glide(240, 520, .9, .3), rel("k16a", .05), .07); put(fx, wings(.25, 200, 1, 1, 1), rel("k16a", .68), .14, -.3); put(comic, pluck(47, .8), rel("k16a", .8), .24); put(fx, whoosh(.25, 300, 3600), rel("k16a", .98), .32, .3); flyby(rel("k16a", .9), .8, .26, 200, -.5, .6)
[put(comic, bell(f, 1.5), rel("k16", .05), .075) for f in (784, 988, 1175)]; put(fx, pad((67, 71, 74, 79), 1.15), rel("k16", 0), .05); put(fx, whoosh(.25, 300, 3800), rel("k16", 1.1), .36); put(comic, pluck(45, .7), rel("k16", 1.4), .22); put(comic, squeak(900, .09), rel("k16", 1.62), .07)
# five children: music stops, only the chain and the air
for i, u in enumerate((.35, 1.95)): put(fx, squeak(640 if i % 2 else 560, .55) * .6, rel("k17", u), .05, .2); put(fx, nz(filt(noise(.5), 900, 2400) * np.hanning(int(.5 * SR))), rel("k17", u), .02, .2)
put(fx, pad((38, 45, 50), 3.0), rel("k17", 0), .055); put(fx, fade(wings(2.9, 180, 2, 1, .2), .6, .4), C["k17"], .045, -.3)
for i, u in enumerate((.12, .54, .92)): put(fx, knock(95), rel("k18", u), .34, -.1); put(fx, crunch(), rel("k18", u), .14, -.1)
put(fx, cloth(.5), rel("k18", .1), .08); put(fx, click(1400), rel("k18", .98), .34, -.2); put(fx, nz(filt(noise(.22), 900, 3200)) * (np.sin(2 * np.pi * 30 * T(.22)) > -.5), rel("k18", 1.2), .08, -.3); put(fx, tone((1250,), .07), rel("k18", 1.44), .09, -.3)
put(fx, knock(330), rel("k19", .06), .34, -.2); [put(comic, pluck(m), rel("k19", u), .15) for m, u in ((62, .05), (66, .25), (69, .45), (74, .65))]; put(fx, whoosh(.5, 250, 2400), rel("k19", .35), .2)
for u in (.30, .56, .82): put(fx, knock(190), rel("k19b", u), .75, .2); put(fx, nz(filt(noise(.16), 500, 4200)) * np.exp(-T(.16) * 26), rel("k19b", u), .4, .2)
put(comic, pluck(45, .8), rel("k19b", .74), .2); swarm(rel("k19b", .9), C["k20"], 1.0, 160, 34, 1, 0, .12, .01, .9); put(fx, thud(.6, 50), rel("k19b", 1.14), .4)
b = C["k20"]; d = DUR - b; put(fx, fade(filt(wings(d, 160, 26, 1, .5), None, 1100), .01, .25), b, .30); [put(comic, popp(), b + u, .2) for u in (.33,)]; [put(comic, squeak(1300, .05), b + u, .07) for u in (.62, .95)]; put(comic, pluck(41, 1.0), b + .36, .2); flyby(b + .7, .7, .4, 185, -.9, .9)
for n in ("k05", "k08", "k10a", "k12a", "k15a", "k16a", "k19"): put(fx, whoosh(.22, 500, 5000, .7), C[n] - .14, .12)
# ---- music ----
def load(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout; return np.frombuffer(r, np.float32).reshape(-1, 2).T.astype(float)
M = load(sys.argv[2]); music = np.zeros((2, N))
def seg(a, b, src, g=1, fo=.12, lp=None):
    y = M[:, int(src * SR):int((src + b - a + fo) * SR)].copy(); y = np.stack([filt(c, None, lp) for c in y]) if lp else y; y = fade(y, .01, fo); i = int(a * SR); j = min(N, i + y.shape[1]); music[:, i:j] += y[:, :j - i] * g
def tune(n, notes, st, g=.2):
    for i, m in enumerate(notes):
        if m: put(comic, pluck(m), rel(n, .05 + i * st), g * (1 if i % 2 == 0 else .7), -.15 if i % 2 else .15)
seg(0, C["k01"], .6, 1, .03); seg(C["k01"], C["k03"], 8.6); seg(C["k03"], C["k04a"], 16.6, .9, .05); seg(C["k05"], C["k07a"], 24.6, .8, .1); seg(C["k07c"], C["k08"], 48.6, 1, .1); seg(C["k08"], C["k09a"], 40.6, .8, .1); seg(C["k09a"], C["k09p"], 8.6 + 6); seg(C["k09p"], C["k10a"], 32.6, .8, .05, 700); seg(C["k10a"], C["k10b"] + .4, 48.6 + 2, 1, .03); seg(C["k11a"], C["k12a"], 16.6 + 4, .9, .2); seg(C["k15a"], C["k15"], 40.6, .7, .05); seg(C["k16a"], C["k16"], 24.6, .8, .1); seg(C["k18"], C["k19"], 32.6, .8, .2); seg(C["k19"], C["k20"], 48.6, 1, .02)
tune("k03", [50, 57, 53, 57, 50, 57], .19, .13); tune("k08b", [50, 0, 57, 0, 53, 0, 57, 0], .19, .12); tune("k12a", [62, 66, 69, 66, 62, 66, 69, 74, 69, 66, 64, 67], .17, .09); tune("k15b", [62, 66, 69, 66, 62, 66], .2, .04); tune("k19", [62, 66, 69, 66, 62, 66], .2, .08)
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

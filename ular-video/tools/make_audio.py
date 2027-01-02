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
# ---- this film ----
def hiss(d=.9, a=.12, r=.3): t = T(d); return nz(fade((filt(noise(d), 2600, 9500) + .5 * filt(noise(d), 1200, 3000)) * (.75 + .25 * nz(filt(noise(d), None, 14))), a, r))
def snap(): t = T(.14); return nz(filt(noise(.14), 700, 7000) * np.exp(-t * 60) + .8 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 38))
def slide(d): return nz(filt(noise(d), 1400, 5200) * (.55 + .45 * np.sin(2 * np.pi * 3.2 * T(d))) * np.hanning(int(d * SR)) ** .4)
def suck(d=.22): t = T(d); return nz(filt(noise(d), 500, 3200) * (t / d) ** 2 + .5 * np.sin(2 * np.pi * np.cumsum(180 + 420 * t / d) / SR) * (t / d) ** 2)
quiet = ("k14", "k15", "k16", "k32"); room = ("k07", "k08", "k17", "k18", "k19", "k20", "k21", "k22", "k23", "k24", "k25", "k26", "k28", "k33", "k36"); night = ("k30", "k31")
air = fade(filt(noise(DUR), 200, 1100) * .016 + filt(noise(DUR), 3800, 7200) * .003, .05, .2); g = np.full(N, 1.0)
for Ls, q in ((quiet, .15), (room, .35), (night, .4)):
    for n in Ls: g[int(C[n] * SR):int(E(n) * SR)] = q
put(amb, air * uf(g, 1400), 0, .9)
for n, u, f in (("k02", .2, 2900), ("k04", .3, 2600), ("k09", .4, 3000), ("k27", .2, 2800), ("k34", .3, 3100), ("k35", .4, 2700), ("k40", .3, 3000), ("k41", .2, 2600)): put(amb, birds(f), rel(n, u), .026, rng.uniform(-.7, .7))
t_ = T(E("k31") - C["k30"]); put(amb, fade(np.sin(2 * np.pi * 4300 * t_) * (np.sin(2 * np.pi * 21 * t_) > 0) * (np.sin(2 * np.pi * 1.6 * t_) > -.2), .1, .2), C["k30"], .014, .4) # crickets
def steps(n, T0, off, g=.3, to=99):
    u = off
    while u < min(to, E(n) - C[n]): put(fx, slap(int(u * 10) % 3), rel(n, u), g, rng.uniform(-.25, .25)); u += T0
# 1 berhenti, undur
put(fx, hiss(1.15, .03, .3), 0, .42); put(fx, whoosh(.45, 180, 3000, .7), 0, .5); put(fx, thud(1.0, 46), .28, .6)
put(fx, gasp(.4, 1.3), rel("k01", .03), .2, .3); put(fx, slap(1), rel("k01", .27), .4, .2); put(comic, pluck(50, .9), rel("k01", .12), .25); put(fx, hiss(.7), rel("k01", .2), .10, -.3)
steps("k02", .55, .22, .24); [put(comic, pluck(m), rel("k02", u), .11) for m, u in ((57, .1), (55, .5), (53, .9))]; put(fx, hiss(.6), rel("k02", .6), .10, .3)
# 2 ketuk, tangkap, bunuh
put(comic, glide(260, 480, .45, .3), rel("k03", .05), .07); put(fx, whoosh(.34, 250, 2600), rel("k03", .55), .4, .2); put(fx, knock(210), rel("k03", .94), .45, .1); put(comic, squeak(900, .09), rel("k03", 1.16), .08)
put(comic, glide(300, 400, 1.1, .3, .03), rel("k04", .15), .05); put(fx, hiss(1.2, .5, .1), rel("k04", .5), .16, -.3); b = rel("k04", 1.56); put(fx, whoosh(.18, 400, 5200, .8), b - .04, .6, -.1); put(fx, snap(), b + .09, .6); put(fx, gasp(.45, 1.2), b + .16, .24, .3); put(comic, pluck(46, .8), b + .22, .2)
put(fx, pad((38, 44), .8), rel("k05", 0), .09); put(fx, hiss(.8), rel("k05", .05), .2, -.4)
# 3 laju
put(fx, pad((45, 51), .62), rel("k06", 0), .06); b = rel("k06", .62); put(fx, whoosh(.2, 400, 6000, .8), b - .02, .9); put(fx, snap(), b + .16, 1.0); put(fx, thud(.9, 50), b + .16, .8); put(comic, squeak(1100, .07), b + .5, .08)
put(comic, tick(0), rel("k06b", .34), .18); put(comic, popp(), rel("k06b", .68), .3); put(comic, pluck(44, .9), rel("k06b", 1.16), .26); put(fx, gasp(.4, 1.1), rel("k06b", 1.2), .22)
# 4 rumah, 999, live
put(fx, slide(1.25), C["k07"], .2); put(fx, hiss(.5), rel("k07", .75), .14)
for u in (.50, .94, 1.34): put(fx, tone((852, 1477), .13), rel("k08", u), .15)
put(fx, tone((400, 425, 450), .5), rel("k08", 1.85), .06); put(fx, slide(2.4), rel("k08", .1), .09); put(fx, knock(260), rel("k08", .05), .2); put(fx, squeak(700, .12), rel("k08", 1.1), .05)
put(comic, tone((1046, 1318), .09), rel("k09", .05), .14); [put(comic, popp(), rel("k09", u), .13, p) for u, p in ((.3, .4), (.5, .6), (.72, .3), (.9, .6), (1.12, .4), (1.35, .6))]; put(comic, squeak(1300, .1), rel("k09", .78), .08); put(fx, hiss(.5), rel("k09", 1.1), .08, -.4)
# 5 sebelas ribu
d = E("k10") - C["k10"]; y = hiss(d, .5, .25); put(fx, y * np.linspace(.25, 1, len(y)), C["k10"], .34, -.25); y = hiss(d, .8, .25); put(fx, y * np.linspace(.15, 1, len(y)), C["k10"], .30, .3); put(fx, whoosh(2.8, 90, 1500, .5), rel("k10", .2), .2); put(fx, thud(1.4, 40), rel("k10", 1.6), .55); [put(comic, tick(i), rel("k10", .95 + i * .06), .09) for i in range(16)]
# 6 kena patuk, hero
b = rel("k11", .11); put(fx, whoosh(.16, 500, 6000, .8), b - .04, .6, -.2); put(fx, snap(), b + .08, 1.0); put(fx, thud(.6, 60), b + .08, .5); put(fx, gasp(.5, 1.3), b + .22, .28); put(fx, slap(0), b + .4, .3)
put(fx, click(700), rel("k12", .10), .55, -.3); put(comic, fade(pad((50, 57, 62, 66), 1.2), .2, .3), C["k12"], .11); put(fx, suck(.6), rel("k12", .35), .14)
put(comic, fade(pad((50, 57, 62, 66), .6), .01, .05), C["k13"], .11); b = rel("k13", .62); put(fx, knock(620), b, 1.0); put(fx, click(1500), b, .6); put(comic, glide(420, 150, .5, .4, .03), b + .15, .12); put(comic, squeak(1000, .08), b + .62, .08)
# 7 pam
for u in (.42, 1.02, 1.62): put(fx, suck(.24), rel("k14", u - .18), .42); put(fx, popp(), rel("k14", u + .2), .2)
y = bubl(1.3, 60, 420, 1500); put(fx, y, C["k15"], .34); put(fx, water(1.25), C["k15"], .12); put(comic, glide(300, 900, 1.2, .3), C["k15"], .06)
for i, u in enumerate((.16, .44, .70, .96)): put(fx, drop(1250 + 130 * i), rel("k16", u), .55); put(fx, bell(2300, .3), rel("k16", u + .01), .05)
put(comic, glide(330, 170, .6, .4, .03), rel("k16", 1.15), .11)
# 8 jangan, jangan, jangan
for n in ("k17", "k18", "k19"): put(fx, whoosh(.3, 250, 2600), rel(n, .02), .2); put(comic, tone((196, 233), .16), rel(n, .44), .3); put(comic, tone((196, 233), .22), rel(n, .64), .26); put(fx, cloth(.2), rel(n, .36), .2)
put(fx, nz(filt(noise(.3), 3500, 9000) * np.exp(-T(.3) * 9)), rel("k17", .05), .12); put(fx, cloth(.3), rel("k18", .1), .3); put(fx, nz(click(2600)), rel("k19", .2), .16); put(fx, rustle(.25), rel("k19", .15), .2)
put(comic, pluck(52, .7), rel("k20", .14), .18); put(fx, cloth(.3), rel("k20", .52), .2); [put(comic, pluck(m, .8), rel("k20", u), .16) for m, u in ((57, .62), (54, .86), (50, 1.12))]
# 9 tenang, cincin
put(comic, pad((57, 61, 64, 69), 1.4), C["k21"], .07); put(fx, gasp(.9, .7)[::-1] * .8, rel("k21", .3), .1)
put(fx, squeak(1500, .4), rel("k22", .3), .05); b = rel("k22", .95); put(comic, popp(), b, .4); put(comic, bell(2093, 1.1), b + .03, .12); put(fx, cloth(.3), rel("k22", .05), .1)
# 10 kayu
[put(comic, bell(f, 1.5), rel("k23", .08 + i * .09), .07) for i, f in enumerate((784, 988, 1175, 1568))]; put(fx, pad((67, 71, 74, 79), 1.3), C["k23"], .06)
b = rel("k24", .48); put(fx, whoosh(.3, 400, 4500, .9), b - .28, .3); put(fx, knock(300), b, .7); put(comic, bell(1568, 1.4), b, .16); put(comic, bell(2349, 1.2), b + .07, .1); [put(comic, pluck(m, .6), b + u, .2) for m, u in ((67, .0), (67, .11), (67, .2), (72, .3))]
for u in (.30, .72, 1.14): put(fx, cloth(.26), rel("k25", u - .2), .42); put(fx, knock(330), rel("k25", u), .22)
put(comic, popp(), rel("k25", 1.5), .18); put(fx, squeak(620, .18), rel("k25", 1.8), .05)
# 11 999, hospital
for u in (.74, 1.12, 1.50): put(fx, tone((852, 1477), .13), rel("k26", u), .16)
put(fx, tone((400, 425, 450), .26), rel("k26", 1.88), .08)
for i in range(2): put(fx, glide(620 if i % 2 else 860, 860 if i % 2 else 620, .62, .25) * .5, rel("k27", i * .62), .08, .5)
steps("k27", .5, .15, .16); put(fx, nz(filt(noise(1.25), 120, 900)), rel("k27", 0), .07)
put(comic, pluck(64, .6), rel("k28", .24), .16); put(comic, pluck(69, .6), rel("k28", .42), .16)
steps("k29", .28, .05, .36); put(fx, nz(filt(noise(1.3), 200, 2600) * (.6 + .4 * np.sin(2 * np.pi * 15 * T(1.3)))), C["k29"], .2); put(fx, gasp(.5, 1.2), rel("k29", .1), .16); put(comic, glide(500, 900, .8, .3, .05), rel("k29", .15), .08); put(fx, whoosh(.9, 300, 3200), rel("k29", .2), .25)
# 12 no comedy: night, breath
d = E("k32") - C["k30"]; put(fx, pad((38, 45, 50), d), C["k30"], .06); put(fx, slide(2.3), C["k30"], .07, .3); put(fx, slide(1.5), C["k31"], .09, -.1)
for i, (u, gg) in enumerate(((.3, .12), (1.9, .11), (3.4, .09))): put(fx, nz(gasp(1.0, .6)[::-1]), rel("k30", u), gg)
[put(fx, heart(), rel("k32", u), gg) for u, gg in ((.05, .5), (.55, .44), (1.15, .34))]; put(fx, nz(gasp(.5, .8)), rel("k32", .1), .16); put(fx, nz(gasp(.55, .7)), rel("k32", .75), .10); put(fx, filt(thud(1.2, 38), None, 200), rel("k32", 1.45), .5)
# 13 hospital, gambar
b = rel("k33", .34); put(fx, knock(200), b - .02, .5); put(fx, nz(bell(1900, .5)), b, .1); put(fx, hiss(.6), b + .1, .2, -.1); b = rel("k33", .74); put(fx, gasp(.5, 1.5), b, .4, .4); put(fx, gasp(.45, 1.1), b + .05, .3, -.4); put(comic, pluck(43, 1.0), b, .3); [put(fx, slap(i % 3), b + .1 + i * .13, .3, -.5) for i in range(5)]
put(fx, tone((1250,), .06), rel("k34", .45), .1); put(fx, tone((1250,), .06), rel("k34", .57), .1); b = rel("k34", 1.12); put(fx, click(2400), b, .6); put(fx, click(1300), b + .07, .5); put(comic, bell(1760, .8), b + .1, .06)
# 14 mati, kepala putus
put(comic, glide(240, 420, 1.1, .3, .03), rel("k35", .1), .07); b = rel("k35", 1.34); put(comic, pluck(44, .9), b, .28); put(fx, gasp(.4, 1.2), b + .02, .28); put(fx, whoosh(.25, 300, 3200), b - .02, .3)
put(fx, pad((40, 46), 1.45), C["k36"], .08); [put(fx, heart(), rel("k36", u), .34) for u in (.15, .7, 1.15)]; b = rel("k36", 1.46); put(fx, whoosh(.12, 500, 6000, .8), b - .05, .5); put(fx, nz(bell(1480, .7)) + .6 * np.pad(snap(), (0, int(.7 * SR) - int(.14 * SR)))[:int(.7 * SR)], b + .07, .40); put(fx, knock(420), b + .07, .5); put(fx, gasp(.5, 1.2), b + .15, .34, .3)
# 15 sembur
put(fx, hiss(.45, .02, .12), rel("k37", .5), .6, -.2); put(fx, nz(filt(noise(.25), 1500, 9000)) * np.exp(-T(.25) * 16), rel("k37", .66), .3, .3); put(fx, gasp(.5, 1.2), rel("k37", .72), .3, .3)
put(fx, water(1.5), C["k38"], .36); put(fx, bubl(1.45, 26, 500, 1500), C["k38"], .12)
for i in range(3): put(fx, glide(620 if i % 2 else 860, 860 if i % 2 else 620, .55, .25) * .5, rel("k39", i * .55), .13, -.3 + .3 * i)
put(fx, nz(filt(noise(1.55), 70, 700) * np.hanning(int(1.55 * SR))), C["k39"], .34); put(fx, whoosh(1.2, 150, 2600, .75), rel("k39", .2), .32)
# 16 tali
put(fx, tick(1), rel("k40", .62), .2); [put(comic, popp(), rel("k40", .68 + i * .13), .24) for i in range(3)]; put(comic, tone((1318, 1760), .09), rel("k40", .72), .1); put(fx, whoosh(.5, 500, 4500), rel("k40", .7), .16, .4)
steps("k41", .32, .08, .26, .6); put(comic, voice_la((66, 69), (.2, .2)), rel("k41", .05), .05); put(comic, pluck(45, 1.0), rel("k41", .62), .3); put(fx, pad((45, 51), .8), rel("k41", .62), .07)
b = C["k42"]; L_ = T(.62); put(fx, fade(form(buzz(np.interp(L_, [0, .12, .62], [420, 760, 610]) * (1 + .03 * np.sin(2 * np.pi * 9 * L_))) * .7 + .3 * noise(.62)[:len(L_)], ((700, 1300, 1), (1700, 3000, .8), (3200, 5200, .4))), .02, .12), b + .02, .34); put(fx, whoosh(.3, 300, 3800), b, .35); put(fx, slap(1), b + .36, .4)
u = .42
while u < 1.6: put(fx, slap(int(u * 10) % 3), b + u, .34 * (1 - .45 * u), .2); u += .17
put(fx, slide(.5), b + .45, .12, -.3); put(comic, squeak(1000, .09), b + 1.0, .1); put(comic, squeak(1300, .09), b + 1.2, .1); put(comic, pluck(57, .8), b + 1.36, .2)
for n in ("k03", "k07", "k10", "k17", "k21", "k23", "k26", "k33", "k35", "k37", "k40"): put(fx, whoosh(.22, 500, 5000, .7), C[n] - .14, .12)
# ---- music ----
def load(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout; return np.frombuffer(r, np.float32).reshape(-1, 2).T.astype(float)
M = load(sys.argv[2]); music = np.zeros((2, N))
def seg(a, b, src, g=1, fo=.12, lp=None):
    y = M[:, int(src * SR):int((src + b - a + fo) * SR)].copy(); y = np.stack([filt(c, None, lp) for c in y]) if lp else y; y = fade(y, .01, fo); i = int(a * SR); j = min(N, i + y.shape[1]); music[:, i:j] += y[:, :j - i] * g
def tune(n, notes, st, g=.2):
    for i, m in enumerate(notes):
        if m: put(comic, pluck(m), rel(n, .05 + i * st), g * (1 if i % 2 == 0 else .7), -.15 if i % 2 else .15)
seg(0, C["k03"], .6, 1, .05); seg(C["k03"], C["k06"], 8.6); seg(C["k06"], C["k06"] + .62, 16.6, .5, .05); seg(C["k06"] + .78, C["k07"], 24.6, .8, .1); seg(C["k07"], C["k10"], 32.6, .85, .1); seg(C["k10"], C["k11"], 48.6, 1, .05); seg(C["k11"], C["k13"] + .62, 40.6, .9, .03); seg(C["k14"], C["k17"], 24.6, .7, .1); seg(C["k17"], C["k20"], 8.6 + 6, .9, .1); seg(C["k26"], C["k30"], 16.6, .85, .5); seg(C["k33"], C["k35"], 32.6, .85, .1); seg(C["k35"], C["k36"] + 1.46, 40.6, .8, .03); seg(C["k37"], C["k40"], 48.6, .9, .1); seg(C["k42"], DUR, 48.6, 1, .1)
tune("k02", [50, 57, 53, 57, 50, 57], .22, .09); tune("k08", [50, 0, 57, 0, 53, 0, 57, 0, 50, 0, 57, 0], .2, .08); tune("k25", [62, 66, 69, 66, 62, 66, 69, 74, 69, 66, 64, 67], .2, .09); tune("k40", [62, 66, 69, 66, 62, 66], .2, .08)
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

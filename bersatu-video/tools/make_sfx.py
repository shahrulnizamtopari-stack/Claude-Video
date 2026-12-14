#!/usr/bin/env python3
"""Sound-effects bed for bersatu-video (assets/sfx.wav, 48 kHz mono). Every sound sits on a visible action, in VO time."""
import os, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR, DUR = 48000, 54.0
N = int(SR * DUR); out = np.zeros(N)
rng = np.random.default_rng(7)

def lp(x, fc):
    a = 1 - np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y
def env(n, att, rel):
    e = np.ones(n); a = int(att * SR); r = int(rel * SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if r: e[-r:] *= np.linspace(1, 0, r) ** 2
    return e
def put(sig, t, g):
    i = int(t * SR); j = min(N, i + len(sig))
    if 0 <= i < N: out[i:j] += g * sig[: j - i]
def tone(f, d, att=.003, rel=None):
    n = int(d * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * f * tt) * env(n, att, rel if rel is not None else d * .8)
def noise(d): return rng.standard_normal(int(d * SR))

def whoosh(d=.38):
    n = int(d * SR); s = noise(d); tt = np.arange(n) / SR
    s = lp(s, 2600) - lp(s, 300)
    e = np.sin(np.pi * np.clip(tt / d, 0, 1)) ** 2
    return s * e * 1.4
def pop():
    d = .1; n = int(d * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (620 * np.exp(-tt * 28) + 200) * tt) * env(n, .001, .09) * .7
def tick(f=2100): return tone(f, .035, .001, .03) * .35
def ching(f=1900):
    a = tone(f, .35, .002, .33); b = tone(f * 1.5, .25, .002, .23); a[:len(b)] += .5 * b
    return a * .25
def impact(d=.6):
    s = noise(d); s = lp(s, 800) * env(len(s), .002, d * .9)
    n = int(d * SR); tt = np.arange(n) / SR
    sub = np.sin(2 * np.pi * (75 * np.exp(-tt * 4) + 42) * tt) * env(n, .002, d * .85)
    return s * 1.1 + sub * 1.0
def ding():
    a = tone(1320, .9, .002, .85); b = tone(1980, .6, .002, .55); a[:len(b)] += .4 * b
    return a * .35
def drain(d=.68):
    n = int(d * SR); tt = np.arange(n) / SR
    f = 900 * np.exp(-tt * 2.6) + 120
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .01, .2) * .35
def send():
    d = .22; n = int(d * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (500 + 1400 * tt / d) * tt) * env(n, .005, .12) * .4
F = 0.033  # one frame of anticipation

# cuts: soft whoosh
for t in (2.85, 10.55, 23.75, 27.0, 31.3, 38.2, 40.2, 44.3):
    put(whoosh(), t - .2, 0.45)
# 01 dulu: BERSATU pill bump, PENERAJU pop
put(pop(), 0.3 + F, 0.7); put(pop(), 1.0 + F, 0.9)
# 02 map rises, 13 tags tick up, BERSATU ? pop
put(whoosh(.5), 2.9, 0.4)
for k in range(13): put(tick(1400 + 50 * k), 4.3 + k * 3.0 / 12 + F, 0.9)
put(ching(1700), 7.4 + F, 0.8)
put(pop(), 8.9 + F, 1.0)
# 03 KOSONG slam
put(impact(.9), 9.6 + F, 1.0); put(pop(), 9.85 + F, 0.6)
# 04 four names: count, row whooshes, stamp hits, x2
for k in range(4): put(tick(1600 + 120 * k), 11.0 + k * .13 + F, 0.8)
put(impact(.35), 12.6 + F, 0.45)
for t in (14.2, 15.8, 17.0, 18.8):
    put(whoosh(.25), t - .2, 0.35)
    put(impact(.25), t + .55 + .2 + F, 0.55); put(tick(900), t + .75 + F, 0.8)
put(pop(), 20.3 + F, 1.0); put(pop(), 21.9 + F, 0.7)
# 05 perak: outline draw, ? pulses, Peja crossed out
put(whoosh(.5), 24.55, 0.35)
put(pop(), 24.7 + F, 1.0)
put(pop(), 26.05 + F, 0.8)
put(impact(.3), 26.5 + F, 0.5); put(impact(.3), 26.62 + F, 0.4)
put(drain(.5), 26.8 + F, 0.6)
# 06 hamzah: hit, pill, quote card, "dipecat"
put(impact(.6), 27.08 + F, 0.85); put(ching(2000), 27.1 + F, 0.5)
put(pop(), 27.75 + F, 0.8)
put(whoosh(.35), 28.35, 0.35)
put(impact(.35), 29.4 + F, 0.6)
# 07 map fills: PAS ticks, Wawasan, Pejuang, Gerakan
for k in range(8): put(tick(1500 + 60 * k), 32.1 + k * .16 + F, 0.9)
for k in range(3): put(tick(2000 + 90 * k), 34.7 + k * .3 + F, 0.9)
put(pop(), 36.2 + F, 0.8); put(pop(), 36.6 + F, 0.8)
put(ching(1800), 37.0 + F, 0.6)
# 08 bars grow, BERSATU 0 hit
for k in range(4): put(tick(900 + 140 * k), 38.25 + k * .08 + F, 0.7)
put(impact(.8), 39.0 + F, 0.95); put(pop(), 39.05 + F, 0.6)
# 09 status: ring, ?, BELUM MUKTAMAD
for k in range(8): put(tick(1300 + 50 * k), 40.7 + 1.4 * (1 - (1 - k / 7) ** 2) + F, 0.6)
put(pop(), 41.0 + F, 0.9)
put(impact(.4), 43.2 + F, 0.55)
# 10 pilih: A, B, portrait, exit slide, end pill
put(whoosh(.35), 46.5, 0.35); put(pop(), 46.8 + F, 0.7)
put(whoosh(.35), 49.75, 0.4); put(impact(.4), 50.1 + F, 0.5)
put(pop(), 51.05 + F, 0.9)
put(drain(.6), 51.9 + F, 0.7)
put(ding(), 52.5 + F, 0.8)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", pk)

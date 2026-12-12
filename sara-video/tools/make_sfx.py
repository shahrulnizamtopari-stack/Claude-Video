#!/usr/bin/env python3
"""Sound-effects bed for sara-video (assets/sfx.wav, 48 kHz mono). Every sound sits on a visible action, in VO time."""
import os, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR, DUR = 48000, 53.5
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
for t in (4.62, 6.80, 11.45, 17.10, 23.75, 29.70, 35.40, 41.10, 47.25):
    put(whoosh(), t - .2, 0.45)
# hook: card rise, balance count chings, "19" clock pulse, HANGUS hit
put(whoosh(.5), 0.0, 0.5)
for k in range(8): put(tick(1700 + 60 * k), 0.45 + 1.6 * (1 - (1 - k / 7) ** 2) + F, 0.8)
put(ching(), 2.05 + F, 1)
put(tick(1200), 3.05 + F, 1.2)
put(impact(.55), 4.0 + F, 0.75)
# threads comments
for t in (4.70, 5.24, 5.92): put(pop(), t + F, 0.8)
# 9 juta count + month pills ticking
put(ching(1600), 9.3 + F, 0.9)
for k in range(12): put(tick(1500 + 40 * k), 9.65 + k * (11.0 - 9.65) / 11 + F, 0.9)
# rate rows + eKasih pills
for t in (11.43, 13.39, 14.14): put(whoosh(.25), t, 0.35)
for k in range(3): put(pop(), 15.85 + k * .14 + F, 0.9)
# carry-over pill, bars stacking, RM600 hit
put(pop(), 18.25 + F, 0.9)
for k in range(12): put(tick(900 + 70 * k), 17.10 + 2.5 + k * (22.75 - 19.6) / 11 + F, 0.9)
put(impact(.4), 22.8 + F, 0.5)
# official answer: quote card, balance drains, LUPUT hit
put(whoosh(.4), 24.15, 0.4)
put(drain(), 27.68 + F, 1)
put(impact(.8), 28.36 + F, 0.95)
# 99.7%
for k in range(10): put(tick(1300 + 50 * k), 31.2 + 1.4 * (1 - (1 - k / 9) ** 2) + F, 0.7)
put(ding(), 32.6 + F, 0.8)
put(pop(), 33.95 + F, 1)
# tiles + checks
for t in (37.30, 37.65, 37.98, 38.40, 38.85, 39.78): put(pop(), t + F, 0.75); put(tick(2400), t + .18 + F, 0.6)
put(pop(), 40.15 + F, 0.9)
# 3 steps
for t in (41.13, 43.69, 45.53): put(whoosh(.25), t, 0.3)
for t in (43.44, 45.12, 46.50): put(pop(), t + F, 0.9); put(tick(2600), t + .05 + F, 0.6)
# ending: chat in, message send, reply, share pill, clock pill, soft hit
put(whoosh(.4), 47.9, 0.35)
put(send(), 49.25 + F, 1)
put(pop(), 49.75 + F, 0.8)
put(pop(), 48.95 + F, 0.9)
put(impact(.6), 50.5 + F, 0.45)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", pk)

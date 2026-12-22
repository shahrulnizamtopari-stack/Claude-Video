#!/usr/bin/env python3
"""Sound-effects bed for johan-video (assets/sfx.wav, 48 kHz mono). Every sound sits on a visible action, in VO time."""
import os, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR, DUR = 48000, 62.0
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

for t in (6.42, 13.62, 21.70, 31.05, 39.86, 46.70, 53.0): put(whoosh(), t - .2, .45)
P = lambda t, g=.85: put(pop(), t + F, g)
W = lambda t: put(whoosh(.25), t - .05, .3)
# rows sliding in, then their pills
for t in (.25, 3.5, 16.18, 17.32, 18.88, 22.0, 23.67, 28.3, 36.3, 36.65, 37.75, 41.8, 42.53, 53.9, 57.1): W(t)
for t in (2.91, 16.6, 18.0, 19.58, 22.81, 24.2, 28.53, 32.6, 37.24, 44.4, 47.0, 54.9, 58.95): P(t)
put(impact(.7), 4.83 + F, .8); put(ching(2000), 4.9 + F, .6)
put(impact(.6), 6.9 + F, .9)
for k in range(16): put(tick(1200 + 60 * k), 9.75 + 2.1 * (1 - (1 - k / 15) ** 2) + F, .6)
put(impact(.7), 12.05 + F, .8); put(ching(1800), 12.1 + F, .8)
P(13.7); P(30.05, 1); put(impact(.35), 30.05 + F, .4)
put(impact(.8), 35.25 + F, 1.0)
put(ching(1900), 38.1 + F, .7); put(pop(), 38.1 + F, .9)
put(ding(), 45.78 + F, .8)
for k in range(12): put(tick(1300 + 40 * k), 47.3 + k * .06 + F, .4)
put(impact(.7), 49.15 + F, .9)
for k in range(12): put(tick(1900 - 80 * k), 50.0 + k * .22 + F, .7)
put(impact(.5), 51.55 + F, .6); put(drain(.6), 52.1, .4)
P(59.56, 1); put(ding(), 59.7, .7)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", pk)

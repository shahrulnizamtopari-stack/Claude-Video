#!/usr/bin/env python3
"""Sound-effects bed for mufti-video (assets/sfx.wav, 48 kHz mono). Every sound sits on a visible action, in VO time."""
import os, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR, DUR = 48000, 51.6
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

def boom(): return impact(.9)
# cuts and camera flights
for t in (4.72, 9.23, 13.31, 18.11, 26.83, 39.27, 43.03, 46.80): put(whoosh(), t - .2, .45)
put(whoosh(1.1), 6.2, .4); put(whoosh(.8), 7.85, .6)          # globe -> Malaysia -> KL
put(whoosh(.9), 23.75, .7); put(whoosh(1.2), 34.85, .3)       # dive to Perlis, pull back to the peninsula
# 01 hook
put(impact(.4), .1, .6)
for k in range(12): put(tick(1500 + 60 * k), .3 + k * .045 + F, .6)
put(pop(), .98 + F, .8); put(impact(.6), 1.68 + F, .9); put(impact(.45), 2.44 + F, .8); put(ding(), 4.22, .35)
# 02 peta
put(impact(.7), 5.32, .9); put(pop(), 6.35 + F, .8); put(pop(), 7.28 + F, .9); put(ching(1700), 8.32, .6); put(ching(2000), 8.47, .5)
# 03 takrif
put(impact(.4), 9.82, .7); put(whoosh(.3), 10.6, .5); put(impact(.4), 10.85, .5); put(pop(), 11.47 + F, .7); put(ching(1800), 11.75 + F, .8)
# 04 aliran
put(pop(), 13.76 + F, .9); put(whoosh(.5), 15.35, .35); put(ching(1700), 16.25 + F, .9); put(ching(2000), 17.15 + F, .9)
# 05 sokong
for k in range(12): put(tick(1300 + 70 * k), 18.95 + k * .2 + F, 1.0)
put(ching(1900), 21.35 + F, .9); put(pop(), 19.85 + F, .8); put(pop(), 21.9 + F, .8)
# 06 maza
put(pop(), 24.08 + F, .6); put(impact(.6), 24.62, 1.0); put(pop(), 25.28 + F, .8); put(impact(.7), 26.27, .8)
# 07 luar
for k in range(15): put(tick(1700 + 30 * k), 27.15 + k * .05, .45)
for k in range(6): put(tick(800 - 40 * k), 28.35 + k * .06, .8)
for k in range(6): put(tick(600), 29.2 + k * .05, .5)
put(pop(), 28.42 + F, .7); put(pop(), 30.72 + F, .8); put(impact(.6), 31.13 + F, .8)
# 08 titah: calm, soft bells only
put(ding(), 32.2, .45); put(whoosh(.5), 33.9, .25); put(ding(), 34.4, .3)
for k in range(9): put(tone(880 + 55 * k, .25, .004, .24), 35.47 + k * .12, .1)
# 09/10 balance
put(impact(.7), 39.85, .9); put(pop(), 40.8 + F, .6)
for k in range(5): put(tick(900 + 60 * (k % 2)), 42.3 + k * .13, .8)
put(whoosh(.35), 43.25, .5); put(impact(.7), 43.55, .9); put(pop(), 44.3 + F, .6)
for k in range(5): put(tick(900 + 60 * (k % 2)), 45.2 + k * .13, .8)
# 11 pilih
put(pop(), 47.7 + F, 1.0); put(pop(), 48.75 + F, 1.0); put(ding(), 49.5, .9)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", pk)

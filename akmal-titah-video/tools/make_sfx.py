#!/usr/bin/env python3
"""Sound-effects bed for akmal-titah-video (assets/sfx.wav, 48 kHz mono). Every sound sits on a visible action, in VO time."""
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


def P(t, g=.9): put(pop(), t + F, g)
def H(t, g=.8, d=.6): put(impact(d), t + F, g)
for t in (8.68, 13.94, 21.55, 29.75, 36.15, 42.43, 46.43, 48.58): put(whoosh(), t - .2, .45)
# 01 quote sweeps, "diajar!", SIAPA CAKAP
P(.35, .5); put(whoosh(.5), 2.73, .3); put(whoosh(.6), 6.36, .4); H(7.32, .8, .8); P(7.9, 1)
# 02 reveal
H(8.72, .5); P(9.13); P(9.83, .8); put(tick(1500), 11.15, .8)
# 03 sweep on "jangan jadi alasan", LAPORAN POLIS stamp
put(whoosh(.6), 17.65, .4); H(20.44, .9, .7)
# 04 titah: soft and calm
P(21.62, .6); put(tick(1500), 24.3, .7); put(ding(), 26.32 + F, .7); P(28.07, .8)
# 05 junjung kasih, tapi, 7 + 5 tiles, letak jawatan
P(30.74); H(31.79, .5)
for k in range(7): put(tick(1400 + 70 * k), 32.05 + k * .16 + F, .9)
for k in range(5): put(tick(1900 + 80 * k), 33.24 + k * .2 + F, .9)
H(35.03, 1, .9)
# 06 three rows
for t in (36.88, 38.2, 40.32): put(whoosh(.25), t - .15, .4); P(t + .2, .6)
put(ching(1800), 41.47 + F, .7)
# 07 dulu / sekarang, portrait, typing dots
P(42.55, .7); H(43.7, .45); P(45.05, .8); P(45.5, .9)
for k in range(4): put(tick(1000), 45.7 + k * .16, .6)
# 08 prinsip sama ?
P(46.5, .8); P(47.1, .9); H(47.86, 1, .8)
# 09 quote again, end pill
put(whoosh(.4), 50.6, .3); put(whoosh(.5), 51.1, .4); put(ding(), 51.85 + F, .8)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", pk)

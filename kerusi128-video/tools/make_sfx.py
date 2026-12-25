#!/usr/bin/env python3
"""Sound-effects bed for kerusi128-video (assets/sfx.wav, 48 kHz mono). Every sound sits on a visible action, in VO time."""
import os, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import re
SR, DUR = 48000, float(re.search(r"TOTAL = [\d.]+, ([\d.]+)", open(os.path.join(ROOT, "tools", "build.py")).read())[1])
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


def rumble(d, f0=70, fi=.1, fo=.5):
    """Train: low rolling noise + wheel hum + soft rail clicks."""
    n = int(d * SR); tt = np.arange(n) / SR; s = noise(d); s = (lp(s, 520) - lp(s, 60)) * 1.5 + .25 * np.sin(2 * np.pi * f0 * tt) + .12 * np.sin(2 * np.pi * f0 * 6.02 * tt) * (1 + .4 * np.sin(2 * np.pi * 5 * tt))
    return s * env(n, fi, fo)
def chime():
    a = np.zeros(int(1.2 * SR))
    for k, f in enumerate((988, 784)): x = tone(f, .7, .004, .66) + .3 * tone(f * 2, .7, .004, .5); i = int(k * .26 * SR); a[i:i+len(x)] += x
    return a * .4
def hiss(d=.5): s = noise(d); return (s - lp(s, 3000)) * env(len(s), .05, .4) * .5
def flipper(): return np.concatenate([tick(900 - 90 * k)[:int(.03 * SR)] for k in range(8)]) * 1.6

# cuts and camera flights
for t in (5.92, 9.36, 16.16, 24.3, 26.94, 33.54, 37.48, 44.06, 46.94, 51.4): put(whoosh(), t - .2, .45)
def paper(d=.16): s = noise(d); return (s - lp(s, 1500)) * env(len(s), .01, d * .8) * .5
def murmur(d): s = noise(d); return (lp(s, 700) - lp(s, 180)) * env(len(s), .4, .8) * .5
# 01 hook: seats switch on
put(impact(.6), .05, .8)
for k in range(16): put(tick(900 + 70 * k), .08 + 1.05 * (k / 16) ** 1.6, .7)
put(ching(1900), 1.15, .9); put(whoosh(1.6), 1.7, .4); put(murmur(5.6), .2, .16); put(pop(), 3.38 + F, .9); put(impact(.45), 3.42, .6); put(pop(), 3.86 + F, .8)
# 02 langkawi
put(whoosh(1.2), 6.0, .55); put(ching(1700), 6.65, .7); put(pop(), 6.12 + F, .6); put(pop(), 7.9 + F, .9); put(impact(.7), 8.5, 1.1)
# 03 lapor: papers, camera shutters
put(murmur(6.6), 9.4, .3); put(paper(), 10.0, .9); put(pop(), 10.05 + F, .6); put(paper(), 11.25, .9); put(pop(), 11.3 + F, .6); put(pop(), 12.08 + F, .8)
for t in (12.2, 12.75, 13.3, 13.95, 14.4, 15.0, 15.5): put(tick(2600), t, .9); put(paper(.05), t + .04, .8)
put(pop(), 13.1 + F, .9); put(pop(), 14.72 + F, .8)
# 04 kekal: plates light up
put(pop(), 17.5 + F, .8)
for k in range(20): put(tick(1000 + 45 * k), 19.8 + k * .1, .5)
put(impact(.45), 21.0, .7); put(ching(1900), 21.6, .8); put(pop(), 22.3 + F, .8); put(pop(), 23.45 + F, .8)
# 05 zahid
put(impact(.8), 24.68, 1.1); put(drain(.6), 24.75, .5); put(pop(), 24.95 + F, .6)
# 06 nasihat
put(pop(), 27.85 + F, .9); put(whoosh(.45), 29.35, .4); put(pop(), 29.45 + F, .7); put(whoosh(.7), 32.2, .4); put(ching(1500), 32.9, .6)
# 07 surat: chair turns, envelope slides
put(whoosh(.8), 33.6, .4); put(paper(.6), 34.45, .9); put(pop(), 34.45 + F, .7); put(impact(.8), 36.27, 1.1); put(drain(.8), 36.4, .7)
# 08 umno: twelve letters, stamps
put(pop(), 38.0 + F, .9); put(pop(), 38.46 + F, .9); put(pop(), 39.62 + F, .7)
for k in range(12): put(paper(), 40.62 + k * .115 + .2, .9); put(tick(500 + 20 * k), 40.62 + k * .115 + .28, .9)
put(ching(1700), 42.0, .8)
for k in range(12): put(tick(300), 43.46 + k * .028, .9)
put(impact(.7), 43.5, 1.1)
# 09 pas: ballots
for k in range(7): put(paper(.2), 44.3 + k * .34, .7); put(tick(700), 44.2 + k * .34 + .7, .8)
put(impact(.5), 44.97, .7)
# 10 tarik
put(pop(), 47.75 + F, .8); put(ching(1900), 48.2, .7); put(impact(.7), 48.98, 1.0); put(pop(), 49.7 + F, .9); put(drain(.6), 50.7, .4); put(murmur(4.4), 47, .3)
# 11 pilih
put(pop(), 51.8 + F, .7); put(ching(1700), 52.85, .8); put(ching(1400), 55.15, .8); put(pop(), 57.05 + F, 1.0); put(ding(), 57.6, .8)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", pk)

#!/usr/bin/env python3
"""Sound-effects bed for ecrl-stesen-video (assets/sfx.wav, 48 kHz mono). Every sound sits on a visible action, in VO time."""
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
for t in (5.16, 12.8, 18.84, 22.28, 28.04, 37.3, 42.04, 46.66): put(whoosh(), t - .2, .45)
put(whoosh(1.2), 5.1, .4); put(whoosh(.9), 7.6, .55); put(whoosh(.9), 32.8, .35)
# 01 hook: train rolls in, brakes, door chime, doors, steps, sign flips
put(rumble(2.4, 74, .02, 1.5), 0, .62); put(whoosh(.7), .35, .6); put(whoosh(.35), 2.02, .5); put(hiss(.5), 2.2, .5); put(chime(), 2.38, .55); put(whoosh(.45), 2.42, .3)
for k in range(4): put(tick(420), 2.98 + k * .24, 1.1)
put(flipper(), 4.56, .9); put(impact(.6), 4.72, 1.0); put(pop(), 4.82 + F, .8)
# 02 nama
put(pop(), 6.05 + F, .8); put(impact(.4), 6.1, .5); put(pop(), 8.9 + F, .9); put(impact(.45), 8.45, .7)
for k in range(12): put(tick(1300 + 60 * k), 10.15 + k * .075, .7)
put(ching(1800), 11.12, .9)
# 03/04
put(impact(.6), 12.86, .8); put(rumble(6.0, 82, .3, .9), 12.85, .3); put(impact(.5), 14.23, .8); put(pop(), 16.25 + F, .9); put(drain(.7), 17.82, .9); put(ching(1900), 18.5, .8)
# 05 laluan
put(pop(), 19.2 + F, .8); put(whoosh(1.0), 19.15, .35); put(whoosh(.7), 20.92, .7); put(pop(), 20.96 + F, .9); put(ching(1700), 21.62, .7)
# 06 lapan
for k in range(8): put(pop(), 22.52 + k * .29, .55); put(tick(1200 + 90 * k), 22.55 + k * .29, .7)
put(ching(1900), 24.8, .8); put(impact(.6), 26.24, 1.0); put(impact(.45), 26.42, .8); put(drain(.6), 26.65, .6); put(ching(1500), 27.48, .8)
# 07 exco
put(impact(.6), 28.3, .9); put(pop(), 29.25 + F, .7); put(whoosh(.5), 31.8, .35)
# 08 tengah
put(pop(), 33.42 + F, .9); put(ching(1600), 34.95, .7); put(ching(1900), 36.05, .7)
# 09 maju: blocks rise
for k in range(14): put(tick(700 + 55 * k), 38.2 + k * .085, .8)
put(ching(2000), 39.45, .7)
# 10 sampai
put(rumble(1.9, 74, .1, 1.0), 40.35, .5); put(impact(.45), 40.8, .8); put(chime(), 41.3, .3)
# 11 sadai
put(impact(.6), 44.2, .8); put(impact(.6), 44.72, .9); put(pop(), 45.5 + F, .8)
for k in range(3): put(tone(660, .12, .004, .1), 45.75 + k * .3, .16)
# 12 pilih
put(pop(), 47.05 + F, .7); put(ching(1700), 47.9, .8); put(ching(1400), 50.6, .8); put(pop(), 53.45 + F, 1.0); put(ding(), 53.95, .8)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", pk)

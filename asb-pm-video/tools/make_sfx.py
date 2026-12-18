#!/usr/bin/env python3
"""Sound-effects bed for asb-pm-video (assets/sfx.wav, 48 kHz mono). Synth palette from bersatu-video; times from beats.json."""
import json, os, sys, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "..", "bersatu-video", "tools"))
B = json.load(open(os.path.join(ROOT, "assets", "beats.json")))
b = B["beats"]; SC = {s[0]: s[1] for s in B["scenes"]}
SR, DUR = 48000, B["total"]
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
    s = lp(s, 2600) - lp(s, 300); e = np.sin(np.pi * np.clip(tt / d, 0, 1)) ** 2
    return s * e * 1.4
def pop():
    d = .1; n = int(d * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (620 * np.exp(-tt * 28) + 200) * tt) * env(n, .001, .09) * .7
def tick(f=2100): return tone(f, .035, .001, .03) * .35
def ching(f=1900):
    a = tone(f, .35, .002, .33); c = tone(f * 1.5, .25, .002, .23); a[:len(c)] += .5 * c
    return a * .25
def impact(d=.6):
    s = noise(d); s = lp(s, 800) * env(len(s), .002, d * .9)
    n = int(d * SR); tt = np.arange(n) / SR
    sub = np.sin(2 * np.pi * (75 * np.exp(-tt * 4) + 42) * tt) * env(n, .002, d * .85)
    return s * 1.1 + sub * 1.0
def ding():
    a = tone(1320, .9, .002, .85); c = tone(1980, .6, .002, .55); a[:len(c)] += .4 * c
    return a * .35
def drain(d=.68):
    n = int(d * SR); tt = np.arange(n) / SR
    f = 900 * np.exp(-tt * 2.6) + 120
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .01, .2) * .35
def pulse():
    d = .5; n = int(d * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * 110 * tt) * np.exp(-tt * 6) * .6
F = 0.033
def square(f, d, g=.25):
    n = int(d * SR); tt = np.arange(n) / SR
    return np.sign(np.sin(2 * np.pi * f * tt)) * env(n, .003, .02) * g
def buzzer(d=.5): return lp(square(220, d, 1.0) + square(331, d, .6), 2500) * .4
def chime():   # station "ding-dong"
    a = tone(988, .9, .003, .85) * .5; b_ = tone(784, 1.1, .003, 1.05) * .5
    s = np.zeros(int(1.5 * SR)); s[:len(a)] += a; i = int(.42 * SR); s[i:i + len(b_)] += b_[:len(s) - i]
    return s
def knock():
    d = .09; n = int(d * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * 160 * tt) * np.exp(-tt * 55) + lp(noise(d), 1500) * np.exp(-tt * 70) * .6) * .9
def rumble(d=1.6):
    n = int(d * SR); tt = np.arange(n) / SR; s = lp(noise(d), 180) * 3
    s += np.sin(2 * np.pi * (40 + 30 * tt / d) * tt) * .5
    return s * np.sin(np.pi * np.clip(tt / d, 0, 1)) ** 1.5
def slide(d=.45):
    n = int(d * SR); tt = np.arange(n) / SR; s = lp(noise(d), 900) - lp(noise(d), 200)
    return s * np.sin(np.pi * tt / d) * .9
def coins():
    s = np.zeros(int(.6 * SR))
    for k, f in enumerate((2600, 3100, 2800, 3400, 3000)):
        c = ching(f); i = int(k * .07 * SR); s[i:i + len(c)] += c[:len(s) - i]
    return s
for sid, st in SC.items():
    if st > 0: put(whoosh(), st - .2, 0.45)
# hook
put(impact(.6), b["t_14"] - .1 + F, .8); put(pop(), .15 + F, .5)
for k in range(8): put(tick(1500 - 60 * k), b["t_skr"] + .05 + k * .06 + F, .55)
put(drain(.6), b["t_skr"] + .05, .5); put(impact(.7), b["t_hil"] + .22 + F, .9)
# empat
for k in range(4): put(pop(), b["t_4"] - .15 + k * .14 + F, .6)
# faedah
put(slide(.35), b["t_semua"] - .1, .5); put(whoosh(.4), b["t_dulu1"], .35); put(pop(), b["t_7"] + F, .7)
put(drain(.5), b["t_skr2"], .5); put(pop(), b["t_2p"] + F, .7)
# besar
for k in range(10): put(tick(1400 + 50 * k), b["t_180"] - .4 + k * .09 + F, .5)
put(impact(.5), b["t_bil"] + F, .6); put(rumble(2.0), b["t_bil"] + .4, .5); put(whoosh(.8), b["t_pecut"] - .8, .7)
# bonus
put(slide(.4), SC["bonus"] + .1, .4); put(pop(), b["t_6b"] + F, .7); put(coins(), b["t_6b"] + .05, .5)
put(drain(.5), b["t_lepas"], .4); put(impact(.5), b["t_tak"] + .5 + .22 + F, .8)
# krisis
put(slide(.8), SC["krisis"] + .1, .35); put(pulse(), b["t_krisis"] + F, .8); put(buzzer(.3), b["t_covid"] + .1, .35); put(impact(.6), b["t_5"] + .12 + F, .9)
# rekod
put(pop(), b["t_bayar"] - .2 + F, .5)
for k in range(10): put(tick(1600 + 50 * k), b["t_11"] - .3 + k * .08 + F, .5)
put(ching(1900), b["t_bil2"] + .05, .7); put(coins(), b["t_bil2"] + .1, .6); put(whoosh(.5), b["t_bil2"] + .2, .35); put(impact(.5), b["t_paling"] + .32 + F, .8)
# ganda
put(whoosh(.4), b["t_band"] - .1, .35); put(pop(), b["t_3"] + F, .9); put(ching(2200), b["t_3"] + .1, .5); put(whoosh(.4), b["t_dulu3"] - .2, .3); put(pop(), b["t_2k"] + F, .5)
# rindu
for k in range(7): put(tick(1000 + 80 * k), b["t_zaman"] - .3 + k * .12 + F, .5)
put(pop(), b["t_kom"] + F, .8); put(ding(), b["t_kom"] + .1, .6)
pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", pk)

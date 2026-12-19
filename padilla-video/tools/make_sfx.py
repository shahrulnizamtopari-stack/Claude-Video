#!/usr/bin/env python3
"""Sound-effects bed for padilla-video (assets/sfx.wav, 48 kHz mono). Synth palette from bersatu-video; times from beats.json."""
import json, os, sys, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "..", "bersatu-video", "tools"))
B = json.load(open(os.path.join(ROOT, "assets", "beats.json")))
b = B["beats"]; SC = {s[0]: s[1] for s in B["scenes"]}
R3, R7, PSTART = B["r3"], B["r7"], B["pstart"]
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
for sid, st in SC.items():
    if st > 0 and sid not in ("ingat",): put(whoosh(), st - .2, 0.45)
put(whoosh(.9), SC["ingat"] - .3, .2)
# 01 hook
put(pop(), .3 + F, .7); put(whoosh(.4), b["t_keji"] - .35, .3); put(impact(.5), b["t_keji"] + .1 + F, .7)
# 02 kes
put(whoosh(.6), SC["kes"], .3); put(pop(), b["t_8"] + F, .7); put(impact(.4), b["t_7"] + F, .7); put(pop(), b["t_7"] + .1 + F, .5)
put(whoosh(1.0), SC["kes"] + 2.2, .2)
for k in range(3): put(pulse(), b["t_lhd"] - .6 + k * .4, .6)
# 03 senjata
for t in R3: put(pop(), t - .05 + F, .8)
put(impact(.35), R3[2] + .3 + F, .55)
# 04 hukum
put(pop(), b["t_ms"] + F, .7)
for i in range(3): put(tick(1300 + 200 * i), b["t_ms"] + .55 + i * .3 + F, 1.0)
for k in range(8): put(tick(1500 + 60 * k), b["t_15"] + k * .07 + F, .8)
put(ching(1900), b["t_15"] + .6, .6); put(impact(.6), b["t_15"] + .6 + F, .7)
put(impact(.35), b["t_15"] + .9 + F, .6); put(pop(), b["t_15"] + .9 + F, .6)
# 05 polis
for i in range(7): put(pop(), PSTART + i * .07 + F, .35)
put(impact(.5), b["t_sah"] + F, .8); put(pop(), b["t_sah"] + .1 + F, .6)
# 06 padilla
put(pop(), SC["padilla"] + .15 + F, .6); put(impact(.4), b["t_dip"] + F, .6); put(pop(), b["t_dip"] + F, .6)
put(pop(), b["t_mac"] + F, .6); put(whoosh(.8), b["t_tun"] - .3, .45)
for k in range(2): put(pulse(), b["t_tun"] + .5 + k * .3, .6)
# 07 perang
put(whoosh(.35), b["t_per"] - .35, .4); put(impact(.9), b["t_per"] + .12 + F, 1.0)
put(whoosh(.2), b["t_tak"], .5); put(ding(), b["t_tak"] + .05 + F, .8); put(pop(), b["t_takde"] + F, .6)
for t in R7: put(whoosh(.3), t - .3, .25); put(pop(), t - .15 + F, .6)
# 08 ingat: soft
for k in range(10): put(tone(880 + 60 * (k % 3), .9, .005, .85) * .16, b["t_gug"] - .4 + k * .16 + F, 1.0)
put(drain(.9), b["t_10"] - .2, .25)
for k in range(10): put(tick(1000 + 40 * k), b["t_10"] + k * .07 + F, .5)
put(pop(), b["t_uu"] + F, .7); put(impact(.6), b["t_lem"] + F, .8)
# 09 sabah
put(impact(.6), SC["sabah"] + .05 + F, .8); put(pop(), b["t_sb"] + .3 + F, .7); put(pop(), b["t_dir"] + F, .7)
for k in range(10): put(tick(2400 - 40 * k), b["t_set"] + .45 + k * .1 + F, .6)
put(whoosh(.3), b["t_set"] + 1.55, .4); put(ding(), b["t_set"] + 1.7 + F, .8)
pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", pk)

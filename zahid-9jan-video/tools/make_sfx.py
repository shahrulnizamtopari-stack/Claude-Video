#!/usr/bin/env python3
"""Sound-effects bed for zahid-9jan-video (assets/sfx.wav, 48 kHz mono). Synth palette from bersatu-video; times from beats.json."""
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
for sid, st in SC.items():
    if st > 0: put(whoosh(), st - .2, 0.45)
def ticks(t0, t1, n, f0=1200, f1=2100, g=.8):
    for k in range(n): put(tick(f0 + (f1 - f0) * k / n), t0 + (t1 - t0) * k / n + F, g)
put(whoosh(.5), 0, .4); put(pop(), .45 + F, .6); put(impact(.5), b["t1"] + F, .8)
ticks(b["t_lep"] + .3, b["t16"], 16); put(impact(.7), b["t16"] + F, 1.0)
put(pop(), SC["d19"] + .4 + F, .7); put(pop(), b["t_zah"] + F, .7); put(impact(.35), b["t_kek"] + F, .6); put(ching(1700), b["t_par"], .4)
put(whoosh(.7), SC["d21"] + .1, .3); put(pop(), SC["d21"] + .85 + F, .7); put(impact(.8), b["t_kel"] + F, 1.0)
put(ding(), b["t_kk"] + F, .6)
for k in range(17): put(tick(900 + 30 * k), SC["pau"] + .2 + k * .045 + F, .35)
ticks(b["t_bila"] - .35, b["t_9"], 16); put(impact(.8), b["t_9"] + F, 1.0)
put(whoosh(.3), SC["mkt"] + .1, .3); put(pop(), b["t_mk"] + .3 + F, .8); put(ching(1900), b["t_mk"] + .34, .5)
put(whoosh(.3), b["t_nk"], .35); put(impact(.4), b["t_wak"] + F, .65); put(whoosh(.35), b["t_soal"] - .15, .3)
put(whoosh(.3), SC["puad"] + .3, .3); put(impact(.3), b["t_ped"] + F, .5); put(whoosh(.35), b["t_kat"] - .05, .35)
put(whoosh(.5), b["t_air"], .4); put(impact(.6), b["t_air"] + .4 + F, .8); put(pop(), b["t_zz"] + F, .7)
put(pop(), SC["jawab"] + .1 + F, .6); put(whoosh(.3), b["t_ph"] - .1, .35); put(whoosh(.3), b["t_kp"] - .05, .35); put(ding(), b["t_sel"] + F, .5)
put(pop(), SC["johari"] + .1 + F, .6); put(drain(.68), b["t_tt"], .7); put(pop(), b["t_jj"] + F, .8); put(impact(.45), b["t_km"] + F, .7); put(ching(1900), b["t_km"] + .1, .5)
put(pop(), SC["pilih"] + .1 + F, .6); put(pop(), b["t_ikut"] + F, .7); put(impact(.5), b["t_drag"] + F, .75)
put(pop(), b["t_kom"] + F, .8); put(ding(), b["t_kom"] + .1, .7)
pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", pk)

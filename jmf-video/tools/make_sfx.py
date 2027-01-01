#!/usr/bin/env python3
"""Sound-effects bed for jmf-video (assets/sfx.wav, 48 kHz mono). Synth palette from bersatu-video; times from beats.json."""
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
def drone(d, f=46):
    n = int(d * SR); tt = np.arange(n) / SR
    return (np.sin(2*np.pi*f*tt) + .5*np.sin(2*np.pi*f*1.5*tt)) * env(n, min(.6, d*.3), min(.8, d*.3)) * .28
# 01 clock ticks
for k in range(6): put(tick(1500 if k % 2 else 1900), .05 + k * .5, 1.3)
put(impact(.5), .1, .5)
put(impact(.35), b["t27"] + .5, .6); put(pop(), b["t4"] + F, .7); put(pop(), b["t1"] + F, .7)
# map zooms
put(whoosh(.8), SC["peta"] + .2, .35); put(whoosh(.8), b["t_jal"], .4); put(impact(.5), b["t_jal"] + .95, .8)
for k in range(2): put(pulse(), b["t_jal"] + 1.1 + k * .4, .6)
put(pop(), SC["ayah"] + 2.3, .5)
for k in range(8): put(tick(1000 + 60 * k), SC["laluan"] + .1 + k * .14, .5)
put(whoosh(.8), SC["laluan"] + 1.1, .35); put(pulse(), SC["laluan"] + 2.35, .9)
# diagram
put(drone(4.3, 58), SC["rajah"], .8); put(whoosh(.9), b["t_cuba"], .5)
for k in range(3): put(tone(880, .1, .002, .08), b["t_gar"] + k * .32, .2)
put(impact(.8), b["t_jgn"] + .1, 1.0)
# news, family (soft low hits only)
put(impact(.7), SC["berita"], .7); put(whoosh(.45), b["t_kena"], .25)
for k in ("t_m1", "t_m2", "t_m3"): put(impact(.7), b[k] + .1, .75)
put(pulse(), SC["maut"] + 4.55, .8)
put(drone(4.4), SC["pancing"], .5); put(drone(4.7, 41), SC["liang"], .6)
# anger build
put(pop(), b["t_jim"], .5); put(impact(.8), b["t_pem"] + .15, 1.0)
put(pop(), b["t_masih"] + F, .5); put(drone(5.5, 55), SC["sempat"] + 2.5, .8); put(pop(), b["t_semp"], .8)
put(impact(.7), b["t_ao"] + .2, .95); put(impact(.8), b["t_so"] + .2, 1.0)
put(impact(.4), b["t_sab"] + .2, .5); put(ding(), b["t_tag"] + F, .7)
pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", pk)

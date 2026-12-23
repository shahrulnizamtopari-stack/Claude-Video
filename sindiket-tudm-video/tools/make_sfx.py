#!/usr/bin/env python3
"""Sound-effects bed for sindiket-tudm-video (assets/sfx.wav, 48 kHz mono). Synth palette from bersatu-video; times from beats.json."""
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
H = lambda k, d=0: b[k] + d + F
# 01 hook
put(pop(), b["t_sin"] - .55 + F, .6); put(whoosh(.3), b["t_sin"] + .3, .4); put(impact(.5), H("t_sin", .6), .8); put(pop(), H("t_kha"), .8); put(pop(), H("t_hari"), .8)
# 02 angka
put(impact(.35), SC["angka"] + .6, .6); put(impact(.6), H("t_besar", .1), .9)
for k in range(15): put(tick(1200 + 50 * k), b["t_dip"] + .3 + k * (b["t_tan"] - b["t_dip"]) / 15, .7)
put(impact(.6), H("t_tan", .2), .8); put(ching(1900), H("t_rm", .6), .9)
for k in range(8): put(tick(1700 + 60 * k), b["t_rm"] + k * .08, .6)
# 03 peta
put(pop(), SC["peta"] + .5 + F, .5); put(pop(), H("t_dua"), .8)
for t in ("t_lab", "t_taw"): put(whoosh(.5), b[t] - .4, .45); put(impact(.3), H(t, .1), .55); put(pop(), H(t, .1), .7)
for k in range(21): put(tick(1300 + 40 * k), b["t_21"] + k * .03 + F, .6)
put(impact(.6), H("t_21"), .8)
# 04 tahan
for k in range(14): put(tick(1000 + 40 * k), SC["tahan"] + .1 + k * .06, .45)
put(impact(.6), H("t_9"), .85); put(pop(), H("t_war"), .8)
# 05 hujah
put(pop(), SC["hujah"] + .1 + F, .6); put(whoosh(.35), b["t_buk"] - .45, .35); put(ding(), H("t_seg", .1), .6)
# 06 mas
for t in (SC["mas"] + .08, SC["mas"] + .3, b["t_jur"] - .1, b["t_tak"] - .1): put(whoosh(.25), t, .25)
put(impact(.25), SC["mas"] + .77, .6); put(pop(), H("t_dit", .2), .7); put(impact(.3), H("t_smas", .3), .7)
# 07 istilah
put(whoosh(.3), H("t_seb", -.75), .3); put(whoosh(.4), b["t_sd"] - .15, .35); put(ding(), H("t_sd", .2), .7); put(pop(), H("t_bab"), .5); put(pop(), H("t_sal"), .8)
# 08 soal
put(impact(.8), H("t_sb"), .95); put(whoosh(.4), b["t_21b"] - .3, .35); put(impact(.3), H("t_21b", .37), .65)
put(whoosh(.25), b["t_ket"] - .1, .3); put(impact(.5), H("t_dib", .07), .85)
# 09 pilih
p = SC["pilih"]
put(pop(), p + .3, .7); put(pop(), p + .7, .7); put(ding(), p + 1.2, .9)
pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", pk)

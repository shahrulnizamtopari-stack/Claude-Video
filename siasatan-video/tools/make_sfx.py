#!/usr/bin/env python3
"""Sound-effects bed for siasatan-video (assets/sfx.wav, 48 kHz mono). Synth palette from bersatu-video; times from beats.json."""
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
# 01 hook
put(pop(), .3 + F, .7); put(whoosh(.45), b["t_diri"] - .9, .25); put(impact(.4), b["t_diri"] + F, .55)
# 02 undi
put(pop(), SC["undi"] + .1 + F, .7); put(pop(), b["t_tumbang"] + F, .9)
for k in range(8): put(tick(1400 + 60 * k), b["t58"] + k * .07 + F, .8)
put(ching(1900), b["t58"] + .6, .7)
for k in range(8): put(tick(1100 + 50 * k), b["t50"] + k * .07 + F, .8)
put(drain(.5), b["t50"] + .55, .45)
# 03 kabinet
put(impact(.7), b["t_seb"] + .24 + F, .9); put(pop(), b["t_seb"] + .24 + F, .6)
# 04 peta: map rise, red fill + pulses, zoom, year countdown, 2014 hit
put(whoosh(.6), SC["peta"], .35)
put(impact(.6), b["t_keg"] + .1 + F, .7)
for k in range(3): put(pulse(), b["t_keg"] + .2 + k * .37, .7)
put(whoosh(.7), b["t_7"] - .15, .35); put(pop(), b["t_okt"] - 1.0 + F, .9)
put(whoosh(.7), b["t_skop"] - .1, .3)
for k in range(10): put(tick(2000 - 70 * k), b["t_skop"] + .1 + k * (b["t_2014"] - b["t_skop"] - .1) / 9 + F, .85)
put(impact(.8), b["t_2014"] + F, .95); put(pop(), b["t_2014"] + .1 + F, .6)
# 05 panglima
for k in range(10): put(tick(900 + 60 * k), SC["panglima"] + .1 + k * .06 + F, .5)
for k in range(5): put(tick(1500 + 120 * k), b["t_15"] + k * max(.12, (b["t_19"] - b["t_15"]) / 5) + F, .9)
put(ching(1700), b["t_19"] + .1, .5)
put(impact(.6), b["t_eis"] + F, .85); put(impact(.3), b["t_eis"] + .35 + .22 + F, .6)
# 06 saksi
put(pop(), b["t_dia"] - .1 + F, .7); put(pop(), b["t_net"] - .1 + F, .8)
put(pop(), b["t_net"] + .5 + F, .7); put(pop(), b["t_net"] + .7 + F, .7); put(pop(), b["t_kete"] - .2 + F, .6)
# 07 likud
put(pop(), SC["likud"] + .1 + F, .6); put(whoosh(.35), b["t_berat"] - .8, .35); put(impact(.35), b["t_berat"] + F, .5)
put(pop(), b["t_itu"] + F, .8)
# 08 tolak
for i in range(3): put(whoosh(.25), SC["tolak"] + .1 + i * .25, .25)
for i in range(3): put(impact(.25), b["t_tolak"] + i * .22 + .2 + F, .6)
put(whoosh(.35), b["t_kb"], .35); put(ding(), b["t_arah"] + .2 + F, .8)
# 09 pilih
put(pop(), SC["pilih"] + .15 + F, .6)
put(whoosh(.35), b["t_netE"] - .3, .35); put(pop(), b["t_netE"] + F, .6)
put(whoosh(.35), b["t_eisE"] - .3, .35); put(pop(), b["t_eisE"] + F, .6)
put(ding(), B["total"] - 3.0, .8)
pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", pk)

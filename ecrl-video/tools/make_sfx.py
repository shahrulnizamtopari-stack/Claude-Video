#!/usr/bin/env python3
"""Sound-effects bed for ecrl-video (assets/sfx.wav, 48 kHz mono). Synth palette from bersatu-video; times from beats.json."""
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
put(impact(.5), .02, .7); put(coins(), .15, .8); put(pop(), b["t_kos"] + F, .8)
# pintu
put(pop(), b["t_dua"] + F, .7); put(buzzer(.45), b["t_pintu1"] + .2, .55)
put(impact(.35), b["t_tak1"] + F, .55); put(impact(.35), b["t_tak1"] + .2 + F, .55); put(impact(.6), b["t_buka1"] + .2 + F, .8)
# peta
put(whoosh(.6), SC["peta"], .3)
dr = max(.6, b["t_henti"] - b["t_pukul"] + .2)
for k in range(8): put(tick(1500 + 70 * k), b["t_pukul"] - .3 + k * dr / 7 + F, .6)
for k in range(9): put(tick(1800 + 40 * k), b["t_pukul"] + .1 + k * .07 + F, .45)
put(pop(), b["t_me32"] + F, .7); put(chime(), b["t_henti"] + .3, .7)
# watak
put(pop(), b["t_beg"] + .2 + F, .5); put(pop(), b["t_diri"] + .2 + F, .7); put(chime(), b["t_pintu2"], .5)
put(pop(), b["t_nom"] + F, .6)
put(buzzer(.75), b["t_takt"] + F, .8); put(pop(), b["t_takt"] + .15 + F, .6)
put(slide(), b["t_lain"], .7); put(pop(), b["t_lain"] + .3 + F, .5); put(pop(), b["t_lain"] + .45 + F, .5)
for k in range(3): put(knock(), b["t_elok"] + .28 + .18 * k + F, .9)
put(slide(.35), b["t_tren"] - .35, .6); put(impact(.3), b["t_tren"] + F, .4)
put(rumble(1.8), b["t_jalan"] - .1, .9); put(whoosh(.9), b["t_jalan"] + .3, .5)
put(impact(.7), b["t_15"] + F, .9)
# jauh
for k in range(3): put(pulse(), b["t_kbv"] + k * .3, .6)
put(pop(), b["t_sejam"] + F, .7); put(rumble(1.4), SC["jauh"] + .3, .4)
# tiket
put(pop(), b["t_beli"] + F, .5); put(pop(), b["t_mata"] + F, .6); put(impact(.6), b["t_takd"] + .22 + F, 1.0)
# mrl
put(pop(), SC["mrl"] + .2 + F, .5); put(ding(), b["t_maaf"] + .1, .5); put(pop(), b["t_makan"] + F, .6); put(pop(), b["t_vip"] - .15 + F, .6)
# balik
put(pop(), b["t_tung"] + .1 + F, .6)
for k in range(6): put(tick(1700 + 60 * k), b["t_1220"] - .1 + k * .08 + F, .6)
put(drain(.9), b["t_lebih3"] - .2, .5); put(impact(.6), b["t_hil"] + .22 + F, .9)
# punca
put(pop(), SC["punca"] + .15 + F, .7); put(pop(), b["t_masih"] + F, .6)
# gagal
for k in range(10): put(tick(1300 + 60 * k), SC["gagal"] + .05 + k * .07 + F, .6)
put(coins(), b["t_bil2"], .6); put(pop(), b["t_asas"] - .3 + F, .5); put(buzzer(.35), b["t_bp"] + .2, .4)
put(impact(.8), b["t_gagal"] + .22 + F, 1.0)
# pilih
put(pop(), SC["pilih"] + .15 + F, .6); put(whoosh(.35), b["t_cukup"] - .3, .35); put(pop(), b["t_cukup"] + F, .6)
put(whoosh(.35), b["t_maafE"], .35); put(pop(), b["t_maafE"] + .3 + F, .6)
put(ding(), B["total"] - 2.2, .8)
pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", pk)

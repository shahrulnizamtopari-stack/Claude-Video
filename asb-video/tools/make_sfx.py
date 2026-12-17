#!/usr/bin/env python3
"""Sound-effects bed for asb-video (assets/sfx.wav, 48 kHz mono). Synth palette from bersatu-video; times from beats.json."""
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
put(impact(.4), .02, .5)
for k in range(8): put(tick(1200 + 50 * k), .15 + k * max(.6, b["t_akhir"] - .3) / 7 + F, .55)
put(impact(.7), b["t_tembus"] + F, .9); put(coins(), b["t_tembus"] + .05, .7); put(impact(.4), b["t_enam"] + .35 + .22 + F, .6)
# lapan
put(pop(), SC["lapan"] + .1 + F, .6)
for k in range(10): put(tick(1700 + 60 * k), b["t_18"] - .1 + k * .07 + F, .5)
put(coins(), b["t_setahun"], .8); put(pop(), b["t_setahun"] + F, .6)
# kerat
put(whoosh(.5), SC["kerat"] + .05, .45); put(slide(.35), b["t_seunit"] - .2, .6); put(pop(), b["t_suku"] + F, .8)
# jumlah
put(pop(), SC["jumlah"] + .05 + F, .5)
for k in range(10): put(tick(1500 + 50 * k), b["t_113"] - .3 + k * .08 + F, .5)
put(ching(1900), b["t_bil"] + .05, .7); put(pop(), b["t_bil"] + F, .5); put(whoosh(.5), b["t_dibayar"], .35); put(pop(), b["t_12"] + F, .6)
# kira
put(pop(), SC["kira"] + .1 + F, .6)
for tin, tv in ((b["t_10"], b["t_600"]), (b["t_50"], b["t_3"])):
    put(whoosh(.3), tin - .1, .3)
    for k in range(6): put(tick(1800 + 60 * k), tv - .05 + k * .08 + F, .5)
    put(ching(2100), tv + .45, .6)
put(whoosh(.3), b["t_3"] + .35, .25); put(coins(), b["t_3"] + .6, .5)
# watak
put(pop(), SC["watak"] + .5 + F, .5); put(pop(), b["t_purata"] - .1 + F, .6)
for k in range(12): put(tick(900 + 40 * k), b["t_bulan"] - .6 + k * .06 + F, .4)
put(whoosh(.7), b["t_duit"], .5); put(coins(), b["t_duit"] + .7, .7)
put(drain(.7), b["t_lewat"], .5); put(pop(), b["t_lewat"] + .1 + F, .6); put(impact(.5), b["t_takp"] + .22 + F, .8)
# banding
put(whoosh(.4), SC["banding"] + .1, .3); put(pop(), b["t_sekitar"] - .2 + F, .5); put(pop(), b["t_je"] - .3 + F, .8)
# beku
for d in range(6): put(tick(1400 - 60 * d), b["t_26"] + d * max(.12, (b["t_31"] - b["t_26"]) / 5) + F, .8)
put(buzzer(.4), b["t_26"] + .05, .35); put(impact(.7), b["t_beku"] + .22 + F, 1.0)
put(pop(), b["t_buka"] + F, .7); put(ding(), b["t_buka"] + .1, .4); put(pop(), b["t_my"] + F, .6)
# share
put(pop(), SC["share"] + .1 + F, .5); put(whoosh(.25), b["t_ada"] + .25, .35); put(pop(), b["t_ada"] + .3 + F, .6)
put(pop(), b["t_share"] - .3 + F, .6); put(ding(), B["total"] - 2.4, .8)
pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", pk)

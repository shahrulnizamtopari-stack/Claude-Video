#!/usr/bin/env python3
"""Sound-effects bed for adab-tren-video (assets/sfx.wav, 48 kHz mono). Synth palette from bersatu-video; times from beats.json."""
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

def boing():
    d = .28; n = int(d * SR); tt = np.arange(n) / SR
    f = 180 + 260 * np.exp(-tt * 9) * (1 + .3 * np.sin(2 * np.pi * 18 * tt))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .003, .2) * .5
def shutter():
    s = lp(noise(.05), 6000) * env(int(.05 * SR), .001, .04); s2 = np.zeros(int(.16 * SR)); s2[:len(s)] += s
    i = int(.09 * SR); s2[i:i + len(s)] += s[:len(s2) - i] * .8
    return s2 * .9
def laugh():
    s = np.zeros(int(.9 * SR))
    for k in range(5):
        c = tone(420 + 30 * (k % 2), .12, .01, .08) * .3; i = int(k * .16 * SR); s[i:i + len(c)] += c
    return s
def send():
    d = .3; n = int(d * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(500 + 1800 * tt / d) / SR) * env(n, .005, .15) * .3
for sid, st in SC.items():
    if st > 0: put(whoosh(), st - .2, 0.45)
# hook
put(impact(.5), .02, .7); put(coins(), .15, .8); put(impact(.4), b["t_bil"] + F, .5); put(pop(), b["t_bina"] + F, .8)
# watak: bounces every .4 s
k = 0
while SC["watak"] + .3 + k * .4 < SC["tiktok"] - .1:
    put(boing(), SC["watak"] + .3 + k * .4, .45 if k % 2 else .3); k += 1
put(impact(.6), b["t_tramp"] + .2 + F, .9); put(shutter(), b["t_rakam"] + F, .8); put(laugh(), b["t_gelak"], .6)
put(send(), b["t_up"] + F, .7); put(pop(), b["t_comel"] + F, .7); put(drain(.8), b["t_tarik"] + .1, .35)
put(impact(.5), b["t_istig"] + .2 + F, .8)
# tiktok
put(pop(), SC["tiktok"] + .4, .5)
for k in range(10): put(tick(1500 + 80 * k), b["t_tik"] - .2 + k * .1 + F, .6)
put(ching(), b["t_tik"] + .8, .6)
for k in range(10): put(pop(), b["t_10"] - .1 + k * .09 + F, .45)
# items
for it in B["beats"]["items"]:
    put(pop(), it["num"] + .25 + F, .5)
    put(impact(.55), it["x"] + .17 + F, .85)
    put(pop(), it["p"] + F, .7)
# item 8 rubbish falls
for k in range(6): put(knock(), B["beats"]["items"][7]["num"] + .6 + k * .07, .6)
# ajar: x -> tick ladder
for k in range(10): put(tone(880 * 2 ** (k / 12), .25, .002, .22) * .3, b["t_ajar"] + k * .1 + .05, .9)
put(pop(), b["t_tunggu"] + F, .6); put(impact(.6), b["t_rajuk"] + .2 + F, .8)
# akhir
put(ding(), b["t_setaraf"] + .05, .6); put(send(), b["t_hantar"] + .1, .7); put(send(), b["t_cuti"] - .1, .7)
put(ding(), B["total"] - 2.2, .8)
pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", pk)

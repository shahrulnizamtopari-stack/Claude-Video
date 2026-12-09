#!/usr/bin/env python3
"""Sound bed (assets/sfx.wav, 48 kHz mono) from assets/sfx_events.json written by tools/build.py.
Every sound sits on a visible action."""
import os, json, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = json.load(open(os.path.join(ROOT, "assets", "sfx_events.json")))
SR = 48000; DUR = E["dur"]; N = int(SR * DUR); out = np.zeros(N); rng = np.random.default_rng(7)
def lp(x, fc):
    a = 1 - np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y
def env(n, att, rel):
    e = np.ones(n); a = int(att * SR); r = int(rel * SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if r: e[-r:] *= np.linspace(1, 0, r) ** 2
    return e
def mix(*sigs):
    n = max(len(x) for x in sigs); o = np.zeros(n)
    for x in sigs: o[:len(x)] += x
    return o
def put(sig, t, g):
    i = int(t * SR); j = min(N, i + len(sig))
    if 0 <= i < N: out[i:j] += g * sig[: j - i]
def tone(f, d, att=.003, rel=None):
    n = int(d * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * f * tt) * env(n, att, rel if rel is not None else d * .8)
def sq(f, d):
    n = int(d * SR); tt = np.arange(n) / SR
    return np.sign(np.sin(2 * np.pi * f * tt)) * env(n, .002, d * .7) * .5
def noise(d): return rng.standard_normal(int(d * SR))
def whoosh(d=.5):
    s = noise(d); tt = np.linspace(0, 1, len(s)); return lp(s, 2400) * np.sin(np.pi * tt) ** 2 * 1.1
def impact(d=.7):
    s = lp(noise(d), 900) * env(int(d * SR), .002, d * .9)
    n2 = int(d * SR); tt2 = np.arange(n2) / SR
    return s * 1.1 + np.sin(2 * np.pi * (75 * np.exp(-tt2 * 4) + 42) * tt2) * env(n2, .002, d * .85)
def slam(): return mix(impact(.45) * .8, lp(noise(.08), 6000) * env(int(.08 * SR), .001, .07) * .6)
def blip(): return mix(sq(1320, .07) * .35, sq(1980, .05) * .2)
def tick(): return sq(1800, .035) * .3
def glitch(d=.16):
    s = noise(d); s = s * (np.sign(np.sin(np.arange(len(s)) / SR * 2 * np.pi * 37)) * .5 + .5)
    return lp(s, 5000) * env(len(s), .001, .05) * .8
def ping(f=880):
    a = tone(f, .6, .002, .55); b = tone(f * 2.01, .35, .002, .3); a[:len(b)] += .4 * b; return a * .45
def star(k): return mix(tone(1046 * (1.26 ** k), .25, .002, .22), .5 * tone(2093 * (1.26 ** k), .18, .002, .16)) * .4
def stamp(): return mix(impact(.5) * 1.1, lp(noise(.05), 3000) * env(int(.05 * SR), .001, .04))
def key(): return mix(lp(noise(.03), 4000) * env(int(.03 * SR), .001, .025) * .9, sq(2600, .015) * .1)
def error(): return (sq(180, .22) + sq(185, .22)) * .35
def unlock(): return (tone(784, .12) + 0) * .4
def chime():
    s = np.zeros(int(.9 * SR))
    for k, f in enumerate([523, 659, 784, 1046]):
        t = tone(f, .6, .003, .5) * .35; i = int(k * .07 * SR); s[i:i+len(t)] += t[:len(s)-i]
    return s
def siren():
    d = 1.6; n = int(d * SR); tt = np.arange(n) / SR
    f = 700 + 250 * np.sign(np.sin(2 * np.pi * 2.5 * tt)); ph = np.cumsum(2 * np.pi * f / SR)
    return np.sign(np.sin(ph)) * env(n, .01, .3) * .18
def count(d=1.0):
    s = np.zeros(int(d * SR))
    for k in range(14):
        u = (k / 13) ** 1.8 * d * .9; t = tick(); i = int(u * SR); s[i:i+len(t)] += t[:len(s)-i]
    return s
def pop(): return mix(tone(600, .08, .002, .07) * .5, tone(1200, .05, .001, .04) * .3)
sk = {}
for kind, t in E["events"]:
    if kind == "whoosh": put(whoosh(), t - .1, .7)
    elif kind == "whoosh_s": put(whoosh(.9), t, .5)
    elif kind == "slam": put(slam(), t + .03, .8)
    elif kind == "impact": put(impact(), t + .03, .9)
    elif kind == "impact_s": put(impact(.4), t + .03, .5)
    elif kind == "blip": put(blip(), t + .03, .8)
    elif kind == "tick": put(tick(), t + .03, .8)
    elif kind == "glitch": put(glitch(), t, .45)
    elif kind == "ping": put(ping(), t + .03, .8)
    elif kind == "star": sk["s"] = sk.get("s", -1) + 1; put(star(sk["s"]), t + .03, .8)
    elif kind == "stamp": put(stamp(), t + .03, 1.0)
    elif kind == "key": put(key(), t + .02, .9)
    elif kind == "fill": put(mix(tone(500, .35, .01, .2) * .25, tone(750, .35, .15, .2) * .2), t, .8)
    elif kind == "error": put(error(), t + .1, .8)
    elif kind == "unlock": put(chime(), t, .7); put(blip(), t, .6)
    elif kind == "chime": put(chime(), t + .03, .9)
    elif kind == "siren": put(siren(), t, .8)
    elif kind == "count": put(count(), t, .9)
    elif kind == "pop": put(pop(), t + .03, .9)
    else: raise SystemExit("unknown sfx " + kind)
out = np.tanh(out * 1.2) * .8
w = wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
print("events", len(E["events"]))

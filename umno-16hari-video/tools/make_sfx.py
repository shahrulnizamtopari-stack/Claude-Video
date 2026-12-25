#!/usr/bin/env python3
"""Sound-effects bed for umno-16hari-video (assets/sfx.wav, 48 kHz mono). Every sound sits on a visible action, in VO time."""
import json, os, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR, DUR = 48000, 60.99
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
    s = lp(s, 2600) - lp(s, 300)
    e = np.sin(np.pi * np.clip(tt / d, 0, 1)) ** 2
    return s * e * 1.4
def pop():
    d = .1; n = int(d * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (620 * np.exp(-tt * 28) + 200) * tt) * env(n, .001, .09) * .7
def tick(f=2100): return tone(f, .035, .001, .03) * .35
def ching(f=1900):
    a = tone(f, .35, .002, .33); b = tone(f * 1.5, .25, .002, .23); a[:len(b)] += .5 * b
    return a * .25
def impact(d=.6):
    s = noise(d); s = lp(s, 800) * env(len(s), .002, d * .9)
    n = int(d * SR); tt = np.arange(n) / SR
    sub = np.sin(2 * np.pi * (75 * np.exp(-tt * 4) + 42) * tt) * env(n, .002, d * .85)
    return s * 1.1 + sub * 1.0
def ding():
    a = tone(1320, .9, .002, .85); b = tone(1980, .6, .002, .55); a[:len(b)] += .4 * b
    return a * .35
def drain(d=.68):
    n = int(d * SR); tt = np.arange(n) / SR
    f = 900 * np.exp(-tt * 2.6) + 120
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .01, .2) * .35
def send():
    d = .22; n = int(d * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (500 + 1400 * tt / d) * tt) * env(n, .005, .12) * .4
F = 0.033  # one frame of anticipation

B = json.load(open(os.path.join(ROOT, "assets", "beats.json"))); W = B["words"]; ST = {a: b for a, b, _ in B["scenes"]}
def T(p, after=0.0):
    ps = p.split()
    for i in range(len(W)):
        if W[i][1] >= after - 1e-6 and all(i + k < len(W) and W[i + k][0].startswith(q) for k, q in enumerate(ps)): return W[i][1]
    raise SystemExit("no phrase " + p)
def boom(d=1.6):   # deep drum for the emotional hits
    n = int(d * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(58 * np.exp(-tt * 3) + 36) / SR) * np.exp(-tt * 2.6) * 1.3 + lp(noise(d), 260) * np.exp(-tt * 7) * .9

# cuts: soft whoosh, quieter into the school / lyric scenes
for sid, st in ST.items():
    if sid == "hook": continue
    put(whoosh(.55 if sid in ("sekolah", "lirik", "junjung") else .38), st - .2, .2 if sid in ("sekolah", "lirik", "junjung") else .42)
# 01 hook: drum on frame 0, clock ticks per day
put(boom(), .02, .95)
for k in range(16): put(tick(1500 if k % 2 else 1900), .25 + k * .235 + F, .8)
put(impact(.4), T("wajar") + F, .6); put(pop(), T("dibiarkan") + F, .8)
# 02 chat
for t in (ST["seen"] + .2, T("whatsapp")): put(send(), t + F, .5)
put(ding(), T("seen") + F, .45); put(pop(), T("balas") + F, .7); put(pop(), T("bila senang") + F, .7)
# 03 titah
put(boom(), T("titah", 8), 1.0); put(boom(1.0), T("titah", 9.2), .7); put(pop(), T("seorang raja") + F, .7)
# 04 quote card
put(impact(.4), ST["kad"] + .12, .5); put(pop(), T("disember") + F, .6); put(whoosh(.35), T("titah baginda") - .15, .35)
put(tick(1700), T("semua menteri") + F, .8); put(ching(1700), T("kekal bertugas") + F, .7); put(pop(), T("kestabilan") + F, .8)
# 05 answer
put(whoosh(.3), T("terima") - .2, .35); put(ding(), T("terima") + F, .4); put(whoosh(.3), T("tapi jawatan") - .15, .35)
put(impact(.5), T("dilepaskan") + .12, .9); put(drain(.5), T("dilepaskan") + .3, .45)
# 06 sixteen days
a, b = T("keputusan parti") + .25, T("januari") + .1
for k in range(16): put(tick(1100 + 60 * k), a + (b - a) * k / 15 + F, .95)
put(pop(), T("9 januari") + F, .8); put(boom(), T("16", 24), 1.0); put(pop(), T("hari", T("16", 24)) + F, .5)
# 07-09 school: nearly silent, one soft hit on JUNJUNG
put(pop(), T("tegak") + F, .4); put(boom(), T("junjung"), .65)
# 10 umno
put(impact(.6), T("umno", 37) + F, .85); put(whoosh(.55), T("mempertahankan") - .05, .4); put(boom(1.2), T("raja", 40.5) - .1, .8)
# 11 argument rows
put(pop(), ST["hujah"] + .2, .6); put(pop(), T("perhimpunan") + F, .6)
# 12 johari
put(ching(1800), T("johari") + F, .5); put(pop(), T("16", 48) + F, .7); put(whoosh(.22), T("hari", 49), .4); put(pop(), T("hari yang") + F, .7); put(boom(1.2), T("kekal", 51), .9)
# 13 others
put(pop(), T("boleh", 52) + F, .8)
for k in range(8): put(tick(900 + 40 * k), T("kenapa") + k * .05, .6)
put(impact(.5), T("yang lain") + F, .8)
# 14 ending
E = W[-1][2]
put(boom(), T("16", 55), .9); put(boom(1.8), T("wajar", 57), 1.0)
for k, d in enumerate((.05, .25, .6)): put(pop(), E + d + F, .7)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", pk)

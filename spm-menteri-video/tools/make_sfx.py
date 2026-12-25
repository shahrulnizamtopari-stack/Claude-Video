#!/usr/bin/env python3
"""Sound-effects bed for spm-menteri-video (assets/sfx.wav, 48 kHz mono). Every sound sits on a visible action, in VO time."""
import json, os, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR, DUR = 48000, 52.03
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

# cuts
SOFT = ("anak", "malaysia")
for sid, st in ST.items():
    if sid == "doa": continue
    put(whoosh(.55 if sid in SOFT else .38), st - .2, .2 if sid in SOFT else .42)
# 01-02 almost silent: one bell on "Doakan", soft pops for the two people
put(ding(), T("doakan") + F, .35); put(pop(), T("calon spm") + F, .45); put(pop(), T("mak dia") + F, .45)
# 03 two trips collide
put(whoosh(.3), T("ulang spm") - .2, .4); put(boom(1.3), T("bertembung"), 1.0); put(impact(.4), T("bertembung") + .04, .5)
# 04 paper stamp
put(pop(), T("tak bocorkan") + F, .7); put(pop(), T("dia yang kena") + F, .8); put(impact(.5), T("duduk") + .1, 1.0)
# 05 desks multiply
a = T("lebih 400") - .15
for k in range(22): put(tick(900 + 55 * k), a + 1.25 * (k / 21) ** .7 + F, .75)
put(boom(1.2), T("calon", 15), .75)
# 06 podcast
put(pop(), ST["podcast"] + .15, .5); put(pop(), T("menteri pendidikan", 18) + F, .5); put(impact(.45), T("letak jawatan", 20) + F, .7)
# 07 choice
put(whoosh(.3), ST["pilih"] + .25, .35); put(tick(1200), T("mungkin") + F, .7); put(whoosh(.3), T("dia pilih") - .15, .35); put(ding(), T("betulkan") + F, .7)
# 08 apology
put(pop(), ST["maaf"] + .15, .35)
# 09 cctv: beep, screens die one by one
put(ching(2000), T("cctv") + F, .6)
for k in range(4): put(drain(.28), T("budaya") + .35 + k * .2, .5); put(tick(500), T("budaya") + .35 + k * .2, .8)
put(boom(1.3), T("tak ada", 32), 1.0)
# 10 two stamps
for t in (T("letak jawatan", 36), T("letak jawatan", 39.9)): put(impact(.45), t + .13, 1.0)
put(whoosh(.3), T("di korea") - .1, .35)
# 11 empty hall
put(boom(1.8), T("budak"), .4); put(boom(1.6), T("11 januari"), 1.0)
# 12 ending
put(pop(), T("jawab", 44.9) + F, .6); put(impact(.4), T("jujur") + F, .6)
put(pop(), T("menteri patut") + F, .5); put(pop(), T("kekal") + F, .8); put(pop(), T("letak jawatan", 48) + F, .8); put(ding(), W[-1][2] + .15, .7)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", pk)

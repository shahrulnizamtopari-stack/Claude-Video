#!/usr/bin/env python3
"""Sound bed for siber-dunia-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
assets/story.js (VO time)."""
import os, re, json, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
js = open(os.path.join(ROOT, "assets", "story.js")).read()
def obj(name):
    o = re.search(r"export const " + name + r" = (\{.*?\});", js, re.S).group(1)
    return {k: float(v) for k, v in re.findall(r"(\w+):\s*([\d.]+)", o)}
K = obj("K")
S = [float(x) for x in re.search(r"export const S = \[(.*?)\]", js).group(1).split(",")]
DUR = float(re.search(r"DURATION = ([\d.]+)", js).group(1))
SR = 48000; N = int(SR * DUR); out = np.zeros(N); rng = np.random.default_rng(3)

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
def whoosh(d=1.2):
    s = noise(d); n = len(s); tt = np.linspace(0, 1, n)
    s = lp(s, 1800) * np.sin(np.pi * tt) ** 2
    return s * 0.9
def impact(d=.6):
    s = lp(noise(d), 900) * env(int(d * SR), .002, d * .9)
    n2 = int(d * SR); tt2 = np.arange(n2) / SR
    sub = np.sin(2 * np.pi * (70 * np.exp(-tt2 * 4) + 42) * tt2) * env(n2, .002, d * .85)
    return s * 1.1 + sub
def ping(f=880):
    a = tone(f, .5, .002, .45); b = tone(f * 2.01, .3, .002, .28); a[:len(b)] += .4 * b
    return a * 0.4
def pop():
    d = .09; n2 = int(d * SR); tt2 = np.arange(n2) / SR
    return np.sin(2 * np.pi * (520 * np.exp(-tt2 * 30) + 180) * tt2) * env(n2, .001, .08) * .6
def tick(): return tone(2400, .025, .001, .02) * .25



n = N; tt = np.arange(n) / SR
drone = sum(np.sin(2 * np.pi * f * tt + k) / k for k, f in enumerate([46, 92, 138, 184], 1))
drone *= (0.6 + 0.4 * np.sin(2 * np.pi * tt / 6)) * env(n, 1.0, 2.5)
put(drone * 0.035, 0, 1)
def sub(t, g=0.8):
    n2 = int(SR); t2 = np.arange(n2) / SR
    put(np.sin(2 * np.pi * (110 * np.exp(-t2 * 3) + 38) * t2) * np.exp(-t2 * 2.4), t, g)
def glitch(t, d=0.3, g=0.5):
    n2 = int(d * SR); x = np.sign(np.sin(2 * np.pi * 180 * np.arange(n2) / SR)) * (rng.random(n2) > 0.4) * env(n2, .002, d * .5)
    put(x * 0.4 + noise(d) * 0.15, t, g)
def lockclick(t, g=0.8):
    put(tone(1900, .03, .001, .025) * .7, t, g); put(tone(900, .05, .001, .045) * .5, t, g)
def beep(t, f=1200, g=0.35): put(tone(f, .09, .003, .06), t, g)
def ticks(a, d, n):
    for i in range(n): put(tick(), a + d * (1 - (1 - i / n) ** 2), 1)

def riser(t_end, d=0.9, g=0.35):
    n = int(d * SR); tt = np.linspace(0, 1, n)
    put(np.sin(2 * np.pi * (300 + 1800 * tt ** 2) * np.arange(n) / SR) * tt ** 2 * 0.5 + lp(noise(d), 3000) * tt ** 3, t_end - d, g)
def bass_hit(t, g=0.7):
    n2 = int(0.6 * SR); t2 = np.arange(n2) / SR
    put(np.sin(2 * np.pi * (90 * np.exp(-t2 * 6) + 45) * t2) * np.exp(-t2 * 5), t, g)
def typing(a, b, g=0.35):
    t = a; i = 0
    while t < b:
        put(tone(2600 + 300 * (i % 3), .012, .001, .01) * .6 + 0, t, g); put(lp(noise(.02), 2500) * env(int(.02 * SR), .001, .015) * .5, t, g)
        t += 0.055 + 0.03 * ((i * 7) % 3) / 3; i += 1

def heart(t, g=0.9):
    for o, a in ((0, 1), (0.17, 0.65)): put(np.sin(2 * np.pi * (62 * np.exp(-np.arange(int(.3 * SR)) / SR * 10) + 40) * np.arange(int(.3 * SR)) / SR) * np.exp(-np.arange(int(.3 * SR)) / SR * 12), t + o, g * a)
def powerdown(t, d=1.0, g=0.5):
    n = int(d * SR); u = np.linspace(0, 1, n); f = 420 * (1 - u) ** 2 + 35; put(np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 - u) ** 0.7 * 0.8, t, g)
def coin(t, g=0.25): put(tone(2100, .2, .001, .19) + .6 * tone(3150, .2, .001, .19), t, g)
def crack(t, g=0.7):
    put(noise(.05) * env(int(.05 * SR), .0005, .045), t, g)
    for i in range(16): put(noise(.02) * env(int(.02 * SR), .0005, .018), t + 0.03 + 0.8 * (rng.random() ** 1.6), g * (0.25 + 0.4 * rng.random()))
# whoosh on every shot change
for t in S[1:]: put(whoosh(.5), t - 0.25, 0.4)
# hook: phone buzz, loading ticks, fail, ATM, hospital power-down, bullet
put(impact(.7), 0.0, 0.8); glitch(0, .35, .5)
for a in (0.05, 0.62): put(np.sign(np.sin(2 * np.pi * 150 * np.arange(int(.38 * SR)) / SR)) * env(int(.38 * SR), .01, .08) * .16, a, 1)
for a in (0.1, 0.3, 0.75, 0.95): beep(a, 1760, .3)
ticks(1.9, 1.35, 12)
for k in ("tak1", "tak2"): put(impact(.6), K[k], .8); glitch(K[k], .25, .5); beep(K[k] + .12, 420, .5); beep(K[k] + .3, 420, .5)
put(pop(), S[3], .6); powerdown(K["batal0"] - .4, 1.3, .55)
for i in range(12): lockclick(K["batal0"] - .45 + i * .11, .35)
riser(K["peluru"], 1.6, .35); put(whoosh(1.6), S[4], .5); bass_hit(K["peluru"], .7); put(impact(.8), K["lepas"], .9); sub(K["lepas"], .8); typing(K["lepas"] + .05, K["lepas"] + .8, .4)
# world: eight hits
for i in range(8): put(whoosh(.35), S[5] + .2 + i * .16, .25); put(ping(900 + 60 * i), S[5] + .95 + i * .16, .35); put(impact(.25), S[5] + .95 + i * .16, .3)
bass_hit(K["seluruh"], .7)
# country dives: impact as the red spreads + pin
for t, p in ((K["portugal"] + .35, K["portugal"] + .55), (K["perancis"] + .35, K["kerugian"] + .1), (K["sepanyol"] + .3, S[10] + .9), (K["poland"] + .5, S[11] + 1.2), (K["australia"] + .9, S[12] + 1.35), (K["amerika"] + .8, 0), (K["singapura"] + .9, S[16] + 1.3)):
    put(impact(.7), t, .7); sub(t, .5)
    if p: put(pop(), p, .7); put(ping(1320), p + .2, .25)
put(pop(), S[7] + .1, .6)
for k in ("aplikasi", "laman"): lockclick(K[k], .9); beep(K[k], 420, .5)
bass_hit(K["terbesar"], .5); ticks(K["serangan"] - .4, .6, 12); put(impact(.7), K["serangan"], .8); glitch(K["serangan"], .2, .5)
riser(K["n220"], 1.0, .35); ticks(K["anggar"], 1.7, 26); bass_hit(K["n220"] + .3, .9)
for i in range(16): coin(K["anggar"] + .1 + i * .17)
n2 = int(2.6 * SR); u = np.linspace(0, 1, n2); put(lp(noise(2.6), 700) * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 7 * u * 2.6))) * np.sin(np.pi * u), S[10] + 1.0, .5)
for k in ("curi1", "curi2", "curi3"): glitch(K[k], .16, .5); put(impact(.45), K[k], .65)
for i in range(9): put(ping(700 + 50 * i), S[11] + 1.0 + i * .09, .15)
powerdown(K["curi2"], .6, .3); put(pop(), K["axpo"] + .35, .5)
glitch(K["auspost"] - .8, .12, .4); ticks(K["tawar"] + .2, .7, 16); put(impact(.6), K["jual"], .95); bass_hit(K["jual"], .7); put(pop(), K["jual"] + .35, .5); typing(S[13] + .05, K["tawar"] + .2, .35)
glitch(K["insurans"], .12, .4)
for t in (K["dua"], K["dua"] + .35): put(impact(.45), t, .65); put(pop(), t, .6)
glitch(K["dedah"] - .1, .14, .4)
ticks(K["n17"], 1.3, 24); bass_hit(K["juta"], .8)
for i in range(6): put(whoosh(1.1), S[17] + .3 + i * .22, .16)
for i in range(12): put(pop(), K["changi"] - .1 + i * .07, .35)
# scary: heartbeat only, then the dive to Paris with a lock-on
for t in (S[18] + .05, S[18] + .85, S[18] + 1.6): heart(t, 1.2)
for i in range(6): beep(S[18] + .12 + i * .33, 990, .16)
d = K["swasta"] - S[19]; a = 0.0; i = 0
while a < d: beep(S[19] + a, 1500, .3); a += .28 * (1 - .75 * a / d); i += 1
riser(K["swasta"], 1.5, .35); put(impact(.9), K["swasta"], 1.0); sub(K["swasta"], .9)
ticks(K["batal"] - .2, 1.9, 40); powerdown(K["batal"], 1.6, .45); glitch(K["batal"], .15, .5); bass_hit(K["siber2"] - .1, .9); put(pop(), K["bedah"] + .2, .5)
# us
for o in (.6, 1.3, 2.0, 2.6): put(whoosh(.3), S[21] + o, .3); put(tick(), S[21] + o + .35, 1.2)
riser(K["esok2"], 1.0, .35); put(impact(.8), K["esok2"], .8); sub(K["esok2"], .7); put(pop(), K["esok2"] + .35, .5)
for i in range(10):
    t = S[23] + .1 + i * .8
    if t < K["lumpuh"] - .1: beep(t, 940, .28); heart(t, .45)
put(impact(.9), K["lumpuh"], .9); powerdown(K["lumpuh"], .8, .7); glitch(K["lumpuh"], .4, .6)
riser(K["rapuh"], 1.8, .4); put(impact(1.0), K["rapuh"], 1.0); sub(K["rapuh"], .9); crack(K["rapuh"], .9); crack(K["rapuh"] + .25, .6)
put(pop(), S[27] + .6, .6); put(pop(), S[27] + 1.0, .7); put(pop(), S[27] + 1.85, 1.0); put(ping(990), S[27] + 1.9, .45)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)

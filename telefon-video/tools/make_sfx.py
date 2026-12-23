#!/usr/bin/env python3
"""Sound bed for telefon-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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

def slamhit(t, g=0.9): put(impact(.8), t, g); sub(t, g * .75); glitch(t, 0.22, 0.45)
def swish(t, g=0.45): put(whoosh(.55), t, g)
def ring(t, d=.55, g=.5):
    n2 = int(d * SR); t2 = np.arange(n2) / SR
    put((np.sin(2 * np.pi * 440 * t2) + np.sin(2 * np.pi * 480 * t2)) * .3 * (.6 + .4 * np.sign(np.sin(2 * np.pi * 20 * t2))) * env(n2, .01, .06), t, g)
def siren(a, b, g=.3):
    n2 = int((b - a) * SR); t2 = np.arange(n2) / SR; f = 760 + 260 * np.sin(2 * np.pi * 1.1 * t2 - 1.2)
    put(lp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 1500) * .4 * np.sin(np.pi * np.linspace(0, 1, n2)) ** .7, a, g)
def clang(t, g=.6):
    for f, k in ((310, 1), (742, .7), (1187, .5), (1960, .35), (2873, .2)): put(tone(f, 1.1, .001, 1.05) * k * .45, t, g)
def heart(t, g=.8):
    for o, k in ((0, 1), (.17, .6)): put(tone(52, .22, .004, .2) * k, t + o, g)
def rumble(a, b, g=.5): put(lp(noise(b - a), 260) * 2.2 * np.linspace(.2, 1, int((b - a) * SR)) ** 2, a, g)
def creak(a, b, g=.4):
    n2 = int((b - a) * SR); t2 = np.arange(n2) / SR; f = 95 + 40 * np.sin(2 * np.pi * .9 * t2) + 12 * np.sin(2 * np.pi * 7 * t2)
    put(lp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (.4 + .6 * rng.random(n2)), 900) * np.sin(np.pi * np.linspace(0, 1, n2)), a, g)
def rewind(a, d=.5, g=.5):
    n2 = int(d * SR); t2 = np.linspace(0, 1, n2); put(np.sin(2 * np.pi * np.cumsum(1800 - 1500 * t2 + 300 * np.sin(2 * np.pi * 22 * t2)) / SR) * .4 * (1 - t2) + lp(noise(d), 4000) * .3, a, g)
def buzzph(t, d=.6, g=.5):
    n2 = int(d * SR); t2 = np.arange(n2) / SR
    put(lp(np.sign(np.sin(2 * np.pi * 150 * t2)), 700) * (.7 + .3 * np.sin(2 * np.pi * 28 * t2)) * np.sin(np.pi * np.linspace(0, 1, n2)) ** .4 * .6, t, g)
def call(t, g=1.0): buzzph(t, .6, .5 * g); ring(t, .55, .55 * g)
# hook: phone rings three times
put(impact(.5), .01, .9); call(.02, 1.1); call(.84); call(1.66, .8); slamhit(K["kali"] - .5, .8)
put(whoosh(1.0), S[1] - .2, .7); riser(K["kerusi"], .4, .3); slamhit(K["kerusi"], .8); bass_hit(K["tpm"], .9)
# not a rumour, his own words
for i in range(3): put(pop(), S[2] + .04 + i * .07, .6)
slamhit(K["bukan"], 1.0); swish(S[3], .45); put(pop(), S[3] + .3, .6); swish(K["sendiri"], .35); bass_hit(K["dedah"], .8)
swish(S[4], .45); put(pop(), S[4] + .55, .6); riser(K["masalah"], .7, .4); slamhit(K["masalah"], 1.1); glitch(K["masalah"], .35, .7)
swish(S[5], .4); put(whoosh(.8), K["lantik"] - .2, .9); slamhit(K["lantik"] + .15, .8); put(ping(660), K["ganti"], .45)
# call after call
for i, c in enumerate((K["setiap"] - .1, K["setiap"] + .42, K["bunyi"] - .1)): call(c + .05, .9); put(pop(), c + .1, .7)
put(pop(), K["bunyi"] + .12, .6); buzzph(K["tanya"] + .1, .5, .4); bass_hit(K["sama"], .8)
for i in range(3): put(pop(), S[7] + .04 + i * .2, .9); put(ping(520 + 110 * i), S[7] + .05 + i * .2, .4)
swish(S[8], .4); heart(S[8] + .25, .8); heart(S[8] + .95, .8); riser(K["belum"], .8, .45); slamhit(K["belum"], 1.2)
# three days
for i in (9, 10, 11): put(impact(.45), S[i] + .06, .8); lockclick(S[i] + .1, 1.0)
slamhit(K["tetap"], .8); put(ping(880), K["tetap"] + .05, .4); put(whoosh(.8), S[10], .6); sub(K["tak"], 1.0); bass_hit(K["tak"], .8)
riser(K["tolak"], .6, .4); slamhit(K["tolak"], 1.2); put(whoosh(.8), K["tolak"], .8)
put(noise(.3) * env(int(.3 * SR), .02, .26) * .3, S[12] + .05, .5); put(noise(.35) * env(int(.35 * SR), .05, .28) * .25, K["letak"] - .4, .6); put(impact(.35), K["letak"], 1.0); lockclick(K["letak"] + .02, .9); put(pop(), K["menteri"] - .08, .7)
# one side only
creak(K["ingat"], K["pihak"], .5); clang(K["pihak"], .35); bass_hit(K["pihak"], .8); swish(S[14], .4)
for i in range(3): put(pop(), S[14] + .4 + i * .15, .5); heart(S[14] + .9 + i * .85, .6)
swish(S[15], .45); put(impact(.45), K["anwar"], 1.0); put(ping(660), K["anwar"], .5); put(impact(.45), K["zahid2"], 1.0); put(ping(880), K["zahid2"], .5)
put(whoosh(1.2), S[16], .5); bass_hit(S[16] + .3, .9); put(pop(), K["komen"], .8); swish(S[16] + .9, .4); lockclick(S[16] + 2.15, 1.0); put(ping(990), S[16] + 2.2, .45)
for t in S[1:]: put(whoosh(.5), t - .25, .35)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)

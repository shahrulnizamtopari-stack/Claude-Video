#!/usr/bin/env python3
"""Sound bed for carnarvon-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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
# hook: van, cell door slams, charge, quiet, then the question with an iron bar
put(impact(.6), .02, .8); put(whoosh(.9), 0, .8); bass_hit(K["penjara0"], .9); riser(S[1] + .1, .5, .35); slamhit(S[1] + .12, .9); clang(S[1] + .12, .9); put(pop(), S[1] + .3, .6)
slamhit(K["didakwa"], .8); bass_hit(K["bapa"], 1.0); put(pop(), K["didakwa"] + .3, .6)
for i in range(4): heart(S[3] + .1 + i * .72)
put(ping(520), K["soalan"], .5); put(whoosh(.8), K["mana"] - .5, .6); clang(K["batang"] + .02, 1.0); riser(K["tu"], .55, .35); bass_hit(K["tu"], 1.0)
# the evening
put(whoosh(1.2), S[4] - .05, .8); put(impact(.5), S[4] + 1.05, .8); put(ping(990), S[4] + 1.1, .45); put(pop(), K["dis15"], .5); put(impact(.35), S[5] + .05, .6); lockclick(S[5] + .06, .7); put(pop(), 11.66, .6)
swish(S[6], .5); put(ping(660), K["cari"], .4); put(whoosh(.7), K["alih"] - .15, .7); clang(K["alih"] + .42, .45)
put(pop(), S[7] + .05, .8); put(pop(), K["jawab"], .8); rumble(K["tengkar"] - .4, S[8], .8); bass_hit(K["tengkar"], .9)
for i in range(8): put(impact(.16), K["lari"] + i * .16, .32)
put(impact(.4), K["lari"] - .05, .7); put(pop(), K["jiran"] - .15, .6)
ring(S[9] + .1); ring(S[9] + .8); put(pop(), K["telefon"], .5)
siren(S[10] - .5, S[11] + .7, .5); put(whoosh(.8), S[10] - .1, .6); bass_hit(K["sampai"], .8)
put(impact(.7), S[11] + .05, .6)
for i in range(3): heart(S[11] + .7 + i * .8, .7)
sub(K["meninggal"], 1.0); put(ping(392), K["meninggal"], .4)
# suspect
put(whoosh(.8), S[12] - .1, .7); lockclick(K["tahan"] + .05, 1.0); lockclick(K["tahan"] + .1, .9); slamhit(K["tahan"] + .06, .75); put(impact(.35), S[13] + .15, .5); swish(S[13] + .6, .35)
for i in range(3): put(impact(.3), K["tiga"] - .1 + i * .22, .6); put(ping(520 + 130 * i), K["tiga"] - .1 + i * .22, .45)
# court
put(whoosh(1.0), S[14] - .1, .7); slamhit(K["didakwa2"], .85); put(pop(), K["didakwa2"] + .25, .6)
riser(K["mati"], .9, .35); slamhit(K["mati"], 1.1); put(impact(.4), K["mati"] + .02, 1.0); put(pop(), S[16] + .05, .6); ticks(S[16] + .1, .6, 14); bass_hit(K["n30"], .7); ticks(K["n40"] - .3, .4, 10); bass_hit(K["n40"], .8); put(pop(), K["n40"] - .1, .5)
put(ping(740), S[17] + .1, .4); bass_hit(K["belum"], .7); riser(K["belum2"], .6, .3); slamhit(K["belum2"] + .1, 1.0)
# question
rumble(K["bebas"] - .9, K["bebas"] + .3, .6); clang(K["bebas"] + .25, .6); riser(K["pantau"], .6, .35); slamhit(K["pantau"], .8)
for i in range(3): put(pop(), S[19] + .08 + i * .1, .5)
for i, k in enumerate("abc"): put(impact(.4), K[k], .7); put(ping(520 + 130 * i), K[k], .5)
put(whoosh(1.2), S[20], .5); bass_hit(S[20] + .4, .8); put(pop(), K["komen"], .8); lockclick(K["komen"] + 1.1, 1.0); put(ping(990), K["komen"] + 1.15, .45)
for t in S[1:]: put(whoosh(.5), t - .25, .35)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)

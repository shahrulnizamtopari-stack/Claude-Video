#!/usr/bin/env python3
"""Sound bed for umno-keluar-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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

# hook
put(whoosh(1.4), 0.0, 0.7); put(impact(.5), K["politik"], 0.6); sub(K["politik"], 0.6); riser(K["kecoh"], 0.8, 0.35)
for k in ("kecoh", "umno", "tak", "tarik", "belum"): put(impact(.8), K[k], 0.9); sub(K[k], 0.7); glitch(K[k], 0.22, 0.45)
put(impact(.5), K["tak"] + .2, 0.7)
# leaving
put(whoosh(1.1), S[3], 0.5); put(pop(), S[3] + 0.8, 0.7); put(ping(990), K["dis21"], 0.4)
for i in range(6): beep(K["panggil"] + (i // 2) * 0.45 + (i % 2) * 0.13, 880 if i % 2 else 700, 0.4)
put(pop(), K["pemimpin"] - .1, 0.7); put(pop(), K["ganti"], 0.7)
put(whoosh(.7), K["langgar"], 0.4); put(impact(.6), K["nafi"] - .1, 0.8)
for k, n in (("lapan", 8), ("lima", 5)):
    for i in range(n): lockclick(K[k] + i * 0.09, 0.6)
# reply
put(whoosh(.5), K["letak"] - .1, 0.6); put(impact(.4), K["letak"] + .25, 0.5); put(whoosh(.6), K["khaled"] - .3, 0.45); put(pop(), K["khaled"], 0.8); put(pop(), K["juga"], 0.7)
for z in (K["tolak"], K["tolak"] + .28, K["tolak"] + .56, K["termasuk"] + .3): put(impact(.4), z + .14, 0.75); lockclick(z + .14, 0.6)
put(pop(), K["johan"] - .1, 0.7); put(ping(880), K["hadir"], 0.4); put(pop(), K["khaled2"], 0.5); put(impact(.5), K["tidak"] + .15, 0.8)
# seats
riser(K["belum"], 0.7, 0.35)
for i in range(30): put(tick(), S[14] + i * .025, 1)
for i in range(30): put(pop() * .5, K["n30"] + i * .015, 0.3)
bass_hit(K["n30"], 0.9); ticks(K["n126"] - .7, 1.2, 40); bass_hit(K["n126"] + .5, 0.8); put(ping(1100), K["cukup"], 0.5); put(impact(.5), K["hilang"], 0.6)
put(whoosh(1.2), S[16], 0.5); put(impact(.5), K["sarawak"], 0.6); ticks(K["n23"] - .3, 0.7, 16); put(pop(), S[16] + 1.3, 0.5)
for i in range(23): put(tone(420 - i * 8, .05, .002, .04), K["gps"] + i * .025, 0.25)
bass_hit(K["n103"], 0.9); put(impact(.6), K["takcukup"], 0.8); put(whoosh(.6), K["terus"] - .3, 0.4); put(whoosh(.6), K["bubar"], 0.4)
# next
put(impact(.5), K["siapa"], 0.6); put(ping(600), K["siapa"] + .1, 0.4); put(pop(), S[21] + .6, 0.7); put(pop(), K["sebab"], 0.7)
put(whoosh(1.2), S[22], 0.5); put(impact(.7), K["atau"], 0.8); sub(K["atau"], 0.6); put(pop(), K["komen"], 0.8); lockclick(K["komen"] + 1.3, 1.0); put(ping(990), K["komen"] + 1.35, 0.4)
for t in S[1:]: put(whoosh(.5), t - 0.25, 0.35)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)

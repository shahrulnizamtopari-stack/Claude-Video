#!/usr/bin/env python3
"""Sound bed for atap-bocor-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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

# hook: hammer, strike-through, crack, drops
def drip(t, g=0.5):
    n2 = int(.14 * SR); t2 = np.arange(n2) / SR
    put(np.sin(2 * np.pi * (700 * t2 + 3800 * t2 ** 2)) * np.exp(-t2 * 28), t, g)
def crack(t, g=0.7):
    for i in range(7): put(lp(noise(.05), 5000) * env(int(.05 * SR), .001, .045), t + i * .035 + .01 * rng.random(), g * (1 - i * .09))
put(whoosh(1.0), 0.0, 0.7); put(impact(.6), K["tebuk"] + .15, 0.9); sub(K["tebuk"] + .15, 0.6); put(whoosh(.35), K["atap"] - .05, 0.6); lockclick(K["atap"] + .2, 0.6)
riser(K["bocor"], 0.6, 0.4); crack(K["bocor"], 0.8); put(impact(.8), K["bocor"], 0.8); sub(K["bocor"], 0.8); glitch(K["bocor"], 0.22, 0.4)
drip(K["bocor"] + .35); drip(K["bocor"] + .52, .35)
# who / where
put(pop(), K["presiden"], 0.7); put(impact(.5), K["hadi"], 0.7); glitch(K["hadi"], .2, .35)
put(whoosh(1.1), S[2], 0.5); put(ping(990), S[2] + .7, 0.5); put(pop(), K["ditanya"] - .1, 0.7); put(whoosh(.5), K["kemelut"], 0.35)
put(whoosh(1.3), S[3], 0.6); put(pop(), K["zahid"] - .2, 0.6); put(ping(1100), K["kajang"], 0.6)
put(impact(.6), K["sokong"] + .14, 0.8); lockclick(K["sokong"] + .14, 0.7); put(pop(), K["keluar"], 0.8); glitch(K["keluar"], .2, .35); bass_hit(K["keluar"], .6)
for i in range(4): put(whoosh(.35), S[5] + .25 + i * .62, 0.35); lockclick(S[5] + .78 + i * .62, 0.5)
riser(K["segera"], 0.8, 0.35); put(impact(.7), K["segera"] + .15, 0.9); bass_hit(K["segera"] + .15, .8); glitch(K["segera"], .2, .4)
# claims
put(pop(), S[6] + .1, 0.6); put(impact(.6), K["demokratik"], 0.8); glitch(K["demokratik"], .22, .4); put(whoosh(.6), K["demokratik"], .35)
for k in ("kabinet", "glc"): lockclick(K[k], 0.9); put(pop(), K[k], 0.7)
riser(K["kekal"], 0.8, 0.35); put(impact(.8), K["kekal"] + .15, 0.95); sub(K["kekal"] + .15, 0.7); glitch(K["kekal"], .22, .4)
# coalition
put(whoosh(.4), S[8] + .1, 0.4); put(impact(.5), K["muafakat"] + .15, 0.7); put(pop(), K["muafakat"] + .3, 0.6)
ticks(S[9] + .2, 1.2, 28); put(impact(.6), K["belum"], 0.75); put(whoosh(.7), K["belum"] + .2, .35)
for i in range(27): put(pop() * .5, K["luas"] - .3 + i * .07, 0.3)
put(ping(880), K["semua"], 0.5)
# government
put(pop(), S[11] + .1, 0.6); put(impact(.6), K["tegas"], 0.8)
ticks(S[12] + .2, 0.9, 40); bass_hit(K["majoriti"] + .3, 0.9); put(ping(1100), K["majoriti"] + .3, .45); put(pop(), K["sampai"], 0.8)
# question
put(whoosh(1.2), S[13], 0.5); put(impact(.7), K["awal"] - .5, 0.8); sub(K["awal"] - .5, 0.6); put(pop(), K["kan"], 0.8); put(pop(), K["kan"] + .3, 0.6); lockclick(K["kan"] + 1.5, 1.0); put(ping(990), K["kan"] + 1.55, 0.4)
for i in range(7): drip(S[13] + .6 + i * .75, .3)
for t in S[1:]: put(whoosh(.5), t - 0.25, 0.35)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)

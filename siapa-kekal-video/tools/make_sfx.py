#!/usr/bin/env python3
"""Sound bed for siapa-kekal-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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
# hook: Zahid flies in, stamp on "letak jawatan", hard cut to Anwar, chair spins in
put(impact(.6), 0.02, 0.7); put(whoosh(.9), 0.0, 0.8); riser(K["letak"], 0.7, 0.35); slamhit(K["letak"]); slamhit(S[1], 0.75); riser(K["masih"], 0.7, 0.3); slamhit(K["masih"], 0.8)
put(whoosh(1.0), S[2] - .1, 0.7); put(impact(.5), K["siapa"] + .1, 0.8); put(ping(520), K["siapa"] + .12, 0.5); riser(K["keputusan"], 0.8, 0.3); bass_hit(K["keputusan"], 0.9)
# 21 Dec
put(whoosh(1.1), S[3] - .1, 0.6); put(pop(), S[3] + .65, 0.8); put(ping(990), K["dis21"], 0.45); swish(S[4], 0.5); bass_hit(K["umum"], 0.8); put(pop(), K["umum"] - .08, 0.6)
for k, n in (("menteri", 8), ("timbalan", 5)):
    for i in range(n): lockclick(K[k] + i * 0.07, 0.65)
for i in range(13): put(pop(), S[6] + .12 + i * .025, 0.3)
riser(K["serentak"], 0.7, 0.4); slamhit(K["serentak"], 1.0); put(whoosh(1.0), K["serentak"], 0.8)
swish(K["khaled"] - .15, 0.5); put(pop(), K["khaled"], 0.8); swish(K["ganti"] - .15, 0.4); put(impact(.4), K["ganti"], 0.5); put(pop(), K["tpm"], 0.8)
put(ping(700), S[8] + .1, 0.4); slamhit(K["hadir"] + .29, 0.95)
# 22 Dec
put(whoosh(.7), K["esok"] - .05, 0.8); put(impact(.4), K["esok"] + .4, 0.7); riser(K["muncul"], 0.7, 0.35); bass_hit(K["muncul"], 0.9)
put(pop(), S[10] + .05, 0.7); put(pop(), S[10] + .33, 0.7); slamhit(K["tanda"], 0.85)
for i in range(4): lockclick(K["sebahagian"] + i * .14, 0.75)
bass_hit(K["sebahagian"], 0.7); swish(S[12] + .5, 0.5); put(ping(660), K["agong"] - .2, 0.5); put(impact(.4), K["agong"] - .2, 0.5)
for i in range(3): put(impact(.35), K["terus"] + i * .16, 0.6); put(ping(520 + 130 * i), K["terus"] + i * .16, 0.45)
put(pop(), K["khidmat"], 0.6)
put(whoosh(1.0), S[14] - .05, 0.7); bass_hit(K["tunggu"], 0.7); put(impact(.5), K["surat"] + .14, 0.9); lockclick(K["surat"] + .14, 0.7)
for i in range(12): put(tick(), S[15] + .08 + i * .025, 1.4)
slamhit(K["tangguh"] + .04, 0.9); swish(K["keputusan2"] - .1, 0.45); typing(K["keputusan2"] + .3, K["keputusan2"] + .95, 0.35)
# mystery: scanner sweeps, heartbeat
for i in range(3): put(pop(), S[16] + .08 + i * .12, 0.6)
for i in range(5): put(whoosh(.6) * .8, S[16] + .4 + i * .6, 0.4); beep(S[16] + .55 + i * .6, 640, 0.3)
riser(K["misteri"], 0.9, 0.4); slamhit(K["misteri"] - .08, 0.9)
# questions
put(whoosh(1.1), S[17] - .1, 0.6); put(whoosh(.7), K["mahu"] - .15, 0.5); bass_hit(K["mahu"], 0.9)
swish(S[18], 0.5); bass_hit(K["parti"], 0.8); swish(S[18] + .5, 0.4); put(impact(.4), K["keluar"], 0.5)
put(whoosh(1.0), S[19] - .05, 0.5)
for i in range(12): put(ping(700 + 40 * i), S[19] + .55 + i * .07, 0.18)
for i in range(9): put(pop(), K["rakyat"] - .88 + i * .05, 0.35)
put(impact(.5), K["anwar3"] - .1, 0.8); riser(K["kerusi"], 0.65, 0.45); slamhit(K["kerusi"], 1.1)
put(whoosh(1.2), S[22], 0.5); bass_hit(S[22] + .6, 0.8); put(pop(), K["komen"], 0.8); put(pop(), K["komen"] + .25, 0.7); lockclick(K["komen"] + 1.15, 1.0); put(ping(990), K["komen"] + 1.2, 0.45)
for t in S[1:]: put(whoosh(.5), t - 0.25, 0.4)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)

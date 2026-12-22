#!/usr/bin/env python3
"""Sound bed for ebola-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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

# hook: huge virus rushes in, dives, hits Congo; count; people turn red
put(whoosh(.7), 0.0, 0.8); put(impact(.7), 0.02, 0.6); glitch(0.0, 0.5, 0.5)
for i in range(5): beep(S[1] - 0.35 + i * 0.16, 900 + i * 120, 0.25)
riser(K["kes"], 0.9, 0.4); put(impact(.9), K["kes"], 1.0); sub(K["kes"], 1.0); glitch(K["kes"], 0.3, 0.5); ticks(K["kes"], 0.5, 12)
for i in range(50): put(tick() * 0.8, K["separuh"] + (K["meninggal"] + 0.3 - K["separuh"]) * i / 50, 1)
bass_hit(K["meninggal"], 0.8)
# outbreak
put(whoosh(1.5), S[3], 0.45); put(pop(), S[3] + 1.9, 0.6); sub(K["sekarang"], 0.6)
put(whoosh(1.2), S[4], 0.45); put(pop(), S[4] + 0.85, 0.7); put(pop(), S[4] + 1.0, 0.5); put(ping(990), K["mei15"], 0.4)
put(pop(), K["who"] - 0.5, 0.7); put(whoosh(.6), K["darurat"], 0.35)
for i in range(4): beep(K["darurat"] + i * 0.25, 1000 if i % 2 else 760, 0.3)
for k, d in ((K["seribu"], .3), (K["seribu"] + .75, .5), (K["sepuluh"], .7)): riser(k + 0.3, 0.45, 0.25); put(impact(.4), k + 0.3, d)
for i in range(10): put(pop(), S[7] + 0.85 + i * 0.38, 0.4)
ticks(K["n13668"] - 0.3, 1.9, 34); bass_hit(K["n13668"] + 1.6, 0.8)
riser(K["n6847"], 0.8, 0.3); ticks(K["n6847"] - 0.2, 1.6, 26); bass_hit(K["n6847"] + 1.4, 0.9); sub(K["n6847"] + 1.4, 0.6)
put(whoosh(.7), S[9] + 0.3, 0.3); riser(K["terbesar"], 0.8, 0.35); put(impact(.8), K["terbesar"] + 0.05, 0.9); sub(K["terbesar"] + 0.05, 0.6)
riser(K["pantas"] + 1.1, 2.2, 0.4); put(ping(1320), K["pantas"] + 1.1, 0.5)
# why
put(impact(.7), S[11] + 0.1, 0.7); sub(S[11] + 0.1, 0.6); put(pop(), K["dihentikan"], 0.7)
put(whoosh(.8), S[12], 0.4); typing(K["bundi"] - 0.3, K["bundi"] + 0.4, 0.6); put(pop(), K["bundi"] - 0.55, 0.6)
put(whoosh(.5), S[13], 0.4); put(ping(700), K["jenis"], 0.3); put(impact(.6), K["belum"] + 0.1, 0.8); put(pop(), K["belum"] + 0.3, 0.6)
put(impact(.8), K["perang"], 0.9); sub(K["perang"], 0.8)
for i in range(26): put(impact(.35), K["perang"] + i * 0.2, 0.32 if i % 3 else 0.5)
ticks(K["n138"] - 0.3, 1.3, 22); bass_hit(K["n138"] + 1.0, 0.8)
for i in range(8): lockclick(K["tutup"] - 0.2 + i * 0.11, 0.7)
for i in range(12): put(tone(160, .05, .002, .04) * .6, K["lari"] - 0.6 + i * 0.1, 0.5)
put(pop(), S[16] + 0.1, 0.7); put(whoosh(.7), K["kelebihan"] - 0.3, 0.4)
# world
put(whoosh(1.5), S[17], 0.45)
for k in ("uganda", "kenya", "nigeria"): put(whoosh(.7), K[k] - 0.7, 0.35); put(pop(), K[k] + 0.1, 0.8); put(ping(1100), K[k] + 0.15, 0.3)
put(whoosh(1.0), S[18] - 0.5, 0.5); put(impact(.4), K["perancis"], 0.5); put(ping(1300), K["perancis"], 0.4)
# Malaysia
put(whoosh(1.4), S[19], 0.55); put(impact(.6), K["pula"], 0.7); put(whoosh(1.0), S[20], 0.4); put(pop(), S[20] + 1.0, 0.6); put(pop(), K["kkm"], 0.5); put(ping(880), K["tiada"], 0.6)
for i in range(10): put(tick(), S[21] + 0.1 + i * 0.17, 1)
put(ping(660), K["rendah"], 0.5); put(pop(), K["rendah"] + 0.1, 0.8)
put(whoosh(.55), S[22], 0.5); n2 = int(.35 * SR); t2 = np.arange(n2) / SR; put(np.sin(2 * np.pi * (320 + 900 * t2) * t2) * env(n2, .002, .3), S[22] + 0.55, 0.6)
put(pop(), K["darah"], 0.8); put(ping(520), K["tak"], 0.3); bass_hit(K["gejala"], 0.6); put(pop(), K["gejala"] - 0.5, 0.6)
for a in (S[24], S[24] + 1, K["y2027"] - .1): put(pop(), a, 0.7)
riser(K["y2027"], 1.2, 0.25); put(ping(990), K["y2027"], 0.5)
# outro
put(impact(.8), K["sempat"], 0.8); sub(K["sempat"], 0.7); put(pop(), K["komen"], 0.8); put(pop(), K["komen"] + 0.1, 0.6); lockclick(K["komen"] + 1.3, 1.0); put(ping(990), K["komen"] + 1.35, 0.4)
# every cut + every red key box
for t in S[1:]: put(whoosh(.5), t - 0.25, 0.35)
for k in ("sekarang", "darurat", "sepuluh", "kedua", "pantas", "lain1", "jenis", "perang", "lari", "rendah", "sentuhan", "tak", "perancis"): glitch(K[k], 0.12, 0.3)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)

#!/usr/bin/env python3
"""Sound bed for ransomware-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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

# 1-3 hook: glitch, lock dives, impact, plants switch off, strike, cyber
glitch(0.0, 0.6, 0.6); put(impact(.6), 0.02, 0.5)
put(whoosh(.5), S[1] - 0.05, 0.6); put(impact(.9), K["berhenti"], 0.9); sub(K["berhenti"], 0.9); glitch(K["berhenti"], 0.3, 0.5)
for i in range(15): beep(K["berhenti"] + 0.1 + i * 0.06, 700 - i * 15, 0.12)
put(pop(), K["serentak"], 0.7)
put(pop(), K["bukan"] + 0.3, 0.6); put(whoosh(.25), K["mogok"] + 0.1, 0.5)
glitch(K["serangan"], 0.2, 0.5); put(impact(.5), K["siber"], 0.6)
# Korea
put(whoosh(1.4), S[3], 0.35); put(pop(), K["lg"], 0.6); put(pop(), K["korea"] - 0.2, 0.5); put(whoosh(.4), K["lg"] + 0.4, 0.25)
for i in range(15): lockclick(K["hentikan"] + i * 0.1, 0.5)
put(pop(), K["n15"], 0.7)
ticks(K["hampir"], 1.2, 18); put(ping(880), K["empat"] + 0.8, 0.4); put(pop(), K["hampir"] + 0.6, 0.6)
# Japan
put(whoosh(1.0), S[6] - 0.2, 0.35); put(pop(), S[7], 0.6); glitch(K["diserang"], 0.25, 0.6); put(impact(.4), K["diserang"], 0.5); put(pop(), K["ransom1"], 0.7)
ticks(K["n495"], 1.3, 22)
for i in range(12): put(ping(1300 + 40 * i), K["n495"] + i * 0.1 + 0.7, 0.12)
put(pop(), K["serentak2"], 0.6)
put(whoosh(1.3), K["termasuk"], 0.3); put(pop(), K["kereta"], 0.6)
# Pacific + US
put(whoosh(1.6), S[10], 0.45); put(pop(), K["pusat"] - 0.3, 0.6)
put(pop(), K["mississippi"] + 0.3, 0.5); ticks(K["n35"], 0.6, 12); put(pop(), K["tutup"], 0.7)
for i in range(35): put(tick() * 0.7, K["n35"] + 0.5 + i * 0.04, 1)
ticks(K["lebih"] + 0.2, 1.0, 11); put(pop(), K["rekod"] + 0.3, 0.6)
# world
put(whoosh(1.0), S[13] - 0.2, 0.35)
for i in range(16): put(ping(900 + 30 * i), S[13] + 1.0 + i * 0.16, 0.12)
put(pop(), S[14], 0.5); put(impact(.6), K["ganda"], 0.7); sub(K["ganda"], 0.5)
for i in range(31): put(tick(), K["n31"] + (K["sehari"] - K["n31"]) * i / 31, 1)
put(ping(990), K["sehari"], 0.4)
# Malaysia
put(whoosh(1.4), S[16], 0.4)
for i in range(5): put(impact(.3), S[16] + 1.1 + i * 0.25, 0.25)
put(pop(), K["cyble"], 0.6); ticks(K["n85"], 1.1, 20); put(pop(), K["organisasi"], 0.6)
for i in range(3): put(pop(), S[17] + i * 0.25, 0.5)
put(impact(.6), K["ganda2"], 0.7); sub(K["ganda2"], 0.5)
ticks(K["n36"], 1.0, 14); put(pop(), K["kumpulan"], 0.5); put(impact(.4), K["qilin"], 0.6); put(impact(.4), K["gentlemen"], 0.6)
for i in range(8): put(pop(), K["paling"] + i * 0.18, 0.45)
put(whoosh(.6), S[20], 0.4); beep(K["emel"], 1500, 0.4); beep(K["emel"] + 0.12, 1500, 0.4); put(pop(), K["bahasa"], 0.5)
n2 = int(1.4 * SR); t2 = np.arange(n2) / SR
put(np.sin(2 * np.pi * 140 * t2 + 3 * np.sin(2 * np.pi * 6 * t2)) * env(n2, .05, .3) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 4 * t2))) * 0.5, S[21] + 0.1, 0.6)
put(pop(), K["malah"] + 0.4, 0.5)
# NACSA
put(whoosh(.8), S[22], 0.3)
for i in range(8): put(tick(), K["sederhana"] - 0.3 + i * 0.06, 1)
put(impact(.6), K["sederhana"], 0.6); beep(K["sederhana"] + 0.1, 900, 0.4); beep(K["sederhana"] + 0.3, 900, 0.4)
put(whoosh(1.2), S[23], 0.35)
for i in range(6): put(impact(.25), S[23] + 1.9 + i * 0.35, 0.35); put(ping(1600), S[23] + 1.9 + i * 0.35, 0.15)
ticks(K["n200"] - 0.4, 1.3, 24); put(pop(), K["n200"] + 0.9, 0.7)
put(pop(), S[24] + 0.1, 0.6); put(whoosh(.4), K["terkawal"] - 0.2, 0.3)
# callback + outro
glitch(S[25], 0.3, 0.5); put(pop(), S[25] + 0.1, 0.6); put(impact(.8), K["lumpuh"], 0.8); sub(K["lumpuh"], 0.7)
put(whoosh(1.2), S[26] - 0.2, 0.35); put(pop(), K["cukup"], 0.7)
put(pop(), K["komen"], 0.8); put(pop(), K["komen"] + 0.1, 0.6); put(pop(), K["komen"] + 1.6, 1.0); put(ping(990), K["komen"] + 1.65, 0.4)


# ---- extra layers (v2: denser sound) ----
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
# whoosh on every shot change
for t in S[1:]: put(whoosh(.5), t - 0.25, 0.35)
# glitch stab on every red key box of the headlines
for k in ("serentak", "siber", "n15", "empat", "softbank", "serentak2", "kereta", "tutup", "rekod", "n3", "n31", "pula", "organisasi",
          "ganda2", "kumpulan", "pembinaan", "bahasa", "klon", "sederhana", "n200", "terkawal", "lumpuh", "cukup"):
    glitch(K[k], 0.12, 0.35)
# risers into numbers and stamps, bass hit when counts land
for k, land in (("n495", 1.3), ("n35", 0.6), ("n85", 1.1), ("n200", 0.9), ("n36", 1.0)):
    riser(K[k], 0.9, 0.3); bass_hit(K[k] + land, 0.6)
for k in ("ganda", "ganda2", "sederhana", "n3"): riser(K[k], 0.8, 0.3)
bass_hit(K["hampir"] + 1.2, 0.5); bass_hit(K["lebih"] + 1.2, 0.5)
# typing: binary line, email inbox, voice clone screen
typing(K["serangan"] + 0.1, S[3] - 0.1); typing(S[20] + 0.2, K["emel"]); typing(K["bahasa"], K["bahasa"] + 0.5)
# rack LEDs alarm, phone buzz, gauge alarm
for i in range(6): beep(K["diserang"] + 0.2 + i * 0.18, 1800, 0.18)
n2 = int(0.5 * SR); t2 = np.arange(n2) / SR; put(np.sign(np.sin(2 * np.pi * 150 * t2)) * env(n2, .01, .1) * 0.15, S[20] + 0.3, 1)
for i in range(4): beep(K["sederhana"] + 0.6 + i * 0.3, 1100, 0.25)
# clinic dots switching off, crane pops already in; spark pings on world/shield arcs
for i in range(8): put(ping(2000 - i * 80), K["paling"] + i * 0.18 + 0.05, 0.12)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)

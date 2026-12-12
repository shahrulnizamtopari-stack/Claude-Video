#!/usr/bin/env python3
"""Sound bed for 1212-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
assets/story.js (VO time)."""
import os, re, json, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
js = open(os.path.join(ROOT, "assets", "story.js")).read()
def obj(name):
    o = re.search(r"export const " + name + r" = (\{.*?\});", js, re.S).group(1)
    return {k: float(v) for k, v in re.findall(r"(\w+):\s*([\d.]+)", o)}
K = obj("K")
S = [float(x) for x in re.search(r"export const S = \[(.*?)\]", js, re.S).group(1).split(",")]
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
def beep(t, f=1200, g=0.35): put(tone(f, .09, .003, .06), t, g)
def ticks(a, d, n):
    for i in range(n): put(tick(), a + d * (1 - (1 - i / n) ** 2), 1)
def riser(t_end, d=0.9, g=0.35):
    n = int(d * SR); tt = np.linspace(0, 1, n)
    put(np.sin(2 * np.pi * (300 + 1800 * tt ** 2) * np.arange(n) / SR) * tt ** 2 * 0.5 + lp(noise(d), 3000) * tt ** 3, t_end - d, g)
def bass_hit(t, g=0.7):
    n2 = int(0.6 * SR); t2 = np.arange(n2) / SR
    put(np.sin(2 * np.pi * (90 * np.exp(-t2 * 6) + 45) * t2) * np.exp(-t2 * 5), t, g)
def clock_tick(t, g=0.5):  # mechanical tick-tock
    put(lp(noise(.025), 4000) * env(int(.025 * SR), .001, .02), t, g); put(tone(3100, .02, .001, .018) * .4, t, g)
def crowd(a, d, g=0.4):  # stadium roar: band-limited noise swelling
    x = lp(noise(d), 1400) - lp(noise(d), 250) * 0.6; n2 = len(x); k = np.linspace(0, 1, n2)
    put(x * np.sin(np.pi * k) ** 0.7 * (0.8 + 0.2 * np.sin(2 * np.pi * 3 * k * d)), a, g)
def stamp(t, g=0.8): put(impact(.5), t, g); put(lp(noise(.06), 2500) * env(int(.06 * SR), .001, .05), t, g * .8)
def thunk(t, g=0.6):  # spotlight switch
    put(tone(70, .35, .002, .3), t, g); put(lp(noise(.05), 3000) * env(int(.05 * SR), .001, .04), t, g)
def plane(a, d, g=0.3):  # jet pass: filtered noise with doppler-ish sweep
    x = lp(noise(d), 900); k = np.linspace(0, 1, len(x)); put(x * np.sin(np.pi * k) ** 1.5, a, g)
def blip(t, g=0.4): put(ping(1600), t, g)
def boom(t, g=0.5):  # distant strike
    put(lp(noise(1.2), 300) * env(int(1.2 * SR), .005, 1.1), t, g); sub(t, g * .6)

# whoosh on every shot change, heavier on blur cuts
for t in S[1:]: put(whoosh(.5), t - 0.25, 0.3)
for t in (S[9], S[15], S[23], S[27]): put(whoosh(1.0), t - 0.5, 0.45)

# 0-2 hook: date slam, clock ticking, place pings, 24 count, dive onto KL
put(impact(.8), K["date"], 0.9); sub(K["date"], 0.8); glitch(0.0, 0.4, 0.5); glitch(K["y2026"], 0.15, 0.4); put(pop(), K["y2026"], 0.6)
for i in range(int(S[2] / 0.5)): clock_tick(0.6 + i * 0.5, 0.35)
for i in range(7): put(ping(820 + 60 * i), 3.0 + i * 0.32, 0.22)
glitch(K["dunia"], 0.12, 0.35)
ticks(K["n24"] - 0.2, 1.2, 24); riser(S[3] - 0.05, 1.2, 0.35)
for i in range(16): clock_tick(S[2] + 0.1 + i * 0.09, 0.25)
put(impact(.9), S[3] - 0.05, 1.0); sub(S[3] - 0.05, 0.9)

# Malaysia: BJ pin, broll, crowd, 2 MALAM, Seri Kembangan, names, stage
put(pop(), K["bukit"] + 0.3, 0.6); glitch(K["konsert"], 0.12, 0.35); put(whoosh(.4), K["kpop"] - 0.3, 0.3)
crowd(S[4] - 0.1, S[5] - S[4] + 0.8, 0.45)
put(pop(), K["dua"], 0.7); bass_hit(K["dua"] + 0.2, 0.6); put(pop(), K["malam"], 0.5)
put(pop(), K["seri"], 0.6); put(pop(), S[6] + 0.1, 0.4); put(pop(), K["tak"] + 1.0, 0.5)
for k in ("amy", "ziana", "cakra"): put(whoosh(.25), K[k] - 0.15, 0.3); put(pop(), K[k], 0.6)
for i in range(3): thunk(S[8] + 0.05 + i * 0.18, 0.5)
glitch(K["night"], 0.12, 0.35); crowd(S[8] + 0.3, S[9] - S[8], 0.2)

# Penang: spread, bridge arc, clock 12 h, DITUTUP, runners count
put(pop(), K["pulau"] + 0.3, 0.6); glitch(K["jambatan"], 0.12, 0.35); put(whoosh(.8), K["jambatan"] - 0.1, 0.3)
put(pop(), S[10] + 0.1, 0.6)
for i in range(24): clock_tick(K["ditutup"] + i * (K["n12"] + 0.6 - K["ditutup"]) / 24, 0.35)
stamp(K["n12"], 0.9); glitch(K["ditutup"], 0.12, 0.35)
riser(K["maraton"], 0.8, 0.3); ticks(K["maraton"] - 0.2, 1.3, 26); bass_hit(K["maraton"] + 1.1, 0.6)
for i in range(10): put(tick() * .6, S[11] + 0.3 + i * 0.17, 1)  # footsteps

# Sarawak: plane, broll, ballot drop, 29 seats
plane(S[12], 1.7, 0.4); glitch(K["sarawak"], 0.12, 0.35)
put(pop(), S[13] + 0.2, 0.5); put(pop(), S[13] + 0.35, 0.6)
put(whoosh(.3), K["mengundi"] - 0.2, 0.4); put(impact(.35), K["mengundi"] + 0.45, 0.5); put(pop(), K["mengundi"] + 0.2, 0.5)
riser(K["n29"], 0.8, 0.3)
for i in range(29): put(tick(), K["n29"] - 0.3 + i * 0.025, 1)
bass_hit(K["n29"] + 0.6, 0.6)

# China: spread, broll, scoreboard count, TERSINGKIR
put(pop(), K["china"] + 0.2, 0.6); glitch(K["china"], 0.12, 0.35); put(whoosh(.4), K["szefei"] - 0.35, 0.35)
ticks(K["szefei"], K["izzuddin"] + 0.4 - K["szefei"], 18); ticks(K["izzuddin"], K["tersingkir"] - K["izzuddin"], 21)
stamp(K["tersingkir"], 0.9); glitch(K["tersingkir"], 0.2, 0.5); put(pop(), K["separuh"], 0.5); glitch(K["bwf"], 0.12, 0.35)

# USA: Pacific plane, tragedy glitch, Milwaukee, source card, big 1
plane(S[18], 2.5, 0.35); glitch(K["tragedi"], 0.3, 0.6); put(impact(.5), K["berdarah"], 0.5)
put(pop(), K["masjid"], 0.6); put(impact(.6), K["diserang"], 0.7); sub(K["diserang"], 0.6); put(pop(), K["diserang"] + 0.1, 0.4)
put(impact(.7), S[20], 0.8); sub(S[20], 0.8)

# Israel: Atlantic arc, pin, swap
plane(S[21], 1.2, 0.3); put(pop(), K["israel"], 0.6); glitch(K["baharu"], 0.2, 0.5)
put(pop(), K["gadi"], 0.7); put(whoosh(.3), K["menggantikan"], 0.35); put(lp(noise(.3), 2500) * env(int(.3 * SR), .01, .2), K["netanyahu"], 0.5)
put(pop(), K["netanyahu"] + 0.3, 0.4)

# Gaza: 10, strikes, +4, NST card
put(pop(), S[23] + 0.7, 0.5); riser(K["sepuluh"], 0.8, 0.3); ticks(K["sepuluh"] - 0.2, 0.8, 10); bass_hit(K["sepuluh"] + 0.6, 0.6)
put(pop(), K["sepuluh"] + 0.6, 0.4); glitch(S[24], 0.25, 0.5)
for i in range(5): boom(S[24] + 0.15 + i * 0.4, 0.45)
put(pop(), K["empat"] - 0.2, 0.6); boom(K["empat"], 0.5); bass_hit(K["empat"] + 0.4, 0.6); put(pop(), K["wanita"] - 0.1, 0.4)

# callback + outro
put(pop(), S[26] + 0.1, 0.5); glitch(K["bertukar"], 0.12, 0.35)
put(whoosh(1.4), S[27] - 0.2, 0.4); put(impact(.9), K["palestin"], 0.6); sub(K["palestin"], 0.5)
put(pop(), K["komen"] + 0.1, 0.8); put(pop(), K["komen"] + 1.5, 1.0); put(ping(990), K["komen"] + 1.6, 0.4)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)

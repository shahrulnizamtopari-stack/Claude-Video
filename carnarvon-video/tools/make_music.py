#!/usr/bin/env python3
"""Dramatic background score for carnarvon-video (assets/music.wav, 48 kHz mono), made from scratch (no samples,
no copyright). D minor, 96 BPM, Dm-Bb-Gm-A. Intensity follows the chapters in assets/story.js (shot starts S)."""
import os, re, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
js = open(os.path.join(ROOT, "assets", "story.js")).read()
K = {k: float(v) for k, v in re.findall(r"(\w+):\s*([\d.]+)", re.search(r"export const K = (\{.*?\});", js, re.S).group(1))}
S = [float(x) for x in re.search(r"export const S = \[(.*?)\]", js).group(1).split(",")]
DUR = float(re.search(r"DURATION = ([\d.]+)", js).group(1))
SR = 48000; N = int(SR * DUR); rng = np.random.default_rng(5)
BPM = 96; BEAT = 60 / BPM; BAR = 4 * BEAT
out = {k: np.zeros(N) for k in ("bass", "pad", "arp", "drum", "hat", "fx")}

def put(bus, sig, t, g=1.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if 0 <= i < N: out[bus][i:j] += g * sig[: j - i]
def env(n, att, rel):
    e = np.ones(n); a = int(att * SR); r = int(rel * SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if r: e[-r:] *= np.linspace(1, 0, r) ** 2
    return e
def saw(f, d, nh=8, bright=None, det=0.0):
    n = int(d * SR); tt = np.arange(n) / SR; y = np.zeros(n)
    for k in range(1, nh + 1):
        if f * k > 9000: break
        amp = 1 / k
        if bright is not None: amp = amp * np.exp(-(k - 1) * bright)
        y += amp * np.sin(2 * np.pi * f * k * (1 + det) * tt + k)
    return y
def hz(m): return 440 * 2 ** ((m - 69) / 12)

# intensity per time (0..1) for each layer
def level(t):
    # returns dict of layer gains at time t (piecewise by chapter)
    if t < S[3]: return dict(bass=0.5, pad=0.8, arp=0.0, drum=0.8, hat=0.2)
    if t < S[4]: return dict(bass=0.0, pad=0.6, arp=0.0, drum=0.0, hat=0.0)   # "satu soalan": quiet
    if t < S[7]: return dict(bass=0.7, pad=0.8, arp=0.4, drum=0.6, hat=0.3)
    if t < S[11]: return dict(bass=1.0, pad=0.9, arp=0.9, drum=1.0, hat=0.8)  # quarrel, run, phone, police
    if t < S[12]: return dict(bass=0.0, pad=0.8, arp=0.0, drum=0.0, hat=0.0)  # the empty chair: almost silent
    if t < S[14]: return dict(bass=0.8, pad=0.8, arp=0.5, drum=0.7, hat=0.4)
    if t < S[17]: return dict(bass=1.0, pad=0.9, arp=0.7, drum=1.0, hat=0.6)
    if t < S[18]: return dict(bass=0.3, pad=0.9, arp=0.0, drum=0.4, hat=0.0)
    if t < S[20]: return dict(bass=0.9, pad=1.0, arp=0.7, drum=0.9, hat=0.5)
    return dict(bass=0.5, pad=0.9, arp=0.3, drum=0.3, hat=0.0)

CH = [(50, [62, 65, 69]), (46, [62, 65, 70]), (43, [62, 67, 70]), (45, [61, 64, 69])]   # Dm Bb Gm A (root midi, triad)
nbars = int(DUR / BAR) + 2
for b in range(nbars):
    t0 = b * BAR; root, tri = CH[b % 4]
    # pad: detuned saw triad, slow swell over the bar
    L = level(t0)
    for m in tri:
        for det in (-0.004, 0.004):
            p = saw(hz(m - 12), BAR + 0.3, nh=7, det=det) * env(int((BAR + 0.3) * SR), 0.6, 0.6)
            put("pad", p, t0, 0.05 * L["pad"])
    sub = saw(hz(root - 12), BAR, nh=2) * env(int(BAR * SR), 0.2, 0.3); put("pad", sub, t0, 0.09 * L["pad"])
    # bass: 8th-note pulse on the root, plucky, octave jump on the last two 8ths
    for i in range(8):
        t = t0 + i * BEAT / 2; L = level(t)
        if L["bass"] <= 0: continue
        m = root - 12 + (12 if i >= 6 else 0); d = BEAT / 2 * 0.9
        n = int(d * SR); tt = np.arange(n) / SR
        y = saw(hz(m), d, nh=6, bright=0.5) * np.exp(-tt * 7) * env(n, 0.004, 0.03)
        put("bass", y, t, 0.32 * L["bass"] * (1.15 if i % 4 == 0 else 1))
    # arp: 16ths over the triad, up an octave
    pat = [0, 1, 2, 1, 0, 2, 1, 2]
    for i in range(16):
        t = t0 + i * BEAT / 4; L = level(t)
        if L["arp"] <= 0: continue
        m = tri[pat[i % 8]] + (12 if i % 8 >= 4 else 0); d = BEAT / 4 * 0.8
        n = int(d * SR); tt = np.arange(n) / SR
        y = saw(hz(m), d, nh=4, bright=0.6) * np.exp(-tt * 14) * env(n, 0.002, 0.02)
        put("arp", y, t, 0.07 * L["arp"])
    # drums: taiko-ish low hit on beats 1 and 3 (every beat in the full parts), hats on 8ths
    for i in range(4):
        t = t0 + i * BEAT; L = level(t)
        if L["drum"] > 0 and (i in (0, 2) or L["drum"] >= 1):
            n = int(0.7 * SR); tt = np.arange(n) / SR
            y = np.sin(2 * np.pi * (85 * np.exp(-tt * 9) + 45) * tt) * np.exp(-tt * 6)
            y[: int(0.03 * SR)] += rng.standard_normal(int(0.03 * SR)) * np.linspace(0.5, 0, int(0.03 * SR))
            put("drum", y, t, 0.5 * L["drum"] * (1.0 if i == 0 else 0.7))
        for h in range(2):
            th = t + h * BEAT / 2
            if level(th)["hat"] > 0:
                n = int(0.05 * SR); x = rng.standard_normal(n); x = np.diff(np.concatenate([[0], x])) * np.exp(-np.arange(n) / SR * 90)
                put("hat", x, th, 0.05 * level(th)["hat"] * (1.3 if h else 0.8))

# heartbeat in the intro
for i in range(int(S[3] / 0.85)):
    for o, g in ((0, 1), (0.16, 0.6)):
        n = int(0.25 * SR); tt = np.arange(n) / SR
        put("drum", np.sin(2 * np.pi * (60 * np.exp(-tt * 12) + 40) * tt) * np.exp(-tt * 14), i * 0.85 + o, 0.45 * g)
# risers into the big chapter changes + boom on them
def riser(t_end, d=2.0, g=0.25):
    n = int(d * SR); tt = np.linspace(0, 1, n); x = rng.standard_normal(n)
    # crude rising filter: mix of smoothed and raw noise, plus a rising tone
    k = int(SR / 400); sm = np.convolve(x, np.ones(k) / k, mode="same")
    y = (sm * (1 - tt) + x * tt * 0.5) * tt ** 2 + 0.4 * np.sin(2 * np.pi * (200 + 900 * tt ** 2) * np.arange(n) / SR) * tt ** 2
    put("fx", y, t_end - d, g)
def boom(t, g=0.9):
    n = int(2.0 * SR); tt = np.arange(n) / SR
    put("fx", np.sin(2 * np.pi * (70 * np.exp(-tt * 3) + 32) * tt) * np.exp(-tt * 1.8), t, g)
for t in (S[4], S[7], S[12], S[14], S[18]): riser(t, 1.6, 0.2); boom(t, 0.8)
boom(K["bapa"], 0.9); boom(K["mati"], 1.0); boom(K["pantau"], 0.8)

mix = out["bass"] + out["pad"] + out["arp"] + out["drum"] + out["hat"] + out["fx"]
# fade out the tail
f = int(2.5 * SR); mix[-f:] *= np.linspace(1, 0, f) ** 1.5
pk = np.max(np.abs(mix)); mix = mix / pk * 0.89
with wave.open(os.path.join(ROOT, "assets", "music.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("ok", DUR, round(pk, 2))

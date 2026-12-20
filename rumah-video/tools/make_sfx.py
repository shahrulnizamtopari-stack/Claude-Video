"""Synth SFX track for the film (every sound on a visible event). -> assets/sfx.wav (48 kHz stereo, 43 s)"""
import numpy as np, wave, os
SR = 48000; DUR = 43.0; SPD = 43 / 33  # story seconds -> real seconds
N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(3)
T = dict(h1=3.0, go2=5.6, h2=7.05, go3=8.6, h3=9.35, go4=11.4, h4=14.35, go5=15.6, h5=16.75, bye=18.9, tease=21.9, morph=22.5, fly=23.0, land=26.9, h6=27.55, end=29.2)
def add(sig, t, gain=1.0, pan=0.0):
    i = int(t * SPD * SR); sig = sig[: max(0, N - i)]
    L[i:i + len(sig)] += sig * gain * (1 - max(0, pan)); R[i:i + len(sig)] += sig * gain * (1 + min(0, pan))
def env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR; e = np.minimum(1, t / a) * np.exp(-t / r); return e
def noise(d): return rng.standard_normal(int(d * SR))
def lp(x, k):  # one-pole low-pass
    y = np.empty_like(x); acc = 0.0
    a = np.exp(-2 * np.pi * k / SR)
    for i, v in enumerate(x): acc = a * acc + (1 - a) * v; y[i] = acc
    return y
def whoosh(d=0.8, f0=300, f1=2500):
    n = int(d * SR); x = noise(d); t = np.arange(n) / n
    sh = np.sin(np.pi * t) ** 2
    # sweep by mixing two filtered bands
    lo, hi = lp(x, f0), x - lp(x, f1)
    y = lo * (1 - t) + (x - lp(x, 400)) * t * 0.6
    return y * sh / (np.abs(y).max() + 1e-9)
def pop(f=520):
    d = 0.18; n = int(d * SR); t = np.arange(n) / SR
    fr = f * (1 + 1.2 * np.exp(-t / 0.02)); ph = 2 * np.pi * np.cumsum(fr) / SR
    return np.sin(ph) * env(n, 0.002, 0.05)
def boing(f=300):
    d = 0.5; n = int(d * SR); t = np.arange(n) / SR
    fr = f * (1 + 0.35 * np.sin(2 * np.pi * 9 * t) * np.exp(-t / 0.15)); ph = 2 * np.pi * np.cumsum(fr) / SR
    return np.sin(ph) * env(n, 0.003, 0.16)
def chime(fs=(1046, 1318, 1568, 2093)):
    d = 2.2; n = int(d * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for k, f in enumerate(fs):
        s = int(k * 0.07 * SR); tt = t[: n - s]
        y[s:] += (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2.01 * f * tt)) * np.exp(-tt / 0.6) * 0.3
    return y
def engine(d):
    n = int(d * SR); t = np.arange(n) / SR
    y = np.sign(np.sin(2 * np.pi * 42 * t)) * 0.4 + np.sin(2 * np.pi * 84 * t) * 0.3 + lp(noise(d), 300) * 2
    y = lp(y, 500); e = np.minimum(1, t / 0.15) * np.minimum(1, (d - t) / 0.2)
    return y * e * (1 + 0.15 * np.sin(2 * np.pi * 6 * t))
def honk():
    d = 0.32; n = int(d * SR); t = np.arange(n) / SR
    y = np.sign(np.sin(2 * np.pi * 410 * t)) + np.sign(np.sin(2 * np.pi * 520 * t)); y = lp(y, 2500)
    return y * np.minimum(1, t / 0.01) * np.minimum(1, (d - t) / 0.03) * 0.25
def thump():
    d = 0.6; n = int(d * SR); t = np.arange(n) / SR
    fr = 50 + 90 * np.exp(-t / 0.05); return np.sin(2 * np.pi * np.cumsum(fr) / SR) * env(n, 0.002, 0.18)
def jet(d):
    n = int(d * SR); t = np.arange(n) / n; x = noise(d)
    y = lp(x, 900) * 3 + (x - lp(x, 3000)) * 0.15
    return y * np.sin(np.pi * t) ** 1.5 / 3
def shimmer(d):
    n = int(d * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for k in range(40):
        s = int(rng.uniform(0, d - 0.3) * SR); f = rng.uniform(2500, 6000); tt = t[: n - s][: int(0.3 * SR)]
        y[s:s + len(tt)] += np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.08) * 0.12
    return y

def blip(f=880):   # clean UI tick: short sine + soft sub
    d = 0.35; n = int(d * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.05) * 0.6 + np.sin(2 * np.pi * f / 4 * t) * np.exp(-t / 0.12) * 0.5) * np.minimum(1, t / 0.002)
def riser(d):
    n = int(d * SR); t = np.arange(n) / SR; x = noise(d); k = t / d
    y = (x - lp(x, 600)) * k ** 2 * 0.5 + np.sin(2 * np.pi * np.cumsum(200 + 600 * k ** 2) / SR) * k ** 3 * 0.25
    return y * np.minimum(1, (d - t) / 0.02)
def boom():
    d = 2.5; n = int(d * SR); t = np.arange(n) / SR
    fr = 38 + 60 * np.exp(-t / 0.08); y = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / 0.9)
    return y + lp(noise(d), 200) * np.exp(-t / 0.3) * 1.5
def pad_(d, fs=(220, 277, 330, 440)):
    n = int(d * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for f in fs: y += np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 0.3 * t)) * 0.18
    return y * np.minimum(1, t / 1.2) * np.minimum(1, (d - t) / 1.0)

for k, tt in enumerate([0.2, 0.35, 0.55, 0.9]): add(blip(660 + 110 * k), tt, 0.35)
add(boom(), 0.35, 0.45)
add(whoosh(1.3, 150, 1500), 1.7, 0.5)                                  # dive
for i, h in enumerate(["h1", "h2", "h3", "h4", "h5"]):
    add(blip(990), T[h], 0.55); add(boom()[: int(0.8 * SR)], T[h], 0.25); add(blip(1320), T[h] + 0.4, 0.25)
for a, b in [("go2", "h2"), ("go3", "h3"), ("go4", "h4"), ("go5", "h5")]:
    add(whoosh((T[b] - T[a] + 0.2) * SPD, 200, 2500), T[a] - 0.1, 0.35)
add(whoosh(1.0, 150, 2000), 11.3, 0.5); add(whoosh(0.8, 300, 2500), 13.7, 0.4)
add(blip(1500), T["h3"] + 0.4, 0.2)
add(whoosh(0.5, 400, 3000), T["h5"] + 0.6, 0.3); add(blip(2200), T["h5"] + 0.7, 0.2)   # photo in
add(blip(660), T["bye"] + 0.2, 0.35); add(whoosh(1.6, 150, 1500), T["bye"] - 0.3, 0.5)
add(boom(), T["bye"] + 0.75, 0.9); add(blip(990), T["bye"] + 1.1, 0.3); add(pad_(5.0, (196, 247, 294, 392)), T["bye"] + 0.6, 0.3)
add(riser(1.8), T["tease"] - 1.4, 0.5); add(boom(), T["tease"], 0.7)
add(jet((T["land"] - T["fly"] + 0.6) * SPD), T["fly"] - 0.2, 0.5); add(pad_(10.0), T["tease"] + 0.2, 0.35)
add(whoosh(1.6, 150, 1500), 26.0, 0.45)
add(chime(), T["h6"], 0.55); add(shimmer(2.5), T["h6"] + 0.1, 0.4); add(boom(), T["h6"], 0.5)
add(whoosh(1.4, 150, 1800), T["end"], 0.4); add(boom(), T["end"] + 1.3, 0.6); add(blip(880), T["end"] + 1.3, 0.3)

# quiet before tease: duck everything from h5+1.6 .. tease
st = np.stack([L, R], 1); pk = np.abs(st).max(); st = st / pk * 0.85
st = np.tanh(st * 1.3) / np.tanh(1.3)
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "sfx.wav")
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
print("wrote", out)

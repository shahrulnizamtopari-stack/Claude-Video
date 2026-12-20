"""Synth SFX track for the film (every sound on a visible event). -> assets/sfx.wav (48 kHz stereo, 30 s)"""
import numpy as np, wave, os
SR = 48000; DUR = 30.0; N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(3)
T = dict(h1=3.0, go2=5.6, h2=7.05, go3=8.6, h3=9.35, go4=11.4, h4=14.35, go5=15.6, h5=16.75, tease=18.9, morph=19.5, fly=20.0, land=23.9, h6=24.55, end=26.2)
def add(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR); sig = sig[: max(0, N - i)]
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

# hook: slam per line
for k, tt in enumerate([0.2, 0.45, 0.7, 1.05]): add(thump() if k == 1 else pop(400 + 120 * k), tt, 0.9 if k == 1 else 0.5)
add(whoosh(1.2, 200, 2000), 1.6, 0.55)                      # dive to Puchong
for i, h in enumerate(["h1", "h2", "h3", "h4", "h5"]):         # house pops + badge + card
    add(boing(260 + 40 * i), T[h], 0.6); add(pop(900), T[h] + 0.15, 0.35); add(pop(650), T[h] + 0.3, 0.3)
for a, b in [("go2", "h2"), ("go3", "h3"), ("go4", "h4"), ("go5", "h5")]:
    add(engine(T[b] - T[a] + 0.2), T[a] - 0.1, 0.35); add(honk(), T[a] - 0.05, 0.6)
add(whoosh(1.0, 200, 3000), 11.3, 0.6); add(whoosh(0.8, 300, 2500), 13.7, 0.5)  # zoom out / punch in
add(pop(500), T["h3"] + 0.2, 0.5); add(boing(520), T["h3"] + 0.25, 0.4)          # quip
add(whoosh(0.5, 400, 3000), T["h5"] + 0.55, 0.45); add(pop(300), T["h5"] + 1.0, 0.4)  # polaroid in
add(whoosh(0.5, 300, 2000), T["tease"] - 0.05, 0.4)
add(thump(), T["tease"], 0.8)                                  # cinematic hit
add(pop(1200), T["morph"], 0.4); add(jet(T["land"] - T["fly"] + 0.6), T["fly"] - 0.2, 0.55)
add(whoosh(1.6, 150, 1500), 23.0, 0.5)
add(chime(), T["h6"], 0.7); add(shimmer(2.5), T["h6"] + 0.1, 0.6); add(thump(), T["h6"], 0.5)
add(whoosh(1.4, 150, 1800), T["end"], 0.45); add(thump(), T["end"] + 1.4, 0.6); add(pop(700), T["end"] + 1.9, 0.4)

# quiet before tease: duck everything from h5+1.6 .. tease
st = np.stack([L, R], 1); pk = np.abs(st).max(); st = st / pk * 0.85
st = np.tanh(st * 1.3) / np.tanh(1.3)
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "sfx.wav")
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
print("wrote", out)

#!/usr/bin/env python3
"""make_audio.py voice.wav music.mp3 -> renders/mix.wav (48 kHz stereo, -14 LUFS). Effects are synthesised here; the music is cut so its hits land on picture cuts."""
import os, re, subprocess, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
from scipy.ndimage import maximum_filter1d as mx, uniform_filter1d as uf
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(f"{R}/renders", exist_ok=True)
js = open(f"{R}/assets/timing.js").read(); DUR = float(re.search(r"DUR = ([\d.]+)", js)[1]); C = {a: float(b) for a, b in re.findall(r'\["(\w+)", ([\d.]+)\]', js)}
SR = 48000; N = int(SR * DUR); rng = np.random.default_rng(5)
def put(b, y, t, g=1.0, pan=0.0):
    i = int(t * SR); s = max(0, -i); i = max(0, i); j = min(N, i + len(y) - s)
    if j <= i: return
    a = (pan + 1) * np.pi / 4; q = y[s:s + j - i] * g; b[0, i:j] += q * np.cos(a) * 1.414; b[1, i:j] += q * np.sin(a) * 1.414
T = lambda d: np.arange(int(d * SR)) / SR
def filt(y, lo=None, hi=None, o=2): return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos") if lo and hi else butter(o, lo or hi, "high" if lo else "low", fs=SR, output="sos"), y)
noise = lambda d: rng.standard_normal(int(d * SR))
def fade(y, a, r):
    y = y.copy(); a = min(len(y), int(a * SR)); r = min(len(y), int(r * SR))
    if a: y[..., :a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    if r: y[..., -r:] *= np.cos(np.linspace(0, np.pi / 2, r)) ** 2
    return y
nz = lambda y: y / (np.abs(y).max() + 1e-9)
def whoosh(d=.5, lo=250, hi=3500, pk=.55): y = noise(d); t = np.linspace(0, 1, len(y)); e = np.where(t < pk, (t / pk) ** 2.2, ((1 - t) / (1 - pk)) ** 1.8); return nz((filt(y, lo, hi * .35) * (1 - t * .5) + filt(y, hi * .3, hi) * t) * e)
def thud(d=1.0, f=52): t = T(d); y = np.sin(2 * np.pi * (f * t + 2.6 * (1 - np.exp(-t * 20)))) * np.exp(-t * 5); n = noise(.05) * np.linspace(1, 0, int(.05 * SR)); y[:len(n)] += filt(n, None, 1800) * 1.2; return nz(y)
def slap(k=0): t = T(.12); return nz(filt(noise(.12), 900 + 200 * k, 5200) * np.exp(-t * 55) + .8 * filt(noise(.12), 90, 500) * np.exp(-t * 40)) # rubber slipper on tar
def paw(): t = T(.07); return nz(filt(noise(.07), 250, 2600) * np.exp(-t * 80))
def buzz(f): return 2 * ((np.cumsum(f) / SR) % 1) - 1
def form(y, F): return sum(filt(y, a, b, 1) * g for a, b, g in F)
def bark(p=1.0, d=.19): t = T(d); f = p * (250 + 260 * np.exp(-((t - .035) / .045) ** 2)); y = buzz(f) * .8 + noise(d) * .5; y = form(y, ((350 * p, 900 * p, 1), (1100 * p, 1900 * p, .8), (2400, 3800, .3))); return nz(np.tanh(y * 3) * np.minimum(1, t / .006) * np.exp(-np.maximum(0, t - .06) * 26))
def growl(d): t = T(d); w = np.cumsum(rng.standard_normal(len(t))); w = filt(w - w.mean(), None, 4); w = w / (np.abs(w).max() + 1e-9); f = 74 + 9 * w; y = buzz(f) * (.6 + .4 * np.sin(2 * np.pi * np.cumsum(f / 2.0) / SR)) + .35 * noise(d) * (buzz(f) > 0); return nz(fade(form(y, ((120, 420, 1), (500, 950, .6), (1500, 2600, .18))) * (.75 + .25 * np.sin(t * 9)), .15, .25))
def pant(d, rate=3.1, lo=900, hi=3000): t = T(d); ph = (t * rate) % 1; e = np.where(ph < .45, np.sin(ph / .45 * np.pi) ** 1.5, .7 * np.sin((ph - .5).clip(0) / .5 * np.pi) ** 1.5); q = ph < .47; return nz(fade((filt(noise(d), lo, hi) * q + filt(noise(d), lo * .7, hi * .72) * ~q) * e, .05, .15))
def sniff(d, rate=3.3): t = T(d); ph = (t * rate) % 1; return nz(fade(filt(noise(d), 1800, 6500) * np.exp(-((ph - .3) / .13) ** 2), .03, .1))
def glide(f0, f1, d, h=.3, vib=0): t = T(d); f = np.interp(t, [0, d], [f0, f1]) * (1 + vib * np.sin(2 * np.pi * 7 * t)); p = 2 * np.pi * np.cumsum(f) / SR; return fade(np.sin(p) + h * np.sin(2 * p) + h * .5 * np.sin(3 * p), .02, d * .4)
def popp(): t = T(.16); return nz(np.sin(2 * np.pi * np.cumsum(260 + 900 * np.minimum(1, t / .05)) / SR) * np.exp(-t * 26))
def pluck(m, d=.5): t = T(d); f = 440 * 2 ** ((m - 69) / 12); return sum(np.sin(2 * np.pi * f * k * t) / k ** 1.25 * np.exp(-t * (9 + 3.4 * k)) for k in range(1, 7)) * np.minimum(1, t / .002)
def bell(f=880, d=1.4): t = T(d); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * q) for r, a, q in ((1, 1, 3.2), (2.76, .4, 6), (5.4, .2, 10))) * np.minimum(1, t / .002)
def leaves(d=1.0): t = T(d); return nz(filt(noise(d), 2200, 9000) * (np.abs(filt(noise(d), None, 24)) ** 1.2) * np.exp(-t * 2.6))
def water(d): t = T(d); y = filt(noise(d), 500, 6500) * (.8 + .2 * nz(filt(noise(d), None, 9))) + .6 * filt(noise(d), 180, 700); return nz(fade(y, .08, .12))
def heart(): y = np.zeros(int(.5 * SR)); a = thud(.3, 46); b = thud(.25, 52) * .7; y[:len(a)] += a; o = int(.2 * SR); y[o:o + len(b)] += b; return filt(y, None, 260)
def birds(f0): y = np.zeros(int(.7 * SR));  [y.__setitem__(slice(int(i * .16 * SR), int(i * .16 * SR) + int(.1 * SR)), glide(f0 * (1.1 - .05 * i), f0 * (.92 - .04 * i), .1, .05)) for i in range(3)]; return y
fx, amb, comic = np.zeros((2, N)), np.zeros((2, N)), np.zeros((2, N))
end = lambda n: ([v for v in sorted(C.values()) if v > C[n] + .01] + [DUR])[0]
def rel(n, u): return C[n] + u
# ---- outdoor air ----
air = fade(filt(noise(DUR), 200, 1100) * .02 + filt(noise(DUR), 3800, 7200) * .0035, .1, .3)
g = np.ones(N)
for n in ("s03", "s16", "s17", "s17b"): g[int(C[n] * SR):int(end(n) * SR)] = 0.0
g = uf(g, 1400); put(amb, air * g, 0, .8)
for n, u, f in (("s07", 1.2, 2900), ("s11", .4, 2500), ("s12", .5, 3100), ("s12", 2.3, 2700), ("s18b", .3, 2600), ("j5", .2, 3000), ("s20", 1.8, 2800)): put(amb, birds(f), rel(n, u), .028, rng.uniform(-.7, .7))
# ---- feet ----
def steps(n, T0, d, k=.3, off=.36, a=0, b=None, pan=0):
    e = end(n) if b is None else rel(n, b); t = rel(n, a + off * T0)
    while t < e: put(fx, slap(int(t * 10) % 3), t, k * rng.uniform(.8, 1.1), pan + rng.uniform(-.1, .1)); t += T0 / 2 / d
def gallop(n, T0, k=.16, a=0, b=None, pan=0, sp=1):
    e = end(n) if b is None else rel(n, b); t = rel(n, a)
    while t < e:
        for o, q in ((0, 1), (.09, .8), (.5, .9), (.61, 1)): put(fx, paw(), t + o * T0 / sp, k * q * (t + o * T0 < e), pan)
        t += T0 / sp
steps("s01", .6, 1, .32); gallop("s01", .43); steps("s04", .57, 1, .2); gallop("s04", .43, .22); steps("s05", .6, 1, .28); gallop("s05", .43, .22); steps("g1", .42, 1, .14); gallop("g1", .34, .26)
steps("s20", .44, 1, .22, a=2.24, b=3.3); steps("j2b", .56, 1, .28, b=2.35); gallop("j2b", .43, .2, b=2.35); steps("s12", 1.5, 1, .08); steps("s19", 1.0, 1, .13)
# ---- one by one ----
put(fx, bark(), rel("s01", .16), .34, -.4); put(fx, bark(1.06), rel("s01", .42), .34, -.35); put(fx, bark(.97), rel("s01", 1.12), .34, -.2)
put(fx, whoosh(.6, 300, 4200, .4), rel("s02", -.15), .4); put(fx, slap(), rel("s02", .05), .5); put(fx, glide(500, 1100, .5, .1, .05), rel("s02", .2), .035); put(fx, bark(.95), rel("s02", .75), .35, -.4)
put(fx, whoosh(.5, 120, 1800), rel("s03", -.2), .4); put(fx, thud(1.4, 44), rel("s03", 0), .5)
for u in (.45, .91, 1.36, 1.82, 2.27): put(fx, heart(), rel("s03", u - .1), .55)
put(fx, whoosh(.35, 400, 5000), rel("s04", -.12), .35); put(fx, pant(2.25, 2 / .43 * .5, 500, 2200), rel("s04", .02), .2); put(fx, growl(1.1), rel("s04", 1.0), .16)
put(fx, bark(), rel("s05", .3), .35, -.4); put(fx, bark(1.05), rel("s05", 1.3), .42, -.2); put(fx, bark(.95), rel("s05", 1.85), .48, -.1)
cr = filt(noise(2.7), 350, 2600) * (.8 + .2 * nz(filt(noise(2.7), None, 5))); put(amb, fade(nz(cr), .15, .1), C["g1"], .13); put(fx, whoosh(1.0, 200, 3800, .6), rel("g1", .75), .4, .3); put(fx, bell(1318, .5), rel("g1", .02), .03)
put(fx, pant(2.35, 1.5, 350, 1500), rel("j1", .08), .3, .1); put(fx, pant(2.4, 3.1), rel("j1", .05), .07, -.5); put(fx, glide(620, 820, .3, .3), rel("j1", .75), .06, -.5)
for i in range(6): put(fx, nz(filt(noise(.16), 700, 4200)) * np.linspace(1, .4, int(.16 * SR)), rel("s06", .02 + i * .1), .22 * (1 - i / 7)) # skid
put(fx, growl(2.3), rel("s06", .65), .2, .4); put(fx, slap(), rel("s06", 2.13), .42)
put(fx, growl(1.5), rel("s07", .1), .15, .4); put(fx, whoosh(.3, 500, 3000), rel("s07", .5), .12); put(fx, whoosh(.4, 300, 2000), rel("s07", 1.5), .12); put(fx, growl(1.9), rel("s08", .15), .28, -.2)
for u in (.3, 1.05, 1.8): put(fx, heart(), rel("s08", u), .3)
put(fx, growl(1.0), rel("s09", 0), .16, -.3); put(fx, popp(), rel("s09", 1.2), .7, .2); put(fx, thud(.8, 60), rel("s09", 1.21), .45, .2); put(fx, leaves(1.2), rel("s09", 1.22), .4, .2); put(fx, glide(560, 960, .28, .3), rel("s09", 1.75), .09, -.4)
put(fx, sniff(1.95), rel("s10", .1), .3)
put(fx, whoosh(.3, 200, 1600), rel("j5", .6), .1, .3); y = water(1.75); put(fx, filt(y, 1200, 5200), rel("j5", 1.2), .14); put(fx, glide(260, 170, .55, .4), rel("j5", 2.35), .06)
put(fx, fade(glide(420, 980, .6, .4, .02), .1, .3), rel("s11", .38), .09); put(fx, pant(.6, 1.2, 500, 2000), rel("s11", 1.1), .12); put(fx, nz(filt(noise(.03), 800, 3000)), rel("s11", 1.68), .12)
for i in range(16): put(fx, paw(), rel("s12", .1 + i * .155), .07 * (1 - i / 22), -.4 - i * .02)
put(fx, whoosh(.42, 250, 2600, .6), rel("j2", .12), .4); put(fx, growl(1.3), rel("j2", .3), .15, .4)
put(fx, glide(1150, 780, .22, .35), rel("j2b", .5), .1, -.2); put(fx, glide(1250, 760, .25, .35), rel("j2b", 1.35), .1, -.2); put(fx, whoosh(.8, 200, 3800, .85), rel("j2b", 2.35), .6)
put(fx, nz(filt(noise(.3), 600, 6000)) * np.exp(-T(.3) * 12), rel("j3", .02), .3); put(fx, thud(1.4, 40), rel("j3", .3), .9); put(fx, bell(392, 1.8), rel("j3", .3), .12); put(fx, bell(370, 1.8), rel("j3", .3), .1); put(fx, pant(1.4, 3.1), rel("j3", 1.0), .06, .4)
t = T(1.5); cri = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 26 * t) > 0) * ((t * 1.6) % 1 < .45); put(fx, fade(filt(cri, 2500, 6500), .1, .2), rel("j3", .95), .03, -.4)
put(fx, nz(filt(noise(.08), 300, 1800)) * np.exp(-T(.08) * 50), rel("j4", .1), .25); put(fx, growl(1.2), rel("j4", .3), .07, .4)
put(fx, bark(.92), rel("s13", .1), .5, -.4); put(fx, bark(.88, .24), rel("s13", .45), .45, -.3); put(fx, whoosh(1.4, 120, 2200, .5), rel("s13", .2), .4); put(fx, thud(1.2, 48), rel("s13", 2.2), .7)
put(fx, popp(), rel("s14", .12), .55); put(fx, thud(1.2, 42), rel("s14", .14), .8); put(fx, nz(filt(noise(.5), 150, 900)) * np.exp(-T(.5) * 9), rel("s14", .15), .3); put(fx, popp(), rel("s14", 1.12), .4); put(fx, sniff(.85), rel("s14", 1.7), .22, -.4)
put(fx, whoosh(.45, 300, 2400), rel("s15", .15), .15); put(fx, slap(), rel("s15", .8), .14)
for u in (.2, 1.0, 1.8): put(fx, heart(), rel("s15", u), .35)
put(fx, thud(1.2, 40), rel("s16a", .02), .5); put(fx, whoosh(.7, 150, 2600, .9), rel("s16a", 1.0), .4)
bub = np.zeros(int(1.9 * SR))
for i in range(26): p = glide(300 + 500 * rng.random(), 700 + 900 * rng.random(), .06, 0); o = int(rng.random() * 1.8 * SR); bub[o:o + len(p)] += p[:len(bub) - o] * rng.uniform(.3, 1)
put(fx, filt(bub, 200, 2400), rel("s16", 0), .06); put(fx, thud(1.6, 38), rel("s16", 0), .5)
rise = glide(110, 440, 2.6, .5); put(fx, fade(rise, .4, .05), rel("s17", .1), .05); put(fx, whoosh(2.7, 150, 2600, .95), rel("s17", 0), .2); put(fx, thud(1.6, 40), rel("s17", 2.62), .7)
for i in range(12): put(fx, nz(filt(noise(.03), 1500, 6000)), rel("s17", .2 + i * .2), .05, rng.uniform(-.4, .4))
for u in (0, .74, 1.48, 2.22): put(fx, heart(), rel("s17b", u), .6 * (1 - u / 4))
put(fx, glide(330, 60, .9, .4), rel("s17b", 1.75), .12); put(fx, thud(2.0, 34), rel("s17b", 2.35), .7)
put(fx, water(end("s18b") - C["s18"]), C["s18"], .15, .2)
for i in range(22): put(fx, nz(filt(noise(.14), 900, 4200) * np.hanning(int(.14 * SR))), rel("s18", .1 + i * .238), .06, -.1)
for i in range(9): put(fx, nz(filt(noise(.02), 2000, 6000)), rel("s18b", .1 + i * .25), .12, .3 if i % 2 else -.3) # clock ticks
put(fx, fade(filt(noise(.8), 300, 1500) * .2 + glide(90, 130, .8) * .2, .1, .2), rel("s19", .5), .15); put(fx, bell(988, 1.2), rel("s19", 1.0), .07); put(fx, bell(784, 1.4), rel("s19", 1.22), .07)
for u in (.15, .62): put(fx, slap(), rel("s20", u), .14)
put(fx, pant(3.0, 3.1), rel("s20", .1), .05, .2); put(fx, nz(noise(.05)) * 0, 0, 0); put(fx, glide(420, 980, .16, .3), rel("s20", 1.14), .07); put(fx, thud(.5, 70), rel("s20", 1.14), .25)
put(fx, whoosh(.55, 300, 4500, .35), rel("s20", 2.18), .55); put(fx, slap(), rel("s20", 3.2), .3, .1); put(fx, bark(1.05), rel("s20", 3.52), .3, .15)
for n in ("s02", "s05", "s06", "s08", "s10", "s13", "s15", "s18", "s19"): put(fx, whoosh(.22, 500, 5000, .7), C[n] - .14, .13)
# ---- music ----
def load(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout; return np.frombuffer(r, np.float32).reshape(-1, 2).T.astype(float)
M = load(sys.argv[2]); music = np.zeros((2, N))
def seg(a, b, src, g=1, fo=.12, lp=None):
    y = M[:, int(src * SR):int((src + b - a + fo) * SR)].copy(); y = np.stack([filt(c, None, lp) for c in y]) if lp else y; y = fade(y, .01, fo); i = int(a * SR); j = min(N, i + y.shape[1]); music[:, i:j] += y[:, :j - i] * g
seg(0, C["g1"], .6); seg(C["g1"], C["j1"], 24.6); seg(C["s06"], C["j5"], 16.6); seg(C["s11"], C["j2"], 32.6); seg(C["j2"], C["j3"], 40.6, 1, .02); seg(C["s13"], C["s16"], 8.6); seg(C["s16"], C["s18b"], 32.6); seg(C["s19"], DUR - .6, 48.6, 1, .6)
def tune(n, notes, st, g=.2):
    for i, m in enumerate(notes):
        if m: put(comic, pluck(m), rel(n, .05 + i * st), g * (1 if i % 2 == 0 else .7), -.15 if i % 2 else .15)
tune("j1", [50, 57, 53, 57, 50, 57, 53, 57, 49, 45], .245); tune("j5", [50, 0, 57, 58, 57, 0, 53, 0, 50, 0, 49, 45], .245); tune("j4", [50, 57, 53, 57, 49, 57, 45, 50], .245); tune("s18b", [50, 57, 53, 57, 52, 57, 53, 45, 50], .245)
# ---- voice ----
with wave.open(sys.argv[1]) as f: v = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(float) / 32768; vr = f.getframerate(); assert f.getnchannels() == 1
v = filt(resample_poly(v, SR, vr), 75); v = v + .22 * filt(v, 3000); vo = np.pad(fade(v, .003, .03), (0, max(0, N - len(v))))[:N]
env = np.sqrt(fftconvolve(vo ** 2, np.ones(int(.03 * SR)) / (.03 * SR), "same").clip(0)); vo *= uf(np.where(env > .12, (.12 / env.clip(1e-6)) ** .35, 1), 480); vo *= .135 / np.sqrt((vo ** 2)[env > .02].mean())
talk = uf((env > .012).astype(float), int(.28 * SR)); music *= .1 / np.sqrt((music[:, np.abs(music[0]) > 1e-4] ** 2).mean()); duck, dfx = 1 - .5 * talk, 1 - .45 * talk
m2, f2 = music * duck + comic * dfx, (fx * .62 + amb) * dfx; mix = np.stack([filt(q, 28) for q in m2 + f2 + vo]); mix = fade(mix, 0, .25)
def save(p, y):
    with wave.open(p, "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(y, -1, 1).T * 32767).astype("<i2").tobytes())
def lufs(p): return [float(re.findall(k, subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1]) for k in (r"I:\s+(-?[\d.]+) LUFS", r"Peak:\s+(-?[\d.]+) dBFS")]
out = f"{R}/renders/mix.wav"; gain = 1.0
for _ in range(4): y = mix * gain; pk = np.maximum(np.abs(y[0]), np.abs(y[1])); y = y * uf(np.minimum(1, .8 / mx(pk, 481).clip(1e-6)), 481); save(out, y); L, P = lufs(out); print("LUFS", L, "peak", P); gain *= 10 ** ((-14 - L) / 20)
for n, y in (("music", m2), ("fx", f2), ("voice", np.stack([vo, vo]))): print(n.ljust(6), " ".join(f"{20 * np.log10(np.sqrt((y[:, int(t * SR):int((t + 4) * SR)] ** 2).mean()) + 1e-9):4.0f}" for t in range(0, int(DUR) - 3, 4)))
bd = lambda y: filt(y, 300, 4000); vb, ob = bd(vo), bd((m2 + f2).mean(0)); low = []
for t in np.arange(0, DUR - .6, .5):
    a, b = int(t * SR), int((t + .5) * SR)
    if talk[a:b].mean() > .7: low.append((round(float(20 * np.log10(np.sqrt((vb[a:b] ** 2).mean()) / np.sqrt((ob[a:b] ** 2).mean() + 1e-12))), 1), float(t)))
print("voice least clear (dB above the rest, s):", sorted(low)[:12])
SB = [(float(a), float(e) if e else None) for a, e in re.findall(r'\[([\d.]+), "[^"]+"(?:, ([\d.]+))?\]', js)]; SB = [(a, e or SB[i + 1][0]) for i, (a, e) in enumerate(SB)]; print("spoken without subtitle at", [round(float(t), 2) for t in np.arange(0, 74.3, .1) if env[int(t * SR)] > .03 and not any(a - .1 <= t <= b + .12 for a, b in SB)])

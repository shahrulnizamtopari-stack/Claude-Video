#!/usr/bin/env python3
"""Music bed + sound-effects bed for kuiz-malaysia-video, synthesised from code (no third-party audio).

assets/music.wav: curious quiz bed, D minor, 100 BPM (pluck arps + pad + light groove), more drive from level 5,
                  dips under every 3-2-1 countdown and swells back on the answer.
assets/sfx.wav:   every sound sits on a visible action (times from tools/timing.json).
Run after tools/build.py:  python3 tools/make_audio.py
"""
import json, os, wave
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = json.load(open(os.path.join(ROOT, "tools", "timing.json")))
SR = 48000
TOTAL = T["total"]; RE = T["rehat"]; OU = T["outro"]
N = int(SR * TOTAL)
rng = np.random.default_rng(11)
F = 0.033


def write(path, x, stereo=False):
    x = np.clip(x, -1, 1)
    st = np.stack([x, x], 1) if (stereo and x.ndim == 1) else x
    with wave.open(path, "wb") as w:
        w.setnchannels(2 if st.ndim == 2 else 1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())


def hz(m): return 440 * 2 ** ((m - 69) / 12)
def add(buf, x, t, g=1.0):
    i = int(t * SR)
    if i < 0 or i >= len(buf): return
    x = x[: len(buf) - i]; buf[i:i + len(x)] += g * x
def lp(x, fc):
    a = 1 - np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y
def env(n, att, rel):
    e = np.ones(n); a = int(att * SR); r = int(rel * SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if r: e[-r:] *= np.linspace(1, 0, r) ** 2
    return e


# ------------------------------------------------------------------ music
BPM = 100; BEAT = 60 / BPM
def pluck(f, d=.6, v=.3):
    t = np.arange(int(d * SR)) / SR
    s = np.sin(2*np.pi*f*t) + .4*np.sin(2*np.pi*2*f*t)*np.exp(-t*12) + .15*np.sin(2*np.pi*3*f*t)*np.exp(-t*20)
    return v * s * np.exp(-t*6) * np.minimum(1, t*600)
def pad(fs, d, v=.08):
    t = np.arange(int(d * SR)) / SR
    s = sum(np.sin(2*np.pi*f*t + k) + .5*np.sin(2*np.pi*f*1.003*t) for k, f in enumerate(fs))
    return v * s * env(len(t), .6, .8)
def kick(v=.6):
    t = np.arange(int(.25*SR))/SR; f = 48 + 90*np.exp(-t*35)
    return v*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*14)
def hat(v=.05):
    t = np.arange(int(.05*SR))/SR
    return v*np.diff(rng.standard_normal(len(t)), prepend=0)*np.exp(-t*90)
def snare(v=.18):
    t = np.arange(int(.18*SR))/SR
    return v*(np.diff(rng.standard_normal(len(t)), prepend=0)*.7 + .5*np.sin(2*np.pi*190*t))*np.exp(-t*26)

def music():
    mel, rhy, pd = np.zeros(N), np.zeros(N), np.zeros(N)
    prog = [(50, [62, 65, 69]), (46, [58, 62, 65]), (48, [60, 64, 67]), (45, [57, 61, 64])]  # Dm Bb C A
    bars = int(TOTAL / (4 * BEAT)) + 1
    hard = T["scenes"][[s[0] for s in T["scenes"]].index("l5")][1]
    for b in range(bars):
        root, ch = prog[b % 4]; t0 = b * 4 * BEAT
        add(pd, pad([hz(m) for m in ch], 4 * BEAT + .6, .035), t0)
        add(rhy, pluck(hz(root - 12), 1.4, .32), t0)
        add(rhy, pluck(hz(root - 12), .8, .2), t0 + 2.5 * BEAT)
        arp = [ch[0], ch[1], ch[2], ch[1] + 12, ch[2], ch[1], ch[0] + 12, ch[2]]
        for e, m in enumerate(arp):
            add(mel, pluck(hz(m + 12), .45, .09 if e % 2 else .13), t0 + e * BEAT / 2)
        if t0 >= T["scenes"][1][1]:
            for q in range(4):
                if q in (0, 2): add(rhy, kick(.42), t0 + q * BEAT)
                for e in range(2): add(rhy, hat(.03 if e else .045), t0 + q * BEAT + e * BEAT / 2)
                if t0 >= hard and q in (1, 3): add(rhy, snare(.12), t0 + q * BEAT)
    x = mel + rhy + pd
    t = np.arange(N) / SR
    h1 = T["scenes"][1][1]
    keys = [(0, 0), (.3, .75), (h1 - .2, .75), (h1 + .1, 1)]
    for L in T["levels"]:
        c0, ans = L["cnt"][0], L["ans"]
        keys += [(c0 - .15, 1), (c0 + .05, .25), (ans - .05, .25), (ans + .25, 1)]
    l5 = T["scenes"][[x[0] for x in T["scenes"]].index("l5")][1]
    keys += [(RE + .05, 1), (RE + .25, .55), (l5 - .2, .55), (l5 + .05, 1.1), (OU - .05, 1.1), (OU + .25, .8), (TOTAL - 1.7, .8), (TOTAL - .05, 0)]
    keys.sort()
    g = np.interp(t, [k[0] for k in keys], [k[1] for k in keys])
    x = x * g
    for m in (62, 65, 69, 74):
        add(x, pluck(hz(m), 1.4, .12), TOTAL - 2.0)
    x = x / np.max(np.abs(x)) * .6
    d = int(.012 * SR)
    write(os.path.join(ROOT, "assets", "music.wav"), np.stack([x, np.concatenate([np.zeros(d), x[:-d]])], 1))


# ------------------------------------------------------------------ sfx
out = np.zeros(N)
def noise(d): return rng.standard_normal(int(d * SR))
def tone(f, d, att=.003, rel=None):
    n = int(d*SR); tt = np.arange(n)/SR
    return np.sin(2*np.pi*f*tt) * env(n, att, rel if rel is not None else d*.8)
def whoosh(d=.4):
    n = int(d*SR); s = noise(d); tt = np.arange(n)/SR
    s = lp(s, 2800) - lp(s, 300)
    return s * np.sin(np.pi*np.clip(tt/d, 0, 1))**2 * 1.4
def pop(f0=620):
    d = .1; n = int(d*SR); tt = np.arange(n)/SR
    return np.sin(2*np.pi*(f0*np.exp(-tt*28) + 200)*tt) * env(n, .001, .09) * .7
def tock(f=1150):
    d = .12; n = int(d*SR); tt = np.arange(n)/SR
    return (np.sin(2*np.pi*f*tt) + .5*np.sin(2*np.pi*f*2.7*tt)) * np.exp(-tt*45) * .6
def impact(d=.7):
    s = lp(noise(d), 700) * env(int(d*SR), .002, d*.9)
    n = int(d*SR); tt = np.arange(n)/SR
    sub = np.sin(2*np.pi*(80*np.exp(-tt*4) + 40)*tt) * env(n, .002, d*.85)
    return s*1.1 + sub
def correct():
    """Bright three-note 'betul' chime."""
    a = np.zeros(int(1.2*SR))
    for k, f in enumerate((880, 1108.7, 1318.5)):
        b = tone(f, .9, .002, .85) + .3 * tone(f * 2, .9, .002, .85)
        i = int(k * .07 * SR); a[i:i + len(b)] += b * .3
    return a
def riser(d=1.9):
    n = int(d*SR); tt = np.arange(n)/SR
    f = 200 + 1400*(tt/d)**2
    s = np.sin(2*np.pi*np.cumsum(f)/SR)*.25 + (lp(noise(d), 4000) - lp(noise(d), 600))*.5*(tt/d)
    return s * (tt/d)**1.5
def brush(d=.3):
    n = int(d*SR); tt = np.arange(n)/SR
    s = lp(noise(d), 5000) - lp(noise(d), 1500)
    return s * np.sin(np.pi*tt/d)**2 * .5
def step():
    d = .09; n = int(d*SR); tt = np.arange(n)/SR
    return lp(noise(d), 500) * np.exp(-tt*40) * 1.2

scenes = {s[0]: s[1] for s in T["scenes"]}
# cuts
for sid, st in scenes.items():
    if st > 0: add(out, whoosh(), st - .22, .5)
# hook: opening swell, footsteps, keyword pops
add(out, impact(1.0), 0.02, .35)
for k in range(int((T["scenes"][1][1] - .6) / .48)): add(out, step(), .3 + k * .48, .25)
for t in T["hook_keys"]: add(out, pop(520), t + F, .7)
# levels
for L in T["levels"]:
    add(out, impact(.6), L["lvl"] - .05, .55)
    add(out, brush(), L["lvl"] + .12, .8)
    add(out, whoosh(.3), L["qs"] - .25, .35)
    for i in range(4): add(out, pop(700 + 60*i), L["qs"] - .22 + .18 + i*.08 + .08, .4)
    for t in L["cnt"]: add(out, tock(), t, 1.0)
    for k in range(int((L["ans"] - L["cnt"][0]) / .25)): add(out, tock(2400), L["cnt"][0] + .125 + k*.25, .18)
    add(out, correct(), L["ans"] + F, 1.0)
    add(out, impact(.4), L["ans"] + F, .3)
    for t, _ in L["notes"]: add(out, pop(900), t, .45)
# break: riser into the last three
L5 = T["scenes"][[x[0] for x in T["scenes"]].index("l5")][1]
add(out, riser(), L5 - 1.9, .7)
for k in range(8): add(out, step(), RE + .15 + k * .48, .22)
# outro: bubble pop, send whoosh, end button
add(out, pop(480), OU + .45 + F, 1.0)
add(out, whoosh(.35), T["send"], .45)
add(out, impact(.8), TOTAL - 2.0, .35)

if __name__ == "__main__":
    music()
    pk = np.max(np.abs(out)); o = out / pk * .85
    write(os.path.join(ROOT, "assets", "sfx.wav"), o)
    print("ok", round(float(pk), 2))

"""audio.py - voice + soft music + event SFX, all made with numpy -> mix.wav (stereo, peak < -1 dB)."""
import os, subprocess, wave
import numpy as np
from align import ws

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
rng = np.random.default_rng(3)

def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "voice_tight.wav"), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    v = np.frombuffer(raw, np.float32).astype(np.float64)
    rms = np.sqrt(np.mean(v[np.abs(v) > 0.01] ** 2))
    return v * (0.16 / rms)

def note(f): return 440.0 * 2 ** ((f - 69) / 12)

def pad(freqs, dur, amp=0.05):
    t = np.arange(int(dur * SR)) / SR
    s = np.zeros_like(t)
    for f in freqs:
        for det in (-0.12, 0.0, 0.11):
            ff = note(f + det * 0.1)
            s += np.sin(2 * np.pi * ff * t + rng.random() * 6) * 0.6 + 0.25 * np.sin(4 * np.pi * ff * t)
    env = np.minimum(1, t / 0.9) * np.minimum(1, (dur - t) / 0.9)
    return s * env * amp / len(freqs)

def pluck(f, dur=1.6, amp=0.14):
    n = int(dur * SR); p = int(SR / note(f))
    buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.996
    return out * amp

def music(total):
    out = np.zeros(int(total * SR) + SR)
    # four warm chords: Dmaj9, Bm9, Gmaj9, Aadd9 (slow, 4 s each)
    chords = [[50, 57, 61, 64, 66], [47, 54, 57, 61, 62], [43, 50, 54, 57, 59], [45, 52, 57, 59, 61]]
    plk = {}
    t = 0.0; ci = 0; step = 4.0
    while t < total:
        ch = chords[ci % 4]
        seg = pad(ch, step + 0.9)
        i0 = int(t * SR); out[i0:i0 + len(seg)] += seg[:len(out) - i0]
        arp = [ch[1] + 12, ch[2] + 12, ch[3] + 12, ch[4] + 12, ch[3] + 12, ch[2] + 12, ch[4] + 12, ch[3] + 12]
        for k, n in enumerate(arp):
            if n not in plk: plk[n] = pluck(n)
            s = plk[n]; j0 = int((t + k * step / 8) * SR)
            if j0 < len(out): out[j0:j0 + len(s)] += s[:len(out) - j0] * 0.55
        t += step; ci += 1
    fade = np.ones(len(out)); fl = int(3.0 * SR); e = int(total * SR)
    fade[e - fl:e] = np.linspace(1, 0, fl); fade[e:] = 0
    fade[:int(0.8 * SR)] = np.linspace(0, 1, int(0.8 * SR))
    return out * fade

def sfx_pop():
    t = np.arange(int(0.12 * SR)) / SR
    f = 900 * np.exp(-t * 18) + 380
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 32) * 0.22

def sfx_tick():
    t = np.arange(int(0.03 * SR)) / SR
    return np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 180) * 0.06

def sfx_coin():
    t = np.arange(int(0.5 * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((3150, 9), (4720, 12), (6300, 16), (2100, 7)))
    return s * 0.05

def sfx_chime():
    t = np.arange(int(1.6 * SR)) / SR
    s = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((1318, 1, 2.5), (1976, .6, 3), (2637, .35, 4), (3951, .2, 6)))
    return s * 0.07

def sfx_thud():
    t = np.arange(int(0.45 * SR)) / SR
    s = np.sin(2 * np.pi * (70 + 60 * np.exp(-t * 25)) * t) * np.exp(-t * 9) + rng.normal(0, 1, len(t)) * np.exp(-t * 60) * 0.3
    return s * 0.35

def sfx_boom():
    t = np.arange(int(1.2 * SR)) / SR
    s = np.sin(2 * np.pi * (38 + 70 * np.exp(-t * 14)) * t) * np.exp(-t * 3.2)
    s += rng.normal(0, 1, len(t)) * np.exp(-t * 40) * 0.25
    return s * 0.55

def pulse(total, t0, t1, bpm=100):
    out = np.zeros(int(total * SR) + SR)
    k = np.arange(int(0.25 * SR)) / SR
    kick = np.sin(2 * np.pi * (48 + 50 * np.exp(-k * 30)) * k) * np.exp(-k * 14) * 0.32
    t = t0
    while t < t1:
        i = int(t * SR); out[i:i + len(kick)] += kick; t += 60 / bpm
    fade = np.clip((t1 - np.arange(len(out)) / SR) / 0.6, 0, 1)
    return out * fade

SFX = dict(pop=sfx_pop, tick=sfx_tick, coin=sfx_coin, chime=sfx_chime, thud=sfx_thud, boom=sfx_boom)

def events():
    import anim
    return anim.sfx_events()

def build(total=None):
    if total is None:
        import anim; total = anim.T("end")
    v = load_voice()
    n = int(total * SR) + SR
    mix = np.zeros(n)
    mix[:len(v)] += v
    m = music(total)
    # duck music a little under the voice
    env = np.convolve(np.abs(np.pad(v, (0, max(0, n - len(v))))[:n]), np.ones(4410) / 4410, "same")
    duck = 1 - 0.35 * np.clip(env / 0.08, 0, 1)
    mix += m[:n] * 0.6 * duck
    import anim
    mix += pulse(total, anim.T("tak1"), anim.T("dan1"))[:n]
    mix += pulse(total, anim.T("t1893"), anim.T("laos"), bpm=92)[:n] * 0.8
    mix += pulse(total, anim.T("t1909"), anim.T("patani"), bpm=84)[:n] * 0.7
    mix += pulse(total, anim.T("lebih"), anim.T("dan6"), bpm=76)[:n] * 0.6
    for kind, t in events():
        s = SFX[kind](); i = int(t * SR)
        if 0 <= i < n: mix[i:i + len(s)] += s[:n - i]
    mix = mix[:int(total * SR)]
    st = np.stack([mix, mix], 1)
    # tiny stereo width on music only is skipped; peak under -1 dB
    pk = np.abs(st).max(); st *= (10 ** (-1.2 / 20)) / pk
    with wave.open(os.path.join(HERE, "mix.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())
    print("mix.wav", round(total, 2), "s, peak", round(20 * np.log10(np.abs(st).max()), 2), "dB")

if __name__ == "__main__":
    build()

"""Edit decision list for the ClearLab Sulfur edit (PUNCH style).

Each dialogue segment = (id, source clip, in, out) in source seconds.
Segments are laid end to end on the timeline; the voice track is built from them.
Run:  python3 tools/edl.py   -> writes assets/audio/voice.wav and tools/edl.json
"""
import json, subprocess, os, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOOT = os.path.join(ROOT, "assets/footage")

SEGMENTS = [
    ("H1", "th1_hook", 0.05, 0.74),   # Korang tahu tak,
    ("H2", "th1_hook", 1.40, 4.56),   # kat kulit kita ni ada hama halus yang mata kasar tak nampak?
    ("H3", "th1_hook", 4.85, 7.72),   # Badan selalu gatal, berminyak, naik bintik kecil?
    ("A1", "thA", 0.08, 1.22),        # Peluh, minyak,
    ("A2", "thA", 1.48, 2.98),        # sel kulit mati terperangkap.
    ("A3", "thA", 3.52, 4.48),        # Itu yang hama suka.
    ("A4", "thA", 4.80, 6.18),        # Sabun biasa kadang tak cukup.
    ("A5", "thA", 6.55, 9.05),        # Sebab tu ramai dah tukar ke ClearLab Sulfur ni.
    ("C1", "thC", 0.05, 0.96),        # Sabun sulfur,
    ("C2", "thC", 1.12, 2.06),        # 3 dalam 1.
    ("C3", "thC", 2.24, 3.38),        # Bantu bersihkan hama,
    ("C4", "thC", 3.44, 4.10),        # kawal minyak,
    ("C5", "thC", 4.30, 5.36),        # kurangkan rasa gatal.
    ("C6", "thC", 5.82, 6.44),        # Pam sikit,
    ("C7", "thC", 6.48, 7.22),        # buih lembut,
    ("C8", "thC", 7.80, 8.30),        # bilas.
    ("C9", "thC", 8.75, 9.60),        # Kulit rasa segar.
    ("B1", "thB", 0.07, 2.10),        # Gunakan masa mandi seperti sabun biasa.
    ("B2", "thB", 2.70, 3.50),        # Kulit sensitif,
    ("B3", "thB", 3.84, 4.78),        # cuba sikit dulu,
    ("B4", "thB", 4.98, 5.90),        # elak kena mata.
    ("B5", "thB", 6.58, 7.12),        # Nak cuba?
    ("B6", "thB", 7.62, 8.92),        # Tekan beg kuning di bawah ini.
]
FADE = 0.012  # de-click fade at every cut
SNAP = 0.06   # each cut moves to the quietest 20 ms window within +-SNAP s


def snap(clip, t):
    """Quietest 20 ms window near t in the clip's audio."""
    import numpy as np
    if clip not in _AUD:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(FOOT, clip + ".mp4"), "-ac", "1", "-ar", "16000",
                              "-f", "s16le", "-"], capture_output=True).stdout
        _AUD[clip] = np.frombuffer(raw, np.int16).astype(float)
    a, best, bt = _AUD[clip], None, t
    for k in range(-int(SNAP * 100), int(SNAP * 100) + 1):
        c = t + k / 100
        i = int(c * 16000)
        if i < 0 or i + 320 > len(a):
            continue
        e = float((a[i:i + 320] ** 2).mean())
        if best is None or e < best:
            best, bt = e, c
    return round(bt, 2)


_AUD = {}


def build():
    out, t = [], 0.0
    for sid, clip, a, b in SEGMENTS:
        a, b = (snap(clip, a) if a > 0.05 else a), snap(clip, b)
        out.append(dict(id=sid, clip=clip, src_in=a, src_out=b, start=round(t, 3), dur=round(b - a, 3)))
        t += b - a
    total = round(t, 3)
    tmp = tempfile.mkdtemp()
    # 1) per-source loudness normalisation so all takes match
    norm = {}
    for clip in sorted({s[1] for s in SEGMENTS}):
        p = os.path.join(tmp, clip + ".wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(FOOT, clip + ".mp4"), "-ac", "1", "-ar", "48000",
                        "-af", "highpass=f=80,afftdn=nr=10:nf=-42:tn=1,loudnorm=I=-16:TP=-2:LRA=9", p], check=True)
        norm[clip] = p
    # 2) cut + concat
    inputs, filt = [], []
    for i, s in enumerate(out):
        inputs += ["-i", norm[s["clip"]]]
        d = s["dur"]
        filt.append(f"[{i}:a]atrim={s['src_in']}:{s['src_out']},asetpts=PTS-STARTPTS,"
                    f"afade=t=in:d={FADE},afade=t=out:st={d - FADE:.3f}:d={FADE}[s{i}]")
    filt.append("".join(f"[s{i}]" for i in range(len(out))) + f"concat=n={len(out)}:v=0:a=1,"
                "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,alimiter=limit=0.89[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", "[v]",
                    "-ar", "48000", os.path.join(ROOT, "assets/audio/voice.wav")], check=True)
    # 3) bring the whole voice track to about -14 LUFS (TikTok-loud, no pumping)
    v = os.path.join(ROOT, "assets/audio/voice.wav")
    r = subprocess.run(["ffmpeg", "-i", v, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    integ = float(r.split("Integrated loudness:")[1].split("I:")[1].split("LUFS")[0])
    tmpv = os.path.join(tmp, "v.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-af", f"volume={-14 - integ:.2f}dB,alimiter=limit=0.89:level=false",
                    tmpv], check=True)
    os.replace(tmpv, v)
    print(f"voice: {integ:.1f} LUFS -> -14")
    json.dump(dict(total=total, segments=out), open(os.path.join(ROOT, "tools/edl.json"), "w"), indent=1)
    for s in out:
        print(f"{s['id']}  T {s['start']:6.2f} – {s['start'] + s['dur']:6.2f}   {s['clip']} {s['src_in']}–{s['src_out']}")
    print("total", total)


if __name__ == "__main__":
    build()

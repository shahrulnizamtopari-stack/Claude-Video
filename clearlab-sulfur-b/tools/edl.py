"""Edit decision list for the ClearLab Sulfur version B edit (PUNCH style).

Each dialogue segment = (id, source clip, in, out) in source seconds.
Segments are laid end to end on the timeline; the voice track is built from them.
Run:  python3 tools/edl.py   -> writes assets/audio/voice.wav and tools/edl.json
"""
import json, subprocess, os, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOOT = os.path.join(ROOT, "assets/footage")

SEGMENTS = [
    ("H1", "th1", 0.12, 0.55),   # Tahu tak?
    ("H2", "th1", 0.88, 2.18),   # Malam masa korang tidur,
    ("H3", "th1", 2.55, 5.02),   # ada hama halus merayap keluar kat kulit korang?
    ("H4", "th1", 5.93, 7.08),   # Dia makan minyak kulit,
    ("H5", "th1", 7.35, 8.70),   # duduk dalam liang roma.
    ("Y1", "thY", 0.50, 2.08),   # Hampir semua orang dewasa ada.
    ("Y2", "thY", 2.52, 3.33),   # Kulit berminyak,
    ("Y3", "thY", 3.47, 4.62),   # peluh tak cuci bersih,
    ("Y4", "thY", 5.08, 6.10),   # itu yang hama suka.
    ("Y5", "thY", 6.47, 8.92),   # Sebab tu ramai tukar ke ClearLab Sulfur ni.
    ("X1", "thX", 0.08, 0.92),   # Sabun sulfur,
    ("X2", "thX", 1.20, 2.08),   # 3 dalam 1.
    ("X3", "thX", 2.52, 3.68),   # Bantu bersihkan hama,
    ("X4", "thX", 3.90, 4.52),   # kawal minyak,
    ("X5", "thX", 4.70, 5.82),   # kurangkan rasa gatal.
    ("X6", "thX", 6.35, 7.28),   # Guna masa mandi,
    ("X7", "thX", 7.45, 8.18),   # buih lembut,
    ("X8", "thX", 8.68, 9.55),   # kulit rasa segar.
    ("F1", "th4", 0.12, 0.88),   # Kulit sensitif,
    ("F2", "th4", 1.08, 2.72),   # cuba sikit dulu, elak kena mata.
    ("F3", "th4", 2.95, 5.22),   # Jangan bagi hama selesa sangat kat kulit korang.
    ("F4", "th4", 5.50, 6.82),   # Tekan beg kuning kat bawah ni.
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

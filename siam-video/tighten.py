"""tighten.py - shorten long pauses and speed the voice up a little -> voice_tight.wav; remap words.json."""
import json, os, subprocess, wave
import numpy as np
import align

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
KEEP = 0.16      # pause length kept between phrases (s)
TEMPO = 1.06

def main():
    import fix_words; words = fix_words.build()           # phrase anchors on the original voice
    json.dump(words, open(os.path.join(HERE, "words_orig.json"), "w"))
    db = align.envelope()
    ps, t_on, t_off = align.pauses(db, min_len=0.22)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "voice.wav"), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    v = np.frombuffer(raw, np.float32)
    # keep segments; each long pause shrinks to KEEP (cut its middle, with short crossfades)
    keep = []; cur = max(0.0, t_on - 0.05)
    for a, b in ps:
        cut0 = a + KEEP / 2; cut1 = b - KEEP / 2
        if cut1 > cut0:
            keep.append((cur, cut0)); cur = cut1
    keep.append((cur, min(len(v) / SR, t_off + 0.25)))
    out = []; tmap = []; tn = 0.0; fade = int(0.008 * SR)
    for a, b in keep:
        seg = v[int(a * SR):int(b * SR)].copy()
        seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
        out.append(seg); tmap.append((a, b, tn)); tn += len(seg) / SR
    y = np.concatenate(out)
    tmp = os.path.join(HERE, "cache", "voice_cut.wav")
    with wave.open(tmp, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-af", f"atempo={TEMPO}", os.path.join(HERE, "voice_tight.wav")], check=True)
    def remap(t):
        for a, b, n0 in tmap:
            if t <= b: return (n0 + max(0.0, t - a)) / TEMPO
        a, b, n0 = tmap[-1]; return (n0 + (t - a)) / TEMPO
    nw = [dict(w=x["w"], s=round(remap(x["s"]), 3), e=round(remap(x["e"]), 3)) for x in words]
    json.dump(nw, open(os.path.join(HERE, "words.json"), "w"), ensure_ascii=False, indent=0)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(HERE, "voice_tight.wav")], capture_output=True, text=True).stdout)
    print(f"voice {len(v) / SR:.2f}s -> {dur:.2f}s ; last word ends {nw[-1]['e']:.2f}s")

if __name__ == "__main__":
    main()

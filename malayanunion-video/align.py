"""align.py - word times from the voice: known script + pauses in the audio (Whisper model host is blocked here).
Writes words.json [{"w","s","e"}] and provides ws(word, n)."""
import json, re, os, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = """Tahun sembilan belas empat puluh enam, sembilan Raja Melayu hilang kuasa. Bukan kerana perang. Tapi kerana sehelai kertas.
Oktober sembilan belas empat puluh lima. Wakil British, Harold MacMichael, datang ke Johor. Dalam dua bulan, dia kumpul tandatangan sembilan Raja. Ada yang dikatakan diberi tekanan: tandatangan, atau disiasat kerana bekerjasama dengan Jepun.
Satu April sembilan belas empat puluh enam, Malayan Union lahir. Sembilan negeri, Pulau Pinang dan Melaka disatukan. Kuasa Raja-raja diserah kepada Mahkota British. Yang tinggal, cuma hal agama dan adat.
Tapi rakyat tak diam. Sebulan sebelum itu, empat puluh satu persatuan Melayu berhimpun di Kampung Baru. Hari Gabenor British dilantik, Raja-raja boikot. Orang Melayu ikat kain putih, tanda berkabung.
Sebelas Mei, Amno ditubuhkan di Johor Bahru.
British akhirnya mengalah. Satu Februari sembilan belas empat puluh lapan, Malayan Union dibubarkan, diganti Persekutuan Tanah Melayu. Kedudukan Raja-raja dikembalikan.
Dua puluh dua bulan saja. Tapi dari bantahan itulah, jalan ke Merdeka bermula. Sembilan tahun kemudian, sembilan belas lima puluh tujuh."""

def syl(w):
    w = w.lower()
    if w in ("macmichael",): return 3
    if w in ("union",): return 3
    w = re.sub(r"(ai|au|oi)(?![aeiou])", "A", w)
    return max(1, len(re.findall(r"[aeiouA]", w)))

def envelope():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "voice.wav"), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32)
    rms = np.sqrt(np.convolve(a ** 2, np.ones(400) / 400, "same")[::160])
    return 20 * np.log10(rms + 1e-6)

def pauses(db, min_len=0.08, rel=30):
    sp = db > db.max() - rel
    out = []; i = 0; n = len(sp)
    while i < n:
        if not sp[i]:
            j = i
            while j < n and not sp[j]: j += 1
            if (j - i) * 0.01 >= min_len: out.append((i * 0.01, j * 0.01))
            i = j
        else:
            i += 1
    on = np.argmax(sp) * 0.01; off = (n - np.argmax(sp[::-1])) * 0.01
    return out, on, off

def phrases():
    """[(words, kind)] kind = what ends the phrase: '.' sentence, ',' comma"""
    out = []
    for m in re.finditer(r"([^.,:?]+)([.,:?])", SCRIPT.replace("\n", " ")):
        ws_ = re.findall(r"[A-Za-z']+", m.group(1))
        if ws_: out.append((ws_, "." if m.group(2) in ".?" else ","))
    return out

def build():
    db = envelope()
    ps, t_on, t_off = pauses(db)
    ps = [p for p in ps if p[0] > t_on + 0.05 and p[1] < t_off - 0.05]
    PH = phrases(); K = len(PH)
    sy = np.array([sum(syl(w) for w in ph) for ph, _ in PH], float)
    cs = np.concatenate([[0], np.cumsum(sy)])
    # boundary points: start, every pause, end
    B = [(t_on, t_on)] + ps + [(t_off, t_off)]
    P = len(B)
    plen = [b - a for a, b in B]
    best = None
    speech = (t_off - t_on) - sum(plen[1:-1]) * 0.7
    for rs in np.linspace(0.85, 1.15, 16):
        rate = speech / cs[-1] * rs                      # seconds per syllable
        INF = 1e18
        cost = np.full((K + 1, P), INF); back = {}
        cost[0, 0] = 0
        for k1 in range(1, K + 1):
            for j in range(1, P):
                if k1 < K and j == P - 1: continue
                if k1 == K and j != P - 1: continue
                for k0 in range(max(0, k1 - 5), k1):
                    for i in range(max(0, j - 7), j):
                        c0 = cost[k0, i]
                        if c0 >= INF: continue
                        d = B[j][0] - B[i][1]
                        if d <= 0: continue
                        s = cs[k1] - cs[k0]
                        c = ((d - s * rate) / (0.25 + 0.12 * s * rate)) ** 2
                        c += sum(plen[i + 1:j]) * 18                     # pauses skipped inside the span
                        c += sum(2.5 if PH[k][1] == "." else 0.6 for k in range(k0, k1 - 1))  # punctuation with no pause
                        if PH[k1 - 1][1] == "." : c -= 1.5 * min(plen[j], 0.5)
                        if c0 + c < cost[k1, j]: cost[k1, j] = c0 + c; back[(k1, j)] = (k0, i)
        tot = cost[K, P - 1]
        if best is None or tot < best[0]:
            path = []; st = (K, P - 1)
            while st != (0, 0):
                pv = back[st]; path.append((pv, st)); st = pv
            best = (tot, path[::-1], rate)
    _, path, rate = best
    words = []; spans = []
    for (k0, i), (k1, j) in path:
        a, b = B[i][1], B[j][0]
        inner = [p for p in ps if p[0] > a + 0.05 and p[1] < b - 0.05]
        # phrases inside the span: share time by syllables, snapping inner commas to inner pauses
        tot = cs[k1] - cs[k0]
        edges = [a]
        for k in range(k0 + 1, k1):
            t = a + (cs[k] - cs[k0]) / tot * (b - a)
            near = [p for p in inner if abs((p[0] + p[1]) / 2 - t) < 0.5]
            if near:
                p = min(near, key=lambda p: abs((p[0] + p[1]) / 2 - t)); edges += [p[0], p[1]]
            else:
                edges += [t, t]
        edges.append(b)
        for n, k in enumerate(range(k0, k1)):
            pa, pb = edges[2 * n], edges[2 * n + 1]
            ph = PH[k][0]
            s_ = np.array([syl(w) for w in ph], float); c_ = np.concatenate([[0], np.cumsum(s_)]) / s_.sum()
            for wi, w in enumerate(ph):
                words.append({"w": w, "s": round(pa + c_[wi] * (pb - pa), 3), "e": round(pa + c_[wi + 1] * (pb - pa), 3)})
            spans.append((pa, pb, " ".join(ph)))
    json.dump(words, open(os.path.join(HERE, "words.json"), "w"), ensure_ascii=False, indent=0)
    return words, [(a, b) for a, b, _ in spans], [s for _, _, s in spans]

_W = None
def ws(word, n=1, end=False):
    global _W
    if _W is None:
        _W = json.load(open(os.path.join(HERE, "words.json")))
    k = 0
    for x in _W:
        if x["w"].lower() == word.lower():
            k += 1
            if k == n: return x["e"] if end else x["s"]
    raise KeyError(f"{word} #{n}")

if __name__ == "__main__":
    words, bounds, sents = build()
    for (a, b), s in zip(bounds, sents):
        print(f"{a:6.2f}-{b:6.2f}  {s}")

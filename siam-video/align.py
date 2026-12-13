"""align.py - word times from the voice: known script + pauses in the audio (Whisper model host is blocked here).
Writes words.json [{"w","s","e"}] and provides ws(word, n)."""
import json, re, os, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = """Thailand satu-satunya negara Asia Tenggara yang tak pernah dijajah. Tapi untuk kekal bebas, Siam lepaskan tanah hampir seluas Malaysia. Dan sebahagian tanah tu, sekarang dalam Malaysia.
Lapan belas sembilan puluh tiga. Dua kapal perang Perancis rempuh muara Chao Phraya, dan halakan meriam ke Bangkok. Raja Chulalongkorn tak ada pilihan. Siam serahkan tebing timur Sungai Mekong. Hari ni, itulah Laos.
Tiga tahun kemudian, British dan Perancis berjanji. Lembah Chao Phraya tak boleh disentuh. Siam jadi penampan antara dua empayar. Tapi tanah di pinggir, masih boleh diambil.
Sembilan belas empat, tebing barat Mekong. Sembilan belas tujuh, Battambang dan Siem Reap, tempat Angkor Wat berdiri.
Sembilan belas sembilan, giliran British. Kedah, Perlis, Kelantan dan Terengganu diserahkan. Sebagai ganti, Siam dapat pinjaman untuk bina landasan kereta api. Patani kekal dalam Siam.
Lebih tiga ratus ribu kilometer persegi terlepas. Tapi Bangkok tak pernah jatuh. Dan kalau bukan sebab perjanjian tu, Kedah dan Kelantan mungkin masih dalam Thailand hari ni."""

def syl(w):
    w = w.lower()
    w = re.sub(r"(ai|au|oi)(?![aeiou])", "A", w)
    n = len(re.findall(r"[aeiouA]+", w))
    if w == "british": n = 2
    if w == "chulalongkorn": n = 4
    if w in ("siem", "reap", "chao"): n = 1
    return max(1, n)

def envelope():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, "voice.wav"), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32)
    rms = np.sqrt(np.convolve(a ** 2, np.ones(400) / 400, "same")[::160])
    return 20 * np.log10(rms + 1e-6)

def pauses(db, min_len=0.10, rel=38):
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

def build():
    db = envelope()
    ps, t_on, t_off = pauses(db)
    ps = [p for p in ps if p[0] > t_on + 0.05 and p[1] < t_off - 0.05]
    # sentences -> phrases -> words
    sents = [s.strip() for s in re.findall(r"[^.?]+[.?]", SCRIPT.replace("\n", " "))]
    S = []
    for s in sents:
        phrases = [p.strip() for p in re.split(r",", s) if p.strip()]
        S.append([[w for w in re.findall(r"[A-Za-z'-]+", p)] for p in phrases])
    ssyl = np.array([sum(syl(w) for ph in s for w in ph) for s in S], float)
    # DP: choose a pause for each sentence end (except the last) minimizing duration error
    speech = t_off - t_on
    pause_total = 0
    K = len(S)
    best = None
    for rate_scale in np.linspace(0.85, 1.15, 13):
        rate = (speech - 0.3 * (K - 1)) / ssyl.sum() * rate_scale
        P = len(ps)
        INF = 1e18
        cost = np.full((K, P + 1), INF); back = np.zeros((K, P + 1), int)
        mids = [(a + b) / 2 for a, b in ps]
        def seg_cost(t0, t1, k, plen):
            d = t1 - t0
            return ((d - ssyl[k] * rate) / (0.35 + 0.08 * ssyl[k] * rate)) ** 2 - 3.0 * min(plen, 0.5)
        for j in range(P):
            cost[0, j] = seg_cost(t_on, ps[j][0], 0, ps[j][1] - ps[j][0])
        for k in range(1, K - 1):
            for j in range(P):
                for i in range(j):
                    c = cost[k - 1, i] + seg_cost(ps[i][1], ps[j][0], k, ps[j][1] - ps[j][0])
                    if c < cost[k, j]: cost[k, j] = c; back[k, j] = i
        tot = [cost[K - 2, i] + seg_cost(ps[i][1], t_off, K - 1, 0.5) for i in range(P)]
        i = int(np.argmin(tot))
        if best is None or tot[i] < best[0]:
            ends = [i]
            for k in range(K - 2, 0, -1):
                i = back[k, i]; ends.append(i)
            best = (tot[int(np.argmin(tot))], ends[::-1], rate)
    _, ends, rate = best
    bounds = [(t_on, ps[ends[0]][0])] + [(ps[ends[k - 1]][1], ps[ends[k]][0]) for k in range(1, K - 1)] + [(ps[ends[-1]][1], t_off)]
    words = []
    for (t0, t1), s in zip(bounds, S):
        # pauses inside this sentence that can host comma breaks
        inner = [p for p in ps if p[0] > t0 + 0.1 and p[1] < t1 - 0.1]
        phs = [sum(syl(w) for w in ph) for ph in s]
        # phrase boundaries: expected time by syllables, snapped to an inner pause if close
        cum = np.cumsum(phs)[:-1] / sum(phs)
        pb = []
        for c in cum:
            t = t0 + c * (t1 - t0)
            near = [p for p in inner if abs((p[0] + p[1]) / 2 - t) < 0.45]
            pb.append(min(near, key=lambda p: abs((p[0] + p[1]) / 2 - t)) if near else (t, t))
        edges = [t0] + [x for p in pb for x in p] + [t1]
        for pi, ph in enumerate(s):
            a, b = edges[2 * pi], edges[2 * pi + 1]
            sy = np.array([syl(w) for w in ph], float); cs = np.concatenate([[0], np.cumsum(sy)]) / sy.sum()
            for wi, w in enumerate(ph):
                words.append({"w": w, "s": round(a + cs[wi] * (b - a), 3), "e": round(a + cs[wi + 1] * (b - a), 3)})
    json.dump(words, open(os.path.join(HERE, "words.json"), "w"), ensure_ascii=False, indent=0)
    return words, bounds, sents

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

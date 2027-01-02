#!/usr/bin/env python3
"""Aligns the known script (SCRIPT.md, one-paragraph version) to the whisper transcript -> assets/story.js.
Captions show the script's own spelling; whisper only supplies the times."""
import json, os, re, difflib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(ROOT + "/assets/transcript.json")); W = d if isinstance(d, list) else d["words"]
script = open(ROOT + "/SCRIPT.md").read().split("## Skrip VO")[1].split("\n## ")[0].replace(">", " ").split()
n = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
W = [w for w in W if n(w["text"])]
A, B = [n(x) for x in script], [n(w["text"]) for w in W]
S = [None] * len(A); E = [None] * len(A)
def sim(a, b): return difflib.SequenceMatcher(None, a, b).ratio()
# global alignment
import functools
m, k = len(A), len(B); D = [[0.0] * (k + 1) for _ in range(m + 1)]; P = [[0] * (k + 1) for _ in range(m + 1)]
for i in range(1, m + 1): P[i][0] = 1
for j in range(1, k + 1): P[0][j] = 2
for i in range(1, m + 1):
    for j in range(1, k + 1):
        s = sim(A[i - 1], B[j - 1]); c = [(D[i - 1][j - 1] + (s if s > .55 else -.4), 0), (D[i - 1][j], 1), (D[i][j - 1], 2)]
        D[i][j], P[i][j] = max(c, key=lambda x: x[0])
i, j = m, k; miss = []
while i or j:
    p = P[i][j]
    if p == 0:
        if sim(A[i - 1], B[j - 1]) > .55: S[i - 1], E[i - 1] = W[j - 1]["start"], W[j - 1]["end"]
        i -= 1; j -= 1
    elif p == 1: i -= 1
    else: j -= 1
i = 0
while i < m:
    if S[i] is not None: i += 1; continue
    j = i
    while j < m and S[j] is None: j += 1
    a = E[i - 1] if i else 0.05; b = S[j] if j < m else W[-1]["end"]; L = sum(len(A[q]) + 1 for q in range(i, j)); t = a
    miss.append((" ".join(script[i:j]), round(a, 2), round(b, 2)))
    for q in range(i, j): dt = (b - a) * (len(A[q]) + 1) / L; S[q] = t; t += dt; E[q] = t
    i = j
print("interpolated:", miss)
# whisper drifts after pauses: snap phrase starts to the real end of the silence before them, stretch words in between
import subprocess, bisect
log = subprocess.run(["ffmpeg", "-hide_banner", "-i", ROOT + "/assets/vo-orig.wav", "-af", "silencedetect=n=-38dB:d=0.13", "-f", "null", "-"], capture_output=True, text=True).stderr
ev = re.findall(r"silence_(start|end): ([\d.]+)", log); sil = []
for k_, v in ev:
    v = float(v)
    if k_ == "start":
        if sil and v - sil[-1][1] < .05: sil[-1][1] = None
        else: sil.append([v, None])
    else: sil[-1][1] = v
ends = [b_ for a_, b_ in sil if b_]; anc = [(0, 0.06)]; last = 0.06
for q in range(1, len(script)):
    if not re.search(r"[.,…?!:]$", script[q - 1]): continue
    c = [x for x in ends if last + .2 < x and S[q] - .3 <= x <= S[q] + .95]
    last = min(c, key=lambda x: abs(x - S[q])) if c else max(S[q], last + .2); anc.append((q, last))
    if abs(last - S[q]) > .25: print("snap", script[q], round(S[q], 2), "->", round(last, 2))
vend = [a_ for a_, b_ in sil if a_ > S[-1]]; END = 73.15
S2 = S[:]
for (q0, n0), (q1, n1) in zip(anc, anc[1:] + [(len(script), END)]):
    o0 = S[q0]; o1 = S[q1] if q1 < len(script) else E[-1]
    for q in range(q0, q1): S2[q] = n0 + (S[q] - o0) * (n1 - n0) / max(.01, o1 - o0)
S = S2; E = [S[q + 1] for q in range(len(S) - 1)] + [END]
words = [{"t": t, "s": round(S[q], 3), "e": round(E[q], 3)} for q, t in enumerate(script)]
# captions by hand: one line each, * = red word
LINES = """Dadah didakwa *diseludup | guna *aset *tentera. | Sekarang, polis siasat: | ada tak duitnya | masuk ke *politik? | Tujuh belas November, | di Pangkalan Udara *Subang, | hampir *sembilan *puluh *tujuh *kilo | *syabu dijumpai.
| Kini, jumlah rampasan | lebih *satu *tan. | Nilainya hampir | lima puluh tujuh *juta *ringgit. | *Tiga *puluh *lapan orang | dah ditahan. | *Tiga *belas dah didakwa. | Satu nama jadi tumpuan: | *Devid *Udin. | Bekas Timbalan Ketua UMNO | Bahagian *Kalabakan, Sabah.
| Dia ditangkap di *Tarakan, | Indonesia. | Dan kini ditahan | di bawah *SOSMA. | UMNO Sabah kata, | dia *bukan *lagi *ahli. | Parti Harapan Rakyat pula kata, | permohonannya *belum *diluluskan. | Kenapa timbul *politik? | Satu *transkrip tular,
| didakwa perbualan dia | dengan penyiasat Indonesia. | Tapi kesahihannya | *belum *disahkan. | Polis kini siasat | kemungkinan *dana *politik. | Tapi setakat ini, | *tiada parti, | dan *tiada penerima, | yang dinamakan. | Tapi ini *bukan *main-main.
| Aset berkaitan | boleh *dibekukan. | Dan kalau *terbukti | ada parti terlibat, | pendaftarannya | boleh *dibatalkan. | Parti itu boleh *diharamkan. | Atau *dibubarkan. | Sebab di hujung | setiap *kilo *dadah, | ada *anak *orang | yang *hancur. | Jadi, siapa patut *jawab? | *Komen."""
groups = []; q = 0
for l in LINES.split("|"):
    g = []
    for x in l.split():
        assert x.lstrip("*") == words[q]["t"], (x, words[q]); g.append({**words[q], "k": int(x[0] == "*")}); q += 1
    groups.append(g)
assert q == len(words)
caps = [{"a": round(g[0]["s"] - .08, 3), "b": round(groups[q + 1][0]["s"] - .08 if q + 1 < len(groups) else g[-1]["e"] + 1, 3),
         "w": [{"t": w["t"], "at": w["s"], "k": w["k"]} for w in g]} for q, g in enumerate(groups)]
def at(t, c=1):
    for w in words:
        if n(w["t"]) == t:
            c -= 1
            if not c: return w["s"]
    raise SystemExit("not found " + t)
SPEC = """guna tentera duitnya politik tujuh november subang hampir sembilan dijumpai kini rampasan tan nilainya juta tiga ditahan tiga2=tiga:2 didakwa2=didakwa:2 satu2=satu:2 devid bekas kalabakan
dia ditangkap tarakan dan sosma umno2=umno:2 lagi parti diluluskan kenapa politik2=politik:2 transkrip tapi disahkan polis2=polis:2 dana tiada tiada2=tiada:2 dinamakan tapi3=tapi:3 mainmain aset2=aset:2 dibekukan
kalau terlibat dibatalkan diharamkan dibubarkan sebab anak hancur jadi2=jadi:2 siapa komen"""
T = {}
for s in SPEC.split():
    name, _, r = s.partition("="); r = r or name; w, _, c = r.partition(":"); T[name.split(":")[0]] = at(w, int(c or 1))
T["end_vo"] = words[-1]["e"]; DUR = round(T["end_vo"] + 3.8, 2)
open(ROOT + "/assets/story.js", "w").write("// generated by tools/build_story.py\nexport const DURATION = %s;\nexport const T = %s;\nexport const CAPS = %s;\n" % (DUR, json.dumps(T), json.dumps(caps, ensure_ascii=False)))
h = open(ROOT + "/index.html").read()
h = re.sub(r'(id="(?:root|world|ui|sfx)"[^>]*data-duration=")[\d.]+', lambda x: x.group(1) + str(DUR), h); open(ROOT + "/index.html", "w").write(h)
for c in caps: print(f'{c["a"]:6.2f}', " ".join(("*" if w["k"] else "") + w["t"] for w in c["w"]))
print(T, DUR)
